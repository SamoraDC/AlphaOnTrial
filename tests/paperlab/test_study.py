"""The life of a study: sealed, published, opened, reported."""

import json
import subprocess

import numpy as np
import pandas as pd
import pytest

from paperlab import decay, report, study
from paperlab.study import Study

DESIGN = """
[paper]
title = "A Made-Up Effect"
authors = ["Ada Example", "Bo Sample"]
year = 1992
journal = "Journal of Tests"
doi = "10.0/none"
published = "1992-06"
topic = "Tests"

[windows]
in_sample = ["1970-01", "1989-12"]

[[effect]]
id = "spread"
label = "High minus low"
unit = "% per month"
published = 1.0
published_t = 4.0
where = "Table 1"
main = true

[[effect]]
id = "long_leg"
label = "High minus market"
unit = "% per month"

[summary]
note = "free text"
who_pays = "Those who do not read tests."
"""

CODE = """
import numpy as np
import pandas as pd
from paperlab.study import mean_effect

def effects(study):
    dates = pd.date_range("1960-01-31", "2020-12-31", freq="ME")
    noise = np.random.default_rng(1).normal(0, 0.005, len(dates))
    level = np.where(dates <= pd.Timestamp("1989-12-31"), 0.01, 0.002)
    data = study.visible(pd.DataFrame({"spread": level + noise}, index=dates))
    seen.append(data.index[-1])
    return [mean_effect("spread", data["spread"], net=data["spread"] - 0.001), mean_effect("long_leg", data["spread"] / 2)]

def tables(study):
    return {"extra": pd.DataFrame({"Name": ["a", "b"], "Value": [1.234567, None], "Count": [1, 20]})}

seen = []
"""


@pytest.fixture
def made_up(tmp_path, monkeypatch):
    """A study inside its own git repository with a remote."""
    root = tmp_path / "repository"
    folder = root / "papers" / "made-up"
    folder.mkdir(parents=True)
    (folder / "study.toml").write_text(DESIGN)
    (folder / "replicate.py").write_text(CODE)
    monkeypatch.setattr(study, "ROOT", root)
    monkeypatch.setattr(study, "PAPERS", root / "papers")
    monkeypatch.setattr(report, "ROOT", root)
    monkeypatch.setattr(report, "PAPERS", root / "papers")

    def git(*arguments):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *arguments], cwd=root,
                       check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    subprocess.run(["git", "init", "-q", "--bare", str(tmp_path / "remote")], check=True)
    git("remote", "add", "origin", str(tmp_path / "remote"))
    return folder, git


def test_a_sealed_study_sees_only_the_sample(made_up):
    folder, _ = made_up
    item = Study(folder)
    results = item.run()
    assert item.sealed and results["sealed"]
    assert list(results["effects"]["spread"]["windows"]) == ["in_sample"]
    module = item.load_code()
    module.effects(item)
    assert module.seen == [pd.Timestamp("1989-12-31")]
    assert results["verdict"] == {"reproduction": decay.REPRODUCED}
    assert "sealed" in report.study_block(item, report.load(item))


def test_opening_needs_a_design_that_is_already_public(made_up):
    folder, git = made_up
    with pytest.raises(RuntimeError, match="commit"):
        Study(folder).finalize()
    git("add", "papers")
    git("commit", "-q", "-m", "design")
    with pytest.raises(RuntimeError, match="push"):
        Study(folder).finalize()
    assert Study(folder).sealed
    git("push", "-q", "origin", "main")
    results = Study(folder).finalize()
    assert not Study(folder).sealed and len(results["openings"]) == 1
    windows = results["effects"]["spread"]["windows"]
    assert list(windows) == ["in_sample", "before_sample", "after_sample", "until_publication", "after_publication"]
    assert windows["after_publication"]["from"] == "1992-07-31"
    assert windows["until_publication"]["to"] == "1992-06-30"
    assert windows["until_publication"]["n"] + windows["after_publication"]["n"] == windows["after_sample"]["n"]
    assert results["verdict"]["after_sample"] in (decay.DECAYED, decay.VANISHED)
    assert results["effects"]["spread"]["break"]["date"][:3] in ("198", "199")


