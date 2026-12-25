"""The large report in docs/report takes its numbers, lessons and statements from the studies, and leaves none of them out."""

import re
import sys

import pytest

from paperlab.study import ROOT

pytest.importorskip("markdown_it")
sys.path.insert(0, str(ROOT / "docs" / "report"))
import build  # noqa: E402
import charts  # noqa: E402

TEXTS = sorted((ROOT / "docs" / "report" / "text").glob("*.md"))
WRITTEN = "\n".join(file.read_text(encoding="utf-8") for file in TEXTS)


@pytest.fixture(scope="module")
def page(tmp_path_factory) -> str:
    build.BUILD = tmp_path_factory.mktemp("report")  # the figures go there
    return build.document({}, {})


def test_every_reference_is_filled_and_every_study_has_a_chapter(page):
    assert "{{" not in page and "KEPT" not in page
    for study in build.STUDIES:
        assert f'id="{study.slug}"' in page
        assert page.count(f'href="#{study.slug}"') >= 3, f"{study.slug} is missing in the contents, the scoreboard or the overview"


def test_every_lesson_and_every_chart_is_used_once():
    library = (ROOT / "library" / "README.md").read_text(encoding="utf-8")
    lessons = re.findall(r"^- \*\*(.*?)\*\*", library.split("## The shelves")[0], re.M | re.S)
    used = re.findall(r"\{\{lesson:(.*?)\}\}", WRITTEN)
    for title in lessons:
        assert sum(title.startswith(start) for start in used) == 1, title
    assert len(used) == len(lessons)
    assert sorted(re.findall(r"\{\{chart:(\w+)\|", WRITTEN)) == sorted(charts.CHARTS)


def test_no_result_is_typed_by_hand():
    text = re.sub(r"\{\{(?!chart)[^{}]*\}\}|\]\([^)]*\)|<[^>]*>", " ", WRITTEN)
    found = set(re.findall(r"\d+\.\d+", text)) - {"0.1", "0.4", "3.12", "2.0", "4.0"}  # the delay, a constant of the statistics, versions of Python and of the licences
    assert not found


def test_every_theorem_stands_in_its_chapter(page):
    for study in build.STUDIES:
        for part in study.proofs:
            for name, said in zip(part["theorems"], part["says"]):
                assert f'<span class="n">{name.split(".")[-1]}</span>' in page
                assert build.words(said) in page


def test_a_statement_ends_where_its_proof_begins():
    for text, last in (("theorem a (x : ℝ := 0) : let y := x; y = x := by simp", "y = x "), ("theorem b :\n    let y := 1\n    y = 1 := by rfl", "y = 1 ")):
        assert text[: build.end_of_statement(text)].endswith(last)


def test_the_groups_together_are_all_studies():
    rows = [re.findall(r"<td>(.*?)</td>", row) for row in re.findall(r"<tr>(<td>.*?)</tr>", build.groups())]
    total = [sum(int(re.match(r"\d+", row[k])[0]) for row in rows if row[k] != "–") for k in range(1, 9)]
    known = build.counts()
    assert total[0] == len(build.STUDIES) and total[1] == int(known["repeated:reproduced"]) and total[2] == int(known["later_clear"])
    assert total[2] + total[3] + total[4] == total[0]
    assert total[5:] == [int(known[f"costs:{word}"]) for word in ("yes", "no", "not shown")]


def test_the_front_page_counts_the_blind_studies():
    page = (ROOT / "README.md").read_text(encoding="utf-8")
    assert f"In {sum(s.blind for s in build.STUDIES)} of the {len(build.STUDIES)} studies the design was public before" in " ".join(page.split())


def test_the_colon_before_a_claim_stays_with_the_word_before_it():
    assert "ℝ)\u00a0:" in build.code("theorem a (x : ℝ) :\n    x = x")
