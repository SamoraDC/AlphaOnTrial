from pathlib import Path
from types import SimpleNamespace

import pytest

from paperlab import decay, shelf


@pytest.mark.parametrize("after, tradable, expected", [
    (decay.HOLDS, decay.TRADABLE, shelf.WORKS), (decay.DECAYED, decay.LOSES, shelf.LOSES), (decay.HOLDS, decay.NOT_A_STRATEGY, shelf.LAWS),
    (decay.PRESENT, decay.NOT_SHOWN, shelf.THERE), (decay.INCONCLUSIVE, decay.NOT_SHOWN, shelf.OPEN), (decay.TOO_FEW, decay.TOO_FEW, shelf.OPEN)])
def test_the_shelf_follows_from_the_verdict(after, tradable, expected):
    assert shelf.shelf({"after_sample": after, "tradable": tradable}) == expected


def made(slug, horizon, kept, sealed=False, **summary):
    study = SimpleNamespace(slug=slug, sealed=sealed, path=Path("nowhere"), main="m", traded="m", effects={"m": {"unit": "bp", "published": 2.0}},
                            design={"paper": {"short": slug.upper()}, "proof": {"module": "A", "theorems": ["A.first"], "says": ["Why."], "outcome":
                                    {"module": "B", "theorems": ["B.second"], "says": ["What came."]}}, "summary": {"kind": "x", "horizon": horizon, "who_pays": "p", "why": "w", "note": "n", **summary}})
    window = {"estimate": 1.0, "t": 3.0, "clear": True, "net": {"estimate": -1.0, "std_error": 1.0 / 3.0, "n": 50, "freedom": 20.0, "t": -3.0, "clear": True}}
    result = {"sealed": sealed, "verdict": {"after_sample": decay.HOLDS, "tradable": decay.LOSES},
              "effects": {"m": {"windows": {"after_sample": window}, "decay": {"kept": kept}}}}
    return study, result


def test_the_page_orders_by_holding_time_and_skips_sealed_studies(tmp_path):
    pairs = [made("slow", "6 months", 0.5), made("fast", "10 seconds", 1.2), made("hidden", "a day", 1.0, sealed=True)]
    studies, results = [s for s, _ in pairs], {s.slug: r for s, r in pairs}
    text = shelf.page(studies, results)
    assert "**2 strategies and laws**: loses after costs 2." in text and "hidden" not in text.lower()
    assert text.index("[FAST]") < text.index("[SLOW]") and "50% left" in text and "−1.00 (−3.0)\\*" in text
    (tmp_path / "README.md").write_text(f"a\n{shelf.START}\n{shelf.END}\nb\n")
    (tmp_path / "PROOFS.md").write_text(f"a\n{shelf.PROVED}\n{shelf.PROVED_END}\nb\n")
    assert len(shelf.write(tmp_path, studies, results)) == 2 and not shelf.write(tmp_path, studies, results)


def test_what_is_left_comes_from_words_from_a_named_effect_or_from_the_program():
    study, result = made("a", "a day", None, fades="slope")
    study.effects["slope"] = {"unit": "% per year"}
    result["effects"]["slope"] = {"windows": {"after_sample": {"estimate": -10.4}}}
    assert "| −10.4 % per year |" in shelf.page([study], {"a": result})
    for fades, kept, said in (("gone by 2020", 0.5, "gone by 2020"), ("", 0.5, "50% left"), ("", None, "")):
        assert shelf._fades(*made("a", "a day", kept, fades=fades)) == said


def test_the_kinds_count_what_was_there_and_what_was_earned():
    pairs = [made("a", "a day", 1.0, kind="momentum"), made("b", "a day", 1.0, kind="momentum"), made("c", "a day", 1.0, kind="carry"), made("d", "a day", 1.0, sealed=True)]
    pairs[1][1]["effects"]["m"]["windows"]["after_sample"] = {"estimate": 1.0, "t": 0.5, "clear": False, "net": {"estimate": 2.0, "clear": True}}
    lines = shelf.by_kind([s for s, _ in pairs], {s.slug: r for s, r in pairs})
    assert lines[2:] == ["| momentum | 2 | 1 | 1 | 1 |", "| carry | 1 | 1 | 0 | 1 |"] and shelf.by_kind([], {}) == []


def test_a_result_that_is_clear_alone_need_not_be_clear_among_many():
    def one(slug, t, verdict):
        study, result = made(slug, "a day", 1.0)
        result["verdict"]["tradable"] = verdict
        result["effects"]["m"]["windows"]["after_sample"]["net"] = {"estimate": t, "std_error": 1.0, "n": 99, "freedom": 30.0, "t": t, "clear": abs(t) > 2.04}
        return study, result

    alone = [one("lucky", 2.2, decay.TRADABLE)]
    assert "0.0 on the shelf" in shelf.together([alone[0][0]], {"lucky": alone[0][1]}) and "1 still earns something (LUCKY)" in shelf.together([alone[0][0]], {"lucky": alone[0][1]})
    pairs = alone + [one("strong", 5.0, decay.TRADABLE), one("bad", -6.0, decay.LOSES), one("law", 9.0, decay.NOT_A_STRATEGY)]
    pairs += [one(f"s{i}", 0.1, decay.NOT_SHOWN) for i in range(17)]
    text = shelf.together([s for s, _ in pairs], {s.slug: r for s, r in pairs})
    assert "20 of them were traded" in text and "0.5 on the shelf" in text  # the law is no strategy
    assert "1 still earns something (STRONG) and 1 still loses (BAD)" in text
    assert shelf.together([], {}) == ""


def test_the_page_of_proofs_has_both_and_says_what_is_sealed():
    fast, hidden = made("fast", "a day", 1.0)[0], made("hidden", "a day", 1.0, sealed=True)[0]
    del hidden.design["proof"]["outcome"]
    text = shelf.theorems([fast, hidden])
    assert "**3 theorems** about 2 papers" in text and "- What came. (`second`)" in text and "(../papers/fast/B.lean)" in text
    assert text.count("What decided the outcome") == 2 and text.count("still sealed") == 1


def test_a_finished_study_needs_its_line_and_its_second_proof():
    study, _ = made("fast", "", 1.0, why="")
    bare, _ = made("bare", "a day", 1.0)
    del bare.design["proof"]["outcome"]
    assert ["outcome" in line for line in shelf.missing([bare])] == [True]
    assert "horizon, why missing" in shelf.missing([study])[0] and shelf.missing([made("ok", "a day", 1.0)[0]]) == []


def test_lengths():
    order = ["milliseconds", "10 seconds", "3 minutes", "hours to days", "a day", "a week", "6 months", "years"]
    assert [shelf._length(x) for x in order] == sorted(shelf._length(x) for x in order)


def test_open_numbers_may_be_public_while_the_report_is_written(tmp_path):
    study, result = made("a", "", 0.5)
    study.path = tmp_path
    study.design["summary"], study.design["proof"] = {}, {}
    (tmp_path / "README.md").write_text("## After the sample\n\nTODO after opening\n")
    assert shelf.missing([study]) == [] and "The report is being written" in shelf.page([study], {"a": result})
    (tmp_path / "README.md").write_text("## After the sample\n\nIt is gone.\n")
    assert len(shelf.missing([study])) == 2 and "The report is being written" not in shelf.page([study], {"a": result})
