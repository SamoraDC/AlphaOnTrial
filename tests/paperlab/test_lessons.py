"""The lessons on the page of the library are written by hand: every number in them must stand in one of the reports they link to."""

import re

import pytest

from paperlab.report import PAPERS

PAGE = PAPERS.parent / "library" / "README.md"


def lessons():
    text = PAGE.read_text(encoding="utf-8").split("## What the studies teach so far", 1)[1].split("\n## ", 1)[0]
    return [" ".join(item.split("\n\n")[0].split()) for item in text.split("\n- ")[1:]]


def missing(lesson, reports):
    """Numbers of a lesson that no linked report contains. "Loses 1.5" may be -1.5 in a table; more digits would be another number."""
    said = re.sub(r"\]\([^)]*\)", "]", lesson)
    numbers = re.findall(r"−?\d+(?:,\d{3})*(?:\.\d+)?", said)
    return [n for n in numbers if not re.search(rf"(?<![\d.,]){re.escape(n)}(?!\d|[.,]\d)", reports)]


def test_there_are_lessons():
    assert len(lessons()) >= 10


@pytest.mark.parametrize("lesson", lessons(), ids=lambda text: text[:40])
def test_every_number_of_a_lesson_stands_in_a_linked_report(lesson):
    links = re.findall(r"\.\./papers/([a-z0-9-]+)/README\.md", lesson)
    assert not missing(lesson, " ".join((PAPERS / slug / "README.md").read_text(encoding="utf-8") for slug in links))


def test_a_wrong_number_is_found():
    assert missing("[It](../papers/a/README.md) lost 1.5% and 3 points in 2,020 days", "lost 1.52%, 3 points, 2,020 days") == ["1.5"]
    assert missing("it made −2.0", "it earned 2.0") == ["−2.0"] and missing("it lost 2.0", "−2.0") == missing("nothing", "") == []
