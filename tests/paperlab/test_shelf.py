from types import SimpleNamespace

import pytest

from paperlab import decay, shelf


@pytest.mark.parametrize("after, tradable, expected", [
    (decay.HOLDS, decay.TRADABLE, shelf.WORKS), (decay.DECAYED, decay.LOSES, shelf.LOSES), (decay.HOLDS, decay.NOT_A_STRATEGY, shelf.LAWS),
    (decay.PRESENT, decay.NOT_SHOWN, shelf.THERE), (decay.INCONCLUSIVE, decay.NOT_SHOWN, shelf.OPEN), (decay.TOO_FEW, decay.TOO_FEW, shelf.OPEN)])
def test_the_shelf_follows_from_the_verdict(after, tradable, expected):
    assert shelf.shelf({"after_sample": after, "tradable": tradable}) == expected


def made(slug, horizon, kept, sealed=False, **summary):
    study = SimpleNamespace(slug=slug, sealed=sealed, main="m", traded="m", effects={"m": {"unit": "bp", "published": 2.0}},
                            design={"paper": {"short": slug.upper()}, "summary": {"kind": "x", "horizon": horizon, "who_pays": "p", "why": "w", "note": "n", **summary}})
    window = {"estimate": 1.0, "t": 3.0, "clear": True, "net": {"estimate": -1.0, "t": -3.0, "clear": True}}
    result = {"sealed": sealed, "verdict": {"after_sample": decay.HOLDS, "tradable": decay.LOSES},
              "effects": {"m": {"windows": {"after_sample": window}, "decay": {"kept": kept}}}}
    return study, result


def test_the_page_orders_by_holding_time_and_skips_sealed_studies(tmp_path):
    pairs = [made("slow", "6 months", 0.5), made("fast", "10 seconds", 1.2), made("hidden", "a day", 1.0, sealed=True)]
    studies, results = [s for s, _ in pairs], {s.slug: r for s, r in pairs}
    text = shelf.page(studies, results)
    assert "**2 strategies and laws**: loses after costs 2." in text and "hidden" not in text.lower()
    assert text.index("FAST") < text.index("SLOW") and "50% left" in text and "−1.00 (−3.0)\\*" in text
    (tmp_path / "README.md").write_text(f"a\n{shelf.START}\n{shelf.END}\nb\n")
    assert shelf.write(tmp_path, studies, results) and not shelf.write(tmp_path, studies, results)


def test_a_finished_study_needs_its_line():
    study, _ = made("fast", "", 1.0, why="")
    assert "horizon, why missing" in shelf.missing([study])[0] and shelf.missing([made("ok", "a day", 1.0)[0]]) == []


def test_lengths():
    order = ["milliseconds", "10 seconds", "3 minutes", "hours to days", "a day", "a week", "6 months", "years"]
    assert [shelf._length(x) for x in order] == sorted(shelf._length(x) for x in order)
