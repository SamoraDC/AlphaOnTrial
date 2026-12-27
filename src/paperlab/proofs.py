"""
The Lean side of the studies: which files Lake builds and what the theorems rest on.

A proof counts only if the study's own file states it as a theorem and Lean accepts it without
``sorry`` and with no axiom beyond the three that ordinary mathematics in Lean uses. A person
has to see whether the statement says something and whether its assumptions can hold together.

A study has two proofs: [proof] in study.toml names the one of the mechanism, [proof.outcome] the one of
what came of it. A theorem about the outcome uses numbers that were measured. Lean cannot know them,
so the file says where each one comes from and ``mismeasured`` compares it with the results:

    -- measured: reversal.after_sample.net.estimate
    def kept : ℚ := -2.01
    -- measured: delay[Contract = BTCUSDT; Delay, s = 0.1][Spread]
    def spread : ℚ := 0.045
"""

import itertools
import json
import math
import re
import shutil
import subprocess
import tempfile
import time
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

import pandas as pd

from paperlab.study import ROOT, Study

try:
    import fcntl  # Linux and macOS
except ImportError:
    fcntl = None

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
STATED = r"^(?:@\[[^\]]*\]\s*)?(?:(?:public|protected|nonrec) )*(?:theorem|lemma) (?:[\w.']+\.)?{}(?![\w'.])"
MEASURED = re.compile(r"^[ \t]*-- measured: (.+?)[ \t]*\n(?:[ \t]*(?:/--.*?-/|@\[.*?\])[ \t]*\n)*"
                      r"[ \t]*(?:noncomputable )?(?:def|abbrev) ([\w']+) : [ℚℝ] := (.+?)[ \t]*$", re.MULTILINE)
SHARED = ["Common.active_returns_sum_to_zero", "Common.gain_is_paid_by_the_others",
          "Common.noise_above_threshold_nonneg", "Common.published_estimates_overstate",
          "Common.falling_against_rising", "Common.filled_orders_earn_less",
          "Common.equilibrium", "Common.gap_left", "Common.competition_leaves_the_cost",
          "Common.variance_of_average", "Common.observations_needed", "Common.no_exit_pays",
          "Common.fast_enough_iff", "Common.speed_does_not_help"]
LEAN = "Lean is not installed. Get it from https://lean-lang.org/install and start again; the right version comes by itself."
MATHLIB = ROOT / ".lake" / "packages" / "mathlib" / ".lake" / "build" / "lib" / "lean" / "Mathlib.olean"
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


def parts(study: Study) -> List[Dict[str, Any]]:
    """The proof of the mechanism and, once the results are known, that of the outcome."""
    proof = study.design.get("proof")
    return [] if proof is None else [proof, *([proof["outcome"]] if "outcome" in proof else [])]


def proofs(studies: List[Study]) -> Dict[str, Study]:
    """Module name to study."""
    found: Dict[str, Study] = {}
    for study in studies:
        for part in parts(study):
            name = part["module"]
            if name in found or name == "Common":
                other = found[name].slug if name in found else "lean/Common.lean"
                raise ValueError(f"{study.slug} and {other} both use the Lean module {name}; one proof would never be checked")
            found[name] = study
    return found


def unstated(study: Study) -> List[str]:
    """What is missing between the [proof] tables of a study and its Lean files."""
    out = []
    for part in parts(study):
        file, theorems = study.path / f"{part['module']}.lean", part.get("theorems", [])
        if not file.exists():
            out.append(f"{study.slug}: {file.name} is missing")
        elif not theorems or len(theorems) != len(part.get("says", [])):
            out.append(f"{study.slug}: every theorem of {file.name} needs one plain sentence in 'says'")
        else:
            text = file.read_text(encoding="utf-8")
            out += [f"{study.slug}: {file.name} does not state {name} as a theorem" for name in theorems
                    if not re.search(STATED.format(re.escape(name.rsplit(".", 1)[-1])), text, re.MULTILINE)]
    return out


def mismeasured(study: Study) -> List[str]:
    """Numbers of the Lean files that are not the ones of the results, or whose place in the results does not exist."""
    return [line for part in parts(study) for line in _mismeasured(study, study.path / f"{part['module']}.lean")]


