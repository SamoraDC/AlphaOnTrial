"""The front page is written by hand, so this compares its numbers with the results."""

import json
import re
import sys

import pytest

from paperlab.study import PAPERS, ROOT

pytest.importorskip("markdown_it")
sys.path.insert(0, str(ROOT / "docs" / "report"))
import build  # noqa: E402
import charts  # noqa: E402
from test_lessons import missing  # noqa: E402

TEXT = (ROOT / "README.md").read_text(encoding="utf-8")
PAGE = " ".join(TEXT.split())


def test_the_counts():
    n = build.counts()
    assert n["costs:yes"] == "1" and n["repeated:not reproduced"] == "1"
    for said in (
        f"I put {n['studies']} published results on trial",
        f"Of the {n['gains']} gains that could be followed into later years, {n['gains_smaller']} got smaller, and the median kept {n['gains_kept']}%",
        f"one of {n['strategies']} strategies clearly gains, {n['costs:no']} clearly lose, and for {n['costs:not shown']} the data can't tell",
        f"Only {n['tested']} papers could be replicated on their own years. For the other {n['repeated:not testable']}",
        f"In {n['opened_once']} of the {n['studies']} studies the design was public before",
        f"{n['shared_days']} of the {n['opened_once']} share the same days",
        f"64 signals look alive. Now it's {n['signals_above']}",
        f"In four of the {n['repeated:reproduced']} cases",
        f"The {n['costs:no']} losses",
        f"{n['catalogue']} papers that public data can test",
    ):
        assert said in PAGE, said


def test_the_chart_of_signals():
    tables = [s.table("delay").set_index("Delay, s").loc[0.1] for s in build.STUDIES if s.slug in charts.SIGNALS]
    rows = [(row["At mid-prices"], row["At mid-prices"] - row["After regular fees"]) for row in tables]
    assert (sum(gain > 0 for gain, _ in rows), len(rows)) == (10, 11) and "Ten of these eleven signals gain something" in PAGE
    gain, cost = max(rows)
    assert f"The best one makes ${gain:.2f} on $10,000" in PAGE and f"${cost:.2f}" in PAGE
    bitcoin = build.study("predictable-horizon").table("contracts").set_index("Contract").loc["BTCUSDT"]
    assert f"still loses {-bitcoin['After regular fees, bp']:.1f} basis points" in PAGE and bitcoin["Book, bp"] < 0.2


def test_the_one_that_survived():
    study = build.study("execution-timing")
    saving = study.window(effect=study.traded)["net"]["estimate"]
    final = {a["question"]: a["estimate"] for a in json.loads((ROOT / "library" / "reserve" / "execution-timing.json").read_text(encoding="utf-8"))["answers"]}
    assert f"saves {100 * saving:.0f} cents on $10,000" in PAGE and f"it was {100 * final['main']:.0f} cents" in PAGE
    assert final["waiting"] > 10 * final["main"] and "more than ten times as much" in PAGE


def test_every_result_with_a_link_is_in_its_report():
    found = re.findall(r"^\*\*\[[^\]]*\]\(papers/([\w-]+)/README\.md\)\*\*(.*?)\n\n", TEXT, re.S | re.M)
    assert len(found) >= 3
    for slug, said in found:
        said = " ".join(re.sub(r"\$[\d,.]+|\d+ cents|April 2023|late 2026", " ", said).split())
        assert not missing(said, (PAPERS / slug / "README.md").read_text(encoding="utf-8")), slug
