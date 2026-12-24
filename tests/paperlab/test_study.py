"""The life of a study: sealed, published, opened, changed, reported."""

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
id = "late"
label = "The same in later data"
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
    return [mean_effect("spread", data["spread"], net=data["spread"] - 0.001),
            mean_effect("late", data["spread"]["1985":] / 2)]

def tables(study):
    return {"extra": pd.DataFrame({"Name": ["a", "b"], "Value": [1.234567, None], "Count": [1, 20]})}

seen = []
"""


class Sandbox:
    """A study inside its own git repository with a remote."""

    def __init__(self, tmp_path):
        self.root = tmp_path / "repository"
        self.folder = self.root / "papers" / "made-up"
        self.folder.mkdir(parents=True)
        self.write("study.toml", DESIGN)
        self.write("replicate.py", CODE)
        self.git("init", "-q", "-b", "main")
        subprocess.run(["git", "init", "-q", "--bare", str(tmp_path / "remote")], check=True)
        self.git("remote", "add", "origin", str(tmp_path / "remote"))

    def write(self, name, text):
        file = self.folder / name
        file.parent.mkdir(exist_ok=True)
        file.write_text(text)

    def git(self, *arguments):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *arguments], cwd=self.root,
                       check=True, capture_output=True)

    def publish(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "design")
        self.git("push", "-q", "origin", "main")

    @property
    def study(self):
        return Study(self.folder)


@pytest.fixture
def box(tmp_path, monkeypatch):
    sandbox = Sandbox(tmp_path)
    for module in (study, report):
        monkeypatch.setattr(module, "ROOT", sandbox.root)
        monkeypatch.setattr(module, "PAPERS", sandbox.root / "papers")
    return sandbox


# ------------------------------------------------------------------- the seal


def test_a_sealed_study_sees_only_the_sample(box):
    results = box.study.run()
    assert results["sealed"] and list(results["effects"]["spread"]["windows"]) == ["in_sample"]
    module = box.study.module("replicate")
    module.effects(box.study)
    assert module.seen == [pd.Timestamp("1989-12-31")]
    assert results["verdict"] == {"reproduction": decay.REPRODUCED}
    assert "sealed" in report.study_block(box.study, report.load(box.study))


def test_a_forgotten_cut_stops_the_run(box):
    box.write("replicate.py", CODE.replace("study.visible(", "("))
    with pytest.raises(RuntimeError, match="spread, late: uses data after 1989-12-31"):
        box.study.run()


def test_a_table_that_reaches_too_far_stops_the_run(box):
    box.write("replicate.py", CODE.replace('"Name": ["a", "b"]', '"Name": ["1980-01", "from 1990-02 on"]'))
    with pytest.raises(RuntimeError, match="the table extra"):
        box.study.run()


def test_opening_needs_a_design_that_is_already_public(box):
    box.write("reduce/helper.py", "x = 1\n")
    box.git("add", "papers/made-up/study.toml", "papers/made-up/replicate.py")
    box.git("commit", "-q", "-m", "design without its helper")
    box.git("push", "-q", "origin", "main")
    with pytest.raises(RuntimeError, match="all of its code"):
        box.study.finalize()
    box.git("add", "-A")
    box.git("commit", "-q", "-m", "helper")
    with pytest.raises(RuntimeError, match="push"):
        box.study.finalize()
    assert box.study.sealed
    box.git("push", "-q", "origin", "main")
    results = box.study.finalize()
    assert not box.study.sealed and len(results["openings"]) == 1 and results["moved_when_opened"] == []
    windows = results["effects"]["spread"]["windows"]
    assert list(windows) == ["in_sample", "before_sample", "after_sample", "until_publication", "after_publication"]
    assert windows["after_publication"]["from"] == "1992-07-31" and windows["until_publication"]["to"] == "1992-06-30"
    assert windows["until_publication"]["n"] + windows["after_publication"]["n"] == windows["after_sample"]["n"]
    assert results["verdict"] == {"reproduction": decay.REPRODUCED, "after_sample": decay.DECAYED, "tradable": decay.TRADABLE}
    assert results["effects"]["spread"]["break"]["date"][:4] in ("1989", "1990")


@pytest.mark.parametrize("change", ["replicate.py", "reduce/helper.py", "parameters.toml", "study.toml"])
def test_any_change_after_opening_seals_the_study_again(box, change):
    box.write("reduce/helper.py", "x = 1\n")
    box.write("parameters.toml", "x = 1\n")
    box.publish()
    box.study.finalize()
    text = (box.folder / change).read_text()
    box.write(change, text.replace("0.001", "0.0005").replace("x = 1", "x = 2").replace("published_t = 4.0", "published_t = 5.0"))
    assert box.study.sealed and report.stale([box.study]) and "Run the study again" in report.study_block(box.study, report.load(box.study))
    assert list(box.study.run()["effects"]["spread"]["windows"]) == ["in_sample"], "a variant cannot be tried on later data"
    with pytest.raises(RuntimeError, match="commit"):
        box.study.finalize()
    box.publish()
    assert len(box.study.finalize()["openings"]) == 2 and not report.stale([box.study])
    assert "corrected after that, so it is no longer blind; the numbers above come from commit" in report.study_block(box.study, report.load(box.study))


def test_prose_and_proofs_do_not_seal(box):
    box.publish()
    box.study.finalize()
    box.study.finalize()
    assert len(box.study.openings) == 1, "the same design again is not a new opening"
    box.write("study.toml", DESIGN.replace("free text", "another text"))
    box.write("README.md", "prose")
    box.write("Proof.lean", "theorem")
    assert not box.study.sealed and not report.stale([box.study])


def test_an_opening_before_the_design_is_told_but_does_not_open(box):
    old = [{"inherited": True, "opened": "1999-01-01", "effects": ["spread"], "note": "in an older project"}]
    box.write("results/openings.json", json.dumps(old))
    assert box.study.sealed and list(box.study.run()["effects"]["spread"]["windows"]) == ["in_sample"]
    box.publish()
    box.study.finalize()
    text = report.study_block(box.study, report.load(box.study))
    assert "Later data seen before this design existed, on 1999-01-01, in an older project: *High minus low*." in text and "The design was public" in text


def test_numbers_of_the_sample_that_move_are_reported(box):
    """The usual look-ahead: something is scaled with all the data there are."""
    box.write("replicate.py", CODE.replace('mean_effect("spread", data["spread"],', 'mean_effect("spread", data["spread"] / data["spread"].mean() / 100,'))
    box.publish()
    results = box.study.finalize()
    assert any(line.startswith("spread, in_sample") for line in results["moved_when_opened"])
    assert "moved when the later data were opened" in report.study_block(box.study, report.load(box.study))
    assert box.study.finalize()["moved_when_opened"], "running again does not hide it"


# ----------------------------------------------------------- windows and verdicts


def test_windows_never_overlap_and_cover_everything(box):
    box.publish()
    box.study.finalize()
    dates = pd.date_range("1960-01-31", "2020-12-31", freq="ME")
    masks = box.study.windows(dates)
    assert np.all(sum(masks[k].astype(int) for k in ("in_sample", "before_sample", "after_sample")) == 1)


def test_a_transfer_hides_everything_but_the_development_days(box):
    box.write("study.toml", DESIGN.replace('in_sample = ["1970-01", "1989-12"]', 'development = ["1970-01", "1974-12"]'))
    seen = box.study.visible(pd.DataFrame({"x": 1.0}, index=pd.date_range("1960-01-31", "2020-12-31", freq="ME")))
    assert (seen.index[0], seen.index[-1]) == (pd.Timestamp("1970-01-31"), pd.Timestamp("1974-12-31"))
    box.write("replicate.py", CODE.replace('data["spread"]["1985":] / 2', 'data["spread"] / 2'))
    box.publish()
    results = box.study.finalize()
    after = results["effects"]["spread"]["windows"]["after_sample"]
    assert after["n"] == 61 * 12 - 60 and "in_sample" not in results["effects"]["spread"]["windows"]
    assert results["verdict"]["reproduction"] == decay.NOT_TESTABLE and results["verdict"]["after_sample"] == decay.PRESENT
    assert "decay" not in results["effects"]["spread"]
    text = report.study_block(box.study, report.load(box.study))
    assert "Another market or period is used" in text and "all other days" in text
    assert "other data" in report.scoreboard([box.study])


def test_a_transfer_with_few_development_days_still_gives_a_table(box):
    box.write("study.toml", DESIGN.replace('in_sample = ["1970-01", "1989-12"]', 'development = ["1970-01", "1970-06"]'))
    text = report.study_block(box.study, box.study.run())
    table = [line for line in text.splitlines() if line.startswith("|") and "Reproduction" not in line][2:]
    assert "Published" in table[0] and {line.count("|") for line in table[:4]} == {3}


def test_a_study_without_later_data_does_not_break_the_front_page(box):
    box.write("replicate.py", CODE.replace('"2020-12-31"', '"1989-12-31"'))
    box.publish()
    assert box.study.finalize()["verdict"]["after_sample"] == decay.TOO_FEW
    assert "too few data" in report.scoreboard([box.study]) and "sealed" not in report.study_block(box.study, report.load(box.study))


def test_costs_that_are_known_for_a_part_only_give_no_verdict(box):
    box.write("replicate.py", CODE.replace('net=data["spread"] - 0.001', 'net=(data["spread"] - 0.001)[:"1995"]'))
    box.publish()
    assert box.study.finalize()["verdict"]["tradable"] == decay.NOT_TESTED


def test_the_tradable_effect_can_be_another_one(box):
    box.write("study.toml", DESIGN.replace('id = "late"', 'id = "late"\ntradable = true'))
    box.publish()
    assert box.study.finalize()["verdict"]["tradable"] == decay.NOT_A_STRATEGY


def test_no_effect_can_be_another_value_than_zero(box):
    """A ratio where 100 is a draw: 100.2 is not an effect that is '99 percent left'."""
    box.write("study.toml", DESIGN.replace("published = 1.0", "published = 101.0\nnull = 100.0"))
    box.write("replicate.py", CODE.replace('mean_effect("spread", data["spread"], net=data["spread"] - 0.001)',
                                           'mean_effect("spread", 1 + data["spread"])'))
    box.publish()
    results = box.study.finalize()
    effect = results["effects"]["spread"]
    assert effect["windows"]["in_sample"]["estimate"] == pytest.approx(101, abs=0.2) and effect["decay"]["kept"] == pytest.approx(0.2, abs=0.06)
    assert results["verdict"]["reproduction"] == decay.REPRODUCED and results["verdict"]["after_sample"] == decay.DECAYED


# --------------------------------------------------------------------- the pages


def test_reports_are_generated_and_stable(box):
    page = f"# Title\n\n{report.START}\nold\n{report.END}\n\nProse stays.\n"
    box.write("README.md", page + "\n<!-- table extra -->\nstale\n<!-- /table -->\nend\n"
                                  "<!-- table extra: Count, Name -->\nstale\n<!-- /table -->\n")
    (box.root / "README.md").write_text(page)
    box.publish()
    box.study.finalize()
    assert set(report.write_all()) == {"papers/made-up/README.md", "README.md"} and report.write_all() == []
    text = (box.folder / "README.md").read_text()
    assert "Prose stays." in text and "old" not in text.split("Prose")[0] and "stale" not in text
    assert "| a | 1.23 | 1 |\n| b |  | 20 |\n<!-- /table -->\nend" in text and "| 1 | a |\n| 20 | b |\n<!-- /table -->" in text
    assert "The same in later data, % per month (data 1985-01 to 2020-12)" in text and "the same after trading costs" in text
    front = (box.root / "README.md").read_text()
    assert "**1 study.**" in front and "Example and Sample (1992)" in front
    assert "- **A Made-Up Effect**: Those who do not read tests." in front
    results = json.loads((box.folder / "results" / "results.json").read_text())
    assert report.with_t(results["effects"]["spread"]["windows"]["in_sample"]) in text


def test_a_study_that_is_sealed_again_shows_no_later_table(box):
    code = CODE.replace('return {"extra"', 'return {} if study.sealed else {"extra"')
    box.write("replicate.py", code)
    box.write("README.md", f"{report.START}\n{report.END}\n<!-- table extra -->\n<!-- /table -->\n")
    box.publish()
    box.study.finalize()
    report.write_study(box.study)
    assert "| a | 1.23 | 1 |" in (box.folder / "README.md").read_text()
    box.write("replicate.py", code + "# corrected\n")
    box.study.run()
    report.write_study(box.study)
    text = (box.folder / "README.md").read_text()
    assert not (box.folder / "results" / "extra.csv").exists() and "| a |" not in text and "later data, which are sealed" in text
    assert "An earlier form of the design was opened on" in text


@pytest.mark.parametrize("old,new,problem", [
    ("main = true", "", "main"),
    ("published = 1.0", "published = -1.0", "above 'no effect'"),
    ("published_t = 4.0", "publised_t = 4.0", "unknown key publised_t"),
    ('where = "Table 1"', "", "where"),
    ('in_sample = ["1970-01", "1989-12"]', "", "in_sample"),
    ('id = "late"', 'id = "spread"', "differ"),
    ('doi = "10.0/none"', "", "doi"),
])
def test_bad_designs_are_refused(box, old, new, problem):
    box.write("study.toml", DESIGN.replace(old, new))
    with pytest.raises(ValueError, match=problem):
        box.study


@pytest.mark.parametrize("value,text", [
    (None, "–"), (0.0, "0.00"), (1.234, "1.23"), (-0.5, "−0.50"), (0.0123, "0.012"), (123.4, "123"), (-0.00001, "0.0000"),
])
def test_numbers_in_tables(value, text):
    assert report.number(value) == text


def test_stars_and_small_probabilities():
    assert report.with_t({"estimate": 0.5, "t": 2.0, "clear": False}) == "0.50 (2.0)"
    assert report.with_t({"estimate": 0.5, "t": 2.4, "clear": True}) == "0.50 (2.4)\\*"
    assert report.with_t({"estimate": 0.5, "t": None}) == "0.50"
    assert [report.chance(p) for p in (0.0004, 0.0234, 0.31)] == ["p < 0.001", "p = 0.023", "p = 0.31"]
    assert report.percent(-0.003) == "0%"