def _mismeasured(study: Study, file: Path) -> List[str]:
    text, out = file.read_text(encoding="utf-8"), []
    found = MEASURED.findall(text)
    if len(found) != len(re.findall(r"^[ \t]*-- measured:", text, re.MULTILINE)):
        out.append(f"{study.slug}: after '-- measured: place' a line 'def name : ℚ := number' must follow in {file.name}")
    for place, name, written in found:
        try:
            number, digits = _literal(written)
            value = _look_up(study, place)
        except (KeyError, IndexError, ValueError, FileNotFoundError, TypeError) as error:
            out.append(f"{study.slug}: {name}: cannot read {place!r} or {written!r} ({type(error).__name__}: {error})")
            continue
        if not math.isclose(round(value, digits), float(number), abs_tol=10.0 ** -(digits + 3)):
            out.append(f"{study.slug}: {name} is {written} in {file.name}, but {place} is {value:.6g}")
    return out


def _literal(written: str) -> tuple:
    """The value of '-2.01' or '(9 : ℚ) / 4', and to how many decimals the results are compared with it."""
    plain = re.sub(r"\(\s*([-\d.]+)\s*(?::\s*[ℚℝ])?\s*\)", r"\1", written).replace(" ", "")
    top, _, bottom = plain.partition("/")
    decimals = len(top.partition(".")[2]) if not bottom else 6
    return Fraction(top) / Fraction(bottom or "1"), decimals


def _look_up(study: Study, place: str) -> float:
    """
    'effect.window.estimate' or 'effect.window.net.estimate' in results.json, 'table[Column = value][Column]' in a table;
    'table[Column = value; Other column = value][Column]' if one column does not name the row.
    """
    table = re.fullmatch(r"([\w-]+)\[(.+)\]\[(.+)\]", place)
    if table:
        rows = pd.read_csv(study.path / "results" / f"{table[1]}.csv", dtype=str, keep_default_na=False)
        for condition in table[2].split("; "):
            column, _, value = condition.partition(" = ")
            rows = rows[rows[column] == value]
        if len(rows) != 1:
            raise ValueError(f"{len(rows)} rows")
        return float(rows[table[3]].iloc[0])
    effect, window, *path = place.split(".")
    value = json.loads((study.path / "results" / "results.json").read_text(encoding="utf-8"))["effects"][effect]["windows"][window]
    for key in path:
        value = value[int(key)] if isinstance(value, list) else value[key]
    return float(value)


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
    for study in {study.slug: study for study in found.values()}.values():  # a study with two proofs counts once
        out += unstated(study) or mismeasured(study)
        theorems += [t for part in parts(study) for t in part.get("theorems", [])]
    if out or not build:
        return out
    if not ready():
        return [LEAN]
    run = subprocess.run(["lake", "build"], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        return [run.stdout + run.stderr]
    return axiom_problems(theorems, _print_axioms(["Common", *found], theorems))


def ready() -> bool:
    """Whether Lean is here; fetches mathlib already compiled the first time, because compiling it takes hours."""
    if shutil.which("lake") is None:
        return False
    if not MATHLIB.exists():
        print("downloading mathlib, already compiled", flush=True)
        subprocess.run(["lake", "exe", "cache", "get"], cwd=ROOT, check=True)
    return True


@contextmanager
def _one_of(slots: int) -> Iterator[None]:
    """Lean needs a lot of memory: only a few checks run at the same time on one machine."""
    files = [open(Path(tempfile.gettempdir()) / f"paperlab-lean-{i}.lock", "w") for i in range(slots)]
    try:
        for file in itertools.cycle(files):
            if fcntl is None:
                break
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
    wrong = unstated(study) or mismeasured(study)
    if wrong or not ready():
        return "\n".join(wrong or [LEAN])
    return "\n".join(filter(None, (_check(study, part, slots) for part in parts(study))))


def _check(study: Study, proof: Dict[str, Any], slots: int) -> str:
    source = (study.path / f"{proof['module']}.lean").read_text(encoding="utf-8")
    prints = "\n".join(f"#print axioms {t}" for t in proof["theorems"])
    own = [p["module"] for p in parts(study) if re.search(rf"^(?:public )?import {p['module']}$", source, re.MULTILINE)]
    with _one_of(slots), tempfile.TemporaryDirectory() as folder:
        if own:  # the proof of the outcome may build on that of the mechanism
            made = subprocess.run(["lake", "build", *own], cwd=ROOT, capture_output=True, text=True)
            if made.returncode:
                return made.stdout + made.stderr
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
