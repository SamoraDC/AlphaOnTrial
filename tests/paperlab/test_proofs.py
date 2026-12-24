"""The check of the Lean axioms must notice a missing or an unfinished proof."""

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
