"""
The Lean side of the studies: which files Lake builds and what the theorems rest on.

A proof counts only if the study's own file states it as a theorem and Lean accepts it without
``sorry`` and with no axiom beyond the three that ordinary mathematics in Lean uses. A person
has to see whether the statement says something and whether its assumptions can hold together.
"""

import fcntl
import itertools
import re
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, List, Optional

from paperlab.study import ROOT, Study

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
STATED = r"^(?:@\[[^\]]*\]\s*)?(?:(?:public|protected|nonrec) )*(?:theorem|lemma) (?:[\w.']+\.)?{}(?![\w'.])"
SHARED = ["Common.active_returns_sum_to_zero", "Common.gain_is_paid_by_the_others",
          "Common.noise_above_threshold_nonneg", "Common.published_estimates_overstate"]
HEAD = """# Written by `python -m paperlab proofs --write` from the [proof] tables of the studies.
name = "papers"
version = "0.1.0"
defaultTargets = [{targets}]

[[require]]
name = "mathlib"
scope = "leanprover-community"
rev = "v4.37.1"

[[lean_lib]]
name = "Common"
srcDir = "lean"
"""


def proofs(studies: List[Study]) -> Dict[str, Study]:
    """Module name to study."""
    found: Dict[str, Study] = {}
    for study in studies:
        if "proof" in study.design:
            name = study.design["proof"]["module"]
            if name in found or name == "Common":
                other = found[name].slug if name in found else "lean/Common.lean"
                raise ValueError(f"{study.slug} and {other} both use the Lean module {name}; one proof would never be checked")
            found[name] = study
    return found


def unstated(study: Study) -> List[str]:
    """What is missing between the [proof] table of a study and its Lean file."""
    proof = study.design["proof"]
    file, theorems = study.path / f"{proof['module']}.lean", proof.get("theorems", [])
    if not file.exists():
        return [f"{study.slug}: {file.name} is missing"]
    if not theorems or len(theorems) != len(proof.get("says", [])):
        return [f"{study.slug}: every theorem needs one plain sentence in proof.says"]
    text = file.read_text(encoding="utf-8")
    return [f"{study.slug}: {file.name} does not state {name} as a theorem" for name in theorems
            if not re.search(STATED.format(re.escape(name.rsplit(".", 1)[-1])), text, re.MULTILINE)]


def lakefile(studies: List[Study]) -> str:
    found = proofs(studies)
    names = ["Common", *sorted(found)]
    text = HEAD.format(targets=", ".join(f'"{n}"' for n in names))
    for name in sorted(found):
        text += f'\n[[lean_lib]]\nname = "{name}"\nsrcDir = "papers/{found[name].slug}"\n'
    return text


def problems(studies: List[Study], build: bool = True) -> List[str]:
    """What is wrong with the proofs; empty when all is well."""
    out, found = [], proofs(studies)
    if (ROOT / "lakefile.toml").read_text() != lakefile(studies):
        out.append("lakefile.toml is old: run python -m paperlab proofs --write")
    theorems = list(SHARED)
    for study in found.values():
        out += unstated(study)
        theorems += study.design["proof"].get("theorems", [])
    if out or not build:
        return out
    run = subprocess.run(["lake", "build"], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        return [run.stdout + run.stderr]
    return axiom_problems(theorems, _print_axioms(["Common", *found], theorems))


@contextmanager
def _one_of(slots: int) -> Iterator[None]:
    """Lean needs a lot of memory: only a few checks run at the same time on one machine."""
    files = [open(Path(tempfile.gettempdir()) / f"paperlab-lean-{i}.lock", "w") for i in range(slots)]
    try:
        for file in itertools.cycle(files):
            try:
                fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(0.2)
        yield
    finally:
        for file in files:
            file.close()


def check_one(study: Study, slots: int = 2) -> str:
    """What Lean says about the proof of one study, without building the others; empty when it is fine."""
    if unstated(study):
        return "\n".join(unstated(study))
    proof = study.design["proof"]
    source = (study.path / f"{proof['module']}.lean").read_text(encoding="utf-8")
    prints = "\n".join(f"#print axioms {t}" for t in proof["theorems"])
    with _one_of(slots), tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / f"{proof['module']}.lean"
        file.write_text(f"{source}\n{prints}\n", encoding="utf-8")
        run = subprocess.run(["lake", "env", "lean", str(file)], cwd=ROOT, capture_output=True, text=True, timeout=900)
    text = (run.stdout + run.stderr).replace(str(file), file.name)
    messages = [part for part in re.split(r"\n(?=\S*\.lean:\d+)", text) if re.search(r"\.lean:\d+:\d+: (error|warning)", part)]
    return "\n".join([*messages, *axiom_problems(proof["theorems"], text)]).strip()


def _print_axioms(modules: List[str], theorems: List[str]) -> str:
    text = "\n".join([f"import {m}" for m in modules] + [f"#print axioms {t}" for t in theorems])
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "Axioms.lean"
        file.write_text(text)
        run = subprocess.run(["lake", "env", "lean", str(file)], cwd=ROOT, capture_output=True, text=True)
    return run.stdout + run.stderr


def axiom_problems(theorems: List[str], printed: str) -> List[str]:
    """Theorems that Lean does not know or that rest on more than the allowed axioms."""
    out, flat = [], re.sub(r"\s+", " ", printed)
    for theorem in theorems:
        used: Optional[List[str]] = None
        listed = re.search(rf"'{re.escape(theorem)}' depends on axioms: \[([^\]]*)\]", flat)
        if listed:
            used = [a.strip() for a in listed[1].split(",")]
        elif f"'{theorem}' does not depend on any axioms" in flat:
            used = []
        if used is None:
            out.append(f"{theorem}: Lean does not know this theorem")
        elif set(used) - ALLOWED:
            out.append(f"{theorem}: rests on {', '.join(sorted(set(used) - ALLOWED))}")
    return out
