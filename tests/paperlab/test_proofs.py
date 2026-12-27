"""The checks of the proofs must notice a missing, an unfinished and an empty one."""

from types import SimpleNamespace

import pytest

from paperlab import proofs
from paperlab.proofs import axiom_problems

PRINTED = """'A.good' depends on axioms: [propext,
 Classical.choice,
 Quot.sound]
'A.plain' does not depend on any axioms
'A.unfinished' depends on axioms: [propext, sorryAx]
'A.computed' depends on axioms: [propext, Lean.ofReduceBool]
error: unknown constant 'A.absent'
"""


def test_finished_proofs_pass():
    assert axiom_problems(["A.good", "A.plain"], PRINTED) == []


def test_unfinished_missing_and_trusted_code_are_reported():
    found = axiom_problems(["A.unfinished", "A.computed", "A.absent"], PRINTED)
    assert ["sorryAx" in found[0], "ofReduceBool" in found[1], "does not know" in found[2]] == [True] * 3


LEAN = """namespace A
/-- text -/
public theorem good (n : ℕ) : n = n := rfl
@[simp] theorem Inner.nested : True := trivial
lemma helper' : 1 = 1 := rfl
def claim : Prop := 1 = 2
end A
"""


def study(folder, theorems, module="A", slug="s"):
    (folder / f"{module}.lean").write_text(LEAN)
    return SimpleNamespace(slug=slug, path=folder, design={"proof": {"module": module, "theorems": theorems, "says": ["x"] * len(theorems)}})


def test_only_theorems_stated_in_the_file_of_the_study_count(tmp_path):
    assert proofs.unstated(study(tmp_path, ["A.good", "A.Inner.nested", "A.helper'"])) == []
    wrong = proofs.unstated(study(tmp_path, ["A.claim", "Nat.add_comm", "A.helper", "A.goo"]))
    assert [line.split("state ")[1].split(" as")[0] for line in wrong] == ["A.claim", "Nat.add_comm", "A.helper", "A.goo"]
    assert "one plain sentence" in proofs.unstated(study(tmp_path, []))[0]


def test_two_studies_cannot_share_a_module(tmp_path):
    with pytest.raises(ValueError, match="second and first both use the Lean module A"):
        proofs.proofs([study(tmp_path, ["A.good"], slug="first"), study(tmp_path, ["A.good"], slug="second")])
    with pytest.raises(ValueError, match="lean/Common.lean"):
        proofs.proofs([study(tmp_path, ["A.good"], module="Common")])


NUMBERS = """namespace A
theorem good : True := trivial
-- measured: gain.after_sample.net.estimate
def kept : ℚ := -2.01
-- measured: gain.after_sample.interval.1
/-- upper end -/
def high : ℝ := 1.5
-- measured: delay[Delay, s = 0.1][Spread]
  def spread : ℚ := (9 : ℚ) / 4
end A
"""


@pytest.fixture
def measured(tmp_path):
    made = study(tmp_path, ["A.good"])
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "results.json").write_text(
        '{"effects": {"gain": {"windows": {"after_sample": {"net": {"estimate": -2.0087}, "interval": [0, 1.498]}}}}}')
    (tmp_path / "results" / "delay.csv").write_text('"Delay, s",Spread\n0,9\n0.1,2.25\n')
    return made


def test_measured_numbers_are_those_of_the_results(measured):
    (measured.path / "A.lean").write_text(NUMBERS)
    assert proofs.mismeasured(measured) == []


@pytest.mark.parametrize("old, new, problem", [
    ("-2.01", "-2.02", "kept is -2.02 in A.lean, but gain.after_sample.net.estimate is -2.0087"),
    ("-2.01", "2.01", "kept is 2.01"),
    ("s = 0.1", "s = 0.3", "cannot read"),
    ("gain.after_sample.net", "gain.before.net", "cannot read"),
    ("(9 : ℚ) / 4", "7 / 4", "spread is 7 / 4"),
    ("def kept : ℚ := -2.01", "theorem kept : 1 = 1 := rfl", "must follow")])
def test_a_wrong_number_or_place_is_reported(measured, old, new, problem):
    (measured.path / "A.lean").write_text(NUMBERS.replace(old, new))
    found = proofs.mismeasured(measured)
    assert len(found) == 1 and problem in found[0]


def test_the_proof_of_the_outcome_is_checked_like_the_first(measured):
    (measured.path / "A.lean").write_text(LEAN)
    measured.design["proof"]["outcome"] = {"module": "B", "theorems": ["B.kept"], "says": ["x"]}
    assert proofs.unstated(measured) == ["s: B.lean is missing"]
    (measured.path / "results" / "delay.csv").write_text('Contract,Delay,Spread\nBTC,0.1,2.25\nBTC,1,3\nXRP,0.1,9\n')
    (measured.path / "B.lean").write_text("-- measured: delay[Contract = BTC; Delay = 0.1][Spread]\ndef spread : ℚ := 2.25\ntheorem kept : True := trivial\n")
    assert proofs.unstated(measured) == [] and proofs.mismeasured(measured) == []
    (measured.path / "B.lean").write_text("-- measured: delay[Contract = BTC][Spread]\ndef spread : ℚ := 2.25\n")
    assert "2 rows" in proofs.mismeasured(measured)[0] and "does not state B.kept" in proofs.unstated(measured)[0]
    assert set(proofs.proofs([measured])) == {"A", "B"} and '[[lean_lib]]\nname = "B"' in proofs.lakefile([measured])


def test_mathlib_is_fetched_compiled_once_and_a_missing_lean_is_named(tmp_path, monkeypatch):
    started = []
    monkeypatch.setattr(proofs.subprocess, "run", lambda command, **_: started.append(command))
    monkeypatch.setattr(proofs, "MATHLIB", tmp_path / "Mathlib.olean")
    monkeypatch.setattr(proofs.shutil, "which", lambda name: None)
    assert "lean-lang.org" in proofs.check_one(study(tmp_path, ["A.good"])) and started == []
    monkeypatch.setattr(proofs.shutil, "which", lambda name: "/bin/lake")
    assert proofs.ready() and started == [["lake", "exe", "cache", "get"]]
    (tmp_path / "Mathlib.olean").touch()
    assert proofs.ready() and len(started) == 1