def test_every_change_of_the_code_after_opening_is_recorded(made_up):
    folder, git = made_up
    git("add", "papers")
    git("commit", "-q", "-m", "design")
    git("push", "-q", "origin", "main")
    Study(folder).finalize()
    Study(folder).finalize()
    assert len(Study(folder).openings) == 1, "the same design again is not a new opening"
    before = Study(folder).design_sha256
    (folder / "study.toml").write_text(DESIGN.replace("free text", "another text"))
    assert Study(folder).design_sha256 == before, "prose does not count"
    (folder / "replicate.py").write_text(CODE.replace("0.001", "0.0005"))
    assert "changed after the last recorded run" in report.study_block(Study(folder), Study(folder).run())
    with pytest.raises(RuntimeError, match="commit"):
        Study(folder).finalize()
    git("add", "papers")
    git("commit", "-q", "-m", "cheaper")
    git("push", "-q", "origin", "main")
    assert len(Study(folder).finalize()["openings"]) == 2


def test_reports_are_generated_and_stable(made_up):
    folder, git = made_up
    root = folder.parents[1]
    page = f"# Title\n\n{report.START}\nold\n{report.END}\n\nProse stays.\n"
    (folder / "README.md").write_text(page + "\n<!-- table extra -->\nstale\n<!-- /table -->\nend\n"
                                      "<!-- table extra: Count, Name -->\nstale\n<!-- /table -->\n")
    (root / "README.md").write_text(page)
    git("add", ".")
    git("commit", "-q", "-m", "design")
    git("push", "-q", "origin", "main")
    Study(folder).finalize()
    assert set(report.write_all()) == {"papers/made-up/README.md", "README.md"}
    assert report.write_all() == []
    text = (folder / "README.md").read_text()
    assert "Prose stays." in text and "old" not in text and "High minus low" in text
    assert "| a | 1.23 | 1 |\n| b |  | 20 |\n<!-- /table -->\nend" in text and "stale" not in text
    assert "| 1 | a |\n| 20 | b |\n<!-- /table -->" in text
    front = (root / "README.md").read_text()
    assert "**1 study.**" in front and "Example and Sample (1992)" in front
    assert "- **A Made-Up Effect**: Those who do not read tests." in front
    results = json.loads((folder / "results" / "results.json").read_text())
    assert report.with_t(results["effects"]["spread"]["windows"]["in_sample"]) in text


@pytest.mark.parametrize("old,new,problem", [
    ("main = true", "", "main"),
    ("published = 1.0", "published = -1.0", "positive"),
    ('where = "Table 1"', "", "where"),
    ('in_sample = ["1970-01", "1989-12"]', "", "in_sample"),
    ('id = "long_leg"', 'id = "spread"', "differ"),
    ('doi = "10.0/none"', "", "doi"),
])
def test_bad_designs_are_refused(made_up, old, new, problem):
    folder, _ = made_up
    (folder / "study.toml").write_text(DESIGN.replace(old, new))
    with pytest.raises(ValueError, match=problem):
        Study(folder)


def test_a_transfer_is_judged_against_the_published_number(made_up):
    folder, git = made_up
    text = DESIGN.replace('in_sample = ["1970-01", "1989-12"]', 'development = ["1970-01", "1970-12"]')
    (folder / "study.toml").write_text(text)
    sealed = Study(folder)
    assert sealed.cutoff == pd.Period("1970-12").end_time
    assert list(sealed.run()["effects"]["spread"]["windows"]) == ["development"]
    git("add", "papers")
    git("commit", "-q", "-m", "design")
    git("push", "-q", "origin", "main")
    results = Study(folder).finalize()
    assert results["verdict"]["reproduction"] == decay.NOT_TESTABLE
    assert results["effects"]["spread"]["windows"]["after_sample"]["from"] == "1971-01-31"


@pytest.mark.parametrize("value,text", [
    (None, "–"), (0.0, "0.00"), (1.234, "1.23"), (-0.5, "−0.50"), (0.0123, "0.012"), (123.4, "123"), (-0.00001, "0.0000"),
])
def test_numbers_in_tables(value, text):
    assert report.number(value) == text


def test_windows_never_overlap_and_cover_everything(made_up):
    folder, git = made_up
    git("add", "papers")
    git("commit", "-q", "-m", "design")
    git("push", "-q", "origin", "main")
    Study(folder).finalize()
    dates = pd.date_range("1960-01-31", "2020-12-31", freq="ME")
    masks = Study(folder).windows(dates)
    total = sum(masks[k].astype(int) for k in ("in_sample", "before_sample", "after_sample"))
    assert np.all(total == 1)
