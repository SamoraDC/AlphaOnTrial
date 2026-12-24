"""
The Lean side of the studies: which files Lake builds and what the theorems rest on.

A proof counts only if Lean accepts it without ``sorry`` and with no axiom beyond the
three that ordinary mathematics in Lean uses.
"""

import re
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Optional

from paperlab.study import ROOT, Study

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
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
    return {s.design["proof"]["module"]: s for s in studies if "proof" in s.design}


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
    for name, study in found.items():
        proof = study.design["proof"]
        if not (study.path / f"{name}.lean").exists():
            out.append(f"{study.slug}: {name}.lean is missing")
        if not proof.get("theorems") or len(proof["theorems"]) != len(proof.get("says", [])):
            out.append(f"{study.slug}: every theorem needs one plain sentence in proof.says")
        theorems += proof.get("theorems", [])
    if out or not build:
        return out
    run = subprocess.run(["lake", "build"], cwd=ROOT, capture_output=True, text=True)
    if run.returncode:
        return [run.stdout + run.stderr]
    return axiom_problems(theorems, _print_axioms(["Common", *found], theorems))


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
