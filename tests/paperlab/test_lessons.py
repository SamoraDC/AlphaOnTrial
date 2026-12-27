"""The lessons on the page of the library, and the list of theorems behind them, are written by hand: every number in them must stand in one of
the reports they link to, and every theorem they name must be one that Lean has checked."""

import re

import pytest

from paperlab.report import PAPERS, studies

PAGE = PAPERS.parent / "library" / "README.md"


def lessons():
    text = PAGE.read_text(encoding="utf-8").split("## What the studies teach so far", 1)[1].split("\n## The shelves", 1)[0]
    return [" ".join(item.split("\n\n")[0].split()) for item in text.split("\n- ")[1:]]


def missing(lesson, reports):
    """Numbers of a lesson that no linked report contains. "Loses 1.5" may be -1.5 in a table; more digits would be another number."""
    said = re.sub(r"\]\([^)]*\)", "]", lesson)
    numbers = re.findall(r"−?\d+(?:,\d{3})*(?:\.\d+)?", said)
    return [n for n in numbers if not re.search(rf"(?<![\d.,]){re.escape(n)}(?!\d|[.,]\d)", reports)]


def test_there_are_lessons():
    assert len(lessons()) >= 40 and all(lesson.startswith(("**", "[`")) for lesson in lessons())


@pytest.mark.parametrize("lesson", lessons(), ids=lambda text: text[:40])
def test_every_number_of_a_lesson_stands_in_a_linked_report(lesson):
    links = re.findall(r"\.\./papers/([a-z0-9-]+)/README\.md", lesson)
    assert not missing(lesson, " ".join((PAPERS / slug / "README.md").read_text(encoding="utf-8") for slug in links))


def test_every_theorem_of_a_lesson_is_a_checked_one():
    named = re.findall(r"\[`(\w+)`\]\(\.\./([^)]+\.lean)\)", " ".join(lessons()))
    assert len(named) >= 10
    proofs = [(study.slug, own) for study in studies() for own in (study.design.get("proof", {}), study.design.get("proof", {}).get("outcome", {})) if own]
    checked = {(name.rsplit(".", 1)[-1], f"papers/{slug}/{own['module']}.lean") for slug, own in proofs for name in own["theorems"]}
    shared = (PAPERS.parent / "lean" / "Common.lean").read_text(encoding="utf-8")
    for name, file in named:
        assert (name, file) in checked or file == "lean/Common.lean" and re.search(rf"^theorem {name}\b", shared, re.M), name


def test_a_wrong_number_is_found():
    assert missing("[It](../papers/a/README.md) lost 1.5% and 3 points in 2,020 days", "lost 1.52%, 3 points, 2,020 days") == ["1.5"]
    assert missing("it made −2.0", "it earned 2.0") == ["−2.0"] and missing("it lost 2.0", "−2.0") == missing("nothing", "") == []
