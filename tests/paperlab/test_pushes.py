"""GitHub's own log of pushes has every design online before the result; catalogue/pushes.csv keeps the two times."""

import json

import pandas as pd

from paperlab.study import PAPERS, ROOT

TIMES = pd.read_csv(ROOT / "catalogue" / "pushes.csv", parse_dates=["design_on_github_utc", "results_on_github_utc"])


def test_every_opening_has_its_two_times_and_the_design_came_first():
    recorded = {file.parents[1].name: json.loads(file.read_text(encoding="utf-8")) for file in sorted(PAPERS.glob("*/results/openings.json"))}
    own = {slug: [o for o in openings if not o.get("inherited")] for slug, openings in recorded.items()}
    assert {(slug, k + 1, o["design_commit"][:9]) for slug, openings in own.items() for k, o in enumerate(openings)} == set(
        TIMES[["study", "opening", "design_commit"]].itertuples(index=False, name=None))
    once = {slug for slug, openings in recorded.items() if len(openings) == 1 and own[slug]}
    assert set(TIMES[TIMES["opened_once"] == "yes"]["study"]) == once
    assert (TIMES["design_on_github_utc"] < TIMES["results_on_github_utc"]).all()
