"""The life of a study: sealed, published, opened, changed, reported."""

import json
import re
import shutil
import subprocess

import numpy as np
import pandas as pd
import pytest

from paperlab import decay, figures, report, study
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
        self.engine = self.root / "src" / "paperlab"
        self.engine.mkdir(parents=True)
        for name in (*study.CORE, "crypto", "library"):
            shutil.copy(study.ENGINE_FOLDER / f"{name}.py", self.engine)
        self.write("study.toml", DESIGN)
        self.write("replicate.py", CODE)
        self.write("README.md", f"{report.START}\n{report.END}\n")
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
    monkeypatch.setattr(study, "ENGINE_FOLDER", sandbox.engine)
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


@pytest.mark.parametrize("column", ['"Name": ["1980-01", "from 1990-02 on"]', '"Year": [1980, 1990]', '"Years": ["1980–1984", "1990–1994"]'])
def test_a_table_that_reaches_too_far_stops_the_run(box, column):
    box.write("replicate.py", CODE.replace('"Name": ["a", "b"]', column))
    with pytest.raises(RuntimeError, match="the table extra"):
        box.study.run()
    box.write("replicate.py", CODE.replace('"Name": ["a", "b"]', column.replace("1990", "1985").replace("1994", "1989")))
    assert box.study.run()["sealed"]


def test_shared_readers_stop_at_the_sample_even_without_visible(box):
    """A scale taken from all the data before the cut: the most common way to look ahead."""
    code = CODE.replace("def effects(study):", "from paperlab import sources\n\n@sources.limited\ndef read(table):\n    return table\n\ndef effects(study):")
    code = code.replace("data = study.visible(", "data = read(").replace('mean_effect("spread", data["spread"],',
                                                                         'mean_effect("spread", data["spread"] / data["spread"].mean() / 100,')
    box.write("replicate.py", code)
    assert box.study.run()["effects"]["spread"]["windows"]["in_sample"]["to"] == "1989-12-31"
    box.publish()
    assert any("spread in_sample estimate" in line for line in box.study.finalize()["openings"][0]["moved"])


@pytest.mark.parametrize("old,new,problem", [
    ('mean_effect("spread", data["spread"],', 'mean_effect("spread", data["spread"][::-1],', "in order"),
    ('data["spread"]["1985":] / 2)', 'data["spread"]["1985":] / 2, net=data["spread"])', None),
    ('data["spread"], net=data["spread"] - 0.001)', 'data["spread"])', None),
])
def test_what_the_rules_cannot_judge_stops_the_run(box, old, new, problem):
    box.write("replicate.py", CODE.replace(old, new))
    if problem:
        with pytest.raises(ValueError, match=problem):
            box.study.run()
    else:
        assert box.study.run()["sealed"]
    both = CODE.replace('data["spread"], net=data["spread"] - 0.001)', 'data["spread"])').replace('["1985":] / 2)', '["1985":] / 2, net=data["spread"])')
    box.write("replicate.py", both)
    with pytest.raises(ValueError, match="spread decides whether the paper can be traded but has no net"):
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
    assert not box.study.sealed and len(results["openings"]) == 1 and results["openings"][0]["moved"] == []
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
    assert "corrected after that, so it is no longer blind; the design used here is that of commit" in report.study_block(box.study, report.load(box.study))


def test_the_shared_code_must_be_public_and_a_change_of_it_makes_results_old(box):
    box.publish()
    with (box.engine / "stats.py").open("a") as file:
        file.write("\nEXTRA = 1\n")
    with pytest.raises(RuntimeError, match="shared code"):
        box.study.finalize()
    box.publish()
    box.study.finalize()
    assert not report.stale([box.study])
    text = (box.engine / "stats.py").read_text()
    (box.engine / "stats.py").write_text(text + "\n# a comment changes no number\n")
    assert not report.stale([box.study])
    (box.engine / "stats.py").write_text(text + "\nEXTRA = 2\n")
    assert "run it again" in report.stale([box.study])[0] and not box.study.sealed
    box.study.run()
    assert not report.stale([box.study]) and "were corrected after the opening" in report.study_block(box.study, report.load(box.study))


def test_shared_code_counts_only_where_it_is_used(box):
    for name, text in (("books.py", "from paperlab import crypto\n"), ("books.rs", "fn main() {}\n"), ("other.py", "x = 1\n")):
        (box.engine / name).write_text(text)
    box.write("help.py", "from paperlab.books import read\n")
    assert [f.name for f in study.engine_files(box.study)] == ["books.py", "books.rs", "crypto.py", "decay.py", "sources.py", "stats.py", "study.py"]
    before = study.engine_sha256(box.study)
    (box.engine / "other.py").write_text("x = 2\n")
    (box.engine / "library.py").write_text("x = 2\n")
    assert study.engine_sha256(box.study) == before
    for name in ("books.rs", "crypto.py"):
        (box.engine / name).write_text("y = 3\n")
        before, old = study.engine_sha256(box.study), before
        assert before != old, name


def test_code_that_changes_while_it_runs_is_not_accepted(box):
    box.write("replicate.py", CODE.replace("def tables(study):", "def tables(study):\n    (study.path / 'more.py').write_text('x = 1')"))
    with pytest.raises(RuntimeError, match="changed while it ran"):
        box.study.run()


def test_neither_a_link_nor_an_unpublished_deletion_opens_the_data(box, tmp_path):
    box.write("helper.py", "x = 1\n")
    box.publish()
    (box.folder / "helper.py").unlink()
    with pytest.raises(RuntimeError, match="commit the design"):
        box.study.finalize()
    box.git("commit", "-q", "-a", "-m", "without the helper")
    with pytest.raises(RuntimeError, match="push"):
        box.study.finalize()
    (tmp_path / "elsewhere.py").write_text("x = 1\n")
    (box.folder / "link.py").symlink_to(tmp_path / "elsewhere.py")
    with pytest.raises(ValueError, match="link.py"):
        box.study.design_sha256


def test_openings_cannot_be_forgotten(box):
    box.publish()
    box.study.finalize()
    box.write("replicate.py", CODE.replace("0.001", "0.0005"))
    box.publish()
    (box.folder / "results" / "openings.json").unlink()
    with pytest.raises(RuntimeError, match="lost openings that git remembers"):
        box.study.finalize()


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


def test_numbers_of_the_sample_that_move_are_reported(box, monkeypatch):
    """The usual look-ahead: something is scaled with all the data there are, also when the first open run breaks off."""
    scale = 'data["spread"] / data["spread"].mean() / 100'
    box.write("replicate.py", CODE.replace('mean_effect("spread", data["spread"], net=data["spread"]', f'mean_effect("spread", {scale}, net={scale}'))
    box.publish()
    run, runs = Study.run, []

    def broken(self):
        runs.append(1)
        if len(runs) == 2:
            raise ConnectionError("download cut")
        return run(self)

    monkeypatch.setattr(Study, "run", broken)
    with pytest.raises(ConnectionError):
        box.study.finalize()
    for _ in range(3):  # neither finalize nor run hides it afterwards
        box.study.finalize()
        moved = box.study.run()["openings"][-1]["moved"]
        assert any(line.startswith("spread in_sample estimate") for line in moved) and any(" net " in line for line in moved)
        assert "moved when the later data were opened" in report.study_block(box.study, report.load(box.study))
    assert len(box.study.openings) == 1


# ----------------------------------------------------------- windows and verdicts


def test_windows_never_overlap_and_cover_everything(box):
    box.publish()
    box.study.finalize()
    dates = pd.date_range("1960-01-31", "2020-12-31", freq="ME")
    masks = box.study.windows(dates)
    assert np.all(sum(masks[k].astype(int) for k in ("in_sample", "before_sample", "after_sample")) == 1)


def test_a_sealed_figure_shows_the_sample_only(box):
    box.study.run()
    current = box.study
    effect = current.module("replicate").effects(current)[0]
    blocks = figures.blocks(current, effect, 5.0)
    assert (blocks[0].middle.year, blocks[-1].middle.year) == (1972, 1987)
    box.publish()
    box.study.finalize()
    current = box.study
    assert figures.blocks(current, current.module("replicate").effects(current)[0], 5.0)[-1].later


def test_a_year_dated_at_its_end_covers_that_year(box):
    """Half-life of yearly data: the first later year is part of the decay."""
    yearly = CODE.replace('pd.date_range("1960-01-31", "2020-12-31", freq="ME")', 'pd.date_range("1960-12-31", "2020-12-31", freq="YE")')
    box.write("replicate.py", yearly.replace("0.005, len(dates)", "0.001, len(dates)"))
    box.publish()
    kept = box.study.finalize()["effects"]["spread"]["decay"]
    assert kept["half_life_years"] == pytest.approx(decay.half_life(kept["kept"], 0.0, 31.0), rel=0.01)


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
    assert "It comes from another market or period" in text and "all other days" in text and "(95% interval " in text
    box.write("replicate.py", CODE.replace("study.visible(", "(").replace('"2020-12-31"', '"1974-12-31"').replace('["1985":]', ""))
    with pytest.raises(RuntimeError, match="outside 1970-01-01 to 1974-12-31"):
        box.study.run()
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
    with pytest.raises(ValueError, match="late decides whether the paper can be traded but has no net"):
        box.study.run()
    box.write("replicate.py", CODE.replace('["1985":] / 2)', '["1985":] / 2, net=data["spread"] / 2 - 0.01)'))
    box.publish()
    assert box.study.finalize()["verdict"]["tradable"] == decay.LOSES
    assert "0.099 → −0.90" in report.scoreboard([box.study])


def test_a_panel_is_judged_by_its_dates(box):
    """Fourteen months are too few, however many stocks there are in each."""
    code = CODE.replace('"2020-12-31", freq', '"1991-02-28", freq').replace("from paperlab.study import mean_effect", "from dataclasses import replace\nfrom paperlab.study import mean_effect")
    code = code.replace('return [mean_effect("spread", data["spread"], net=data["spread"] - 0.001),',
                        'panel = mean_effect("spread", data["spread"], net=data["spread"] - 0.001)\n    return [replace(panel, estimate=lambda mask: panel.estimate(mask)._replace(n=5000)),')
    box.write("replicate.py", code)
    box.publish()
    assert box.study.finalize()["verdict"] == {"reproduction": decay.REPRODUCED, "after_sample": decay.TOO_FEW, "tradable": decay.TOO_FEW}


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


@pytest.mark.parametrize("authors, said", [
    (["Rama Cont", "Arseniy Kukanov", "Sasha Stoikov"], "Cont et al. (2014), QF"), (["Mark M. Carhart"], "Carhart (2014), QF"),
    ("Albers, Cucuringu, Howison and Shestopaloff", "Albers et al. (2014), QF"), ("Budish and Cramton", "Budish and Cramton (2014), QF")])
def test_a_citation_from_a_list_or_from_one_text(authors, said):
    assert report.citation({"authors": authors, "year": 2014, "journal": "Quantitative Finance", "journal_short": "QF"}) == said


def test_reports_are_generated_and_stable(box):
    page = f"# Title\n\n{report.START}\nold\n{report.END}\n\nProse stays.\n"
    box.write("README.md", page + "\n<!-- table extra -->\nstale\n<!-- /table -->\nend\n"
                                  "<!-- table extra: Count, Name -->\nstale\n<!-- /table -->\n")
    scores = box.root / report.SCORES
    scores.parent.mkdir()
    scores.write_text(page)
    box.publish()
    box.study.finalize()
    old = {"papers/made-up/README.md", "library/SCOREBOARD.md"}
    assert set(report.write_all(save=False)) == old and scores.read_text() == page  # a check changes nothing
    assert set(report.write_all()) == old and report.write_all() == [] == report.write_all(save=False)
    text = (box.folder / "README.md").read_text()
    assert "Prose stays." in text and "old" not in text.split("Prose")[0] and "stale" not in text
    assert "| a | 1.23 | 1 |\n| b |  | 20 |\n<!-- /table -->\nend" in text and "| 1 | a |\n| 20 | b |\n<!-- /table -->" in text
    assert "The same in later data, % per month (data 1985-01 to 2020-12)" in text and "the same after trading costs" in text
    board = scores.read_text()
    assert "**1 study.**" in board and "Example and Sample (1992)" in board and "(../papers/made-up/README.md)" in board
    assert "- **A Made-Up Effect**: Those who do not read tests." in board
    results = json.loads((box.folder / "results" / "results.json").read_text())
    assert report.with_t(results["effects"]["spread"]["windows"]["in_sample"]) in text


def test_a_misspelt_table_mark_is_not_overlooked(box):
    box.write("README.md", f"{report.START}\n{report.END}\n<!--  table extra -->\n9.99\n<!-- /table -->\n")
    box.study.run()
    with pytest.raises(ValueError, match="misspelt"):
        report.write_study(box.study)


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


def test_a_catalogue_without_results_can_be_studied(box):
    """A book that lists strategies and says nothing about their profit: the later data are all there is."""
    no_number = DESIGN.replace('published = 1.0\npublished_t = 4.0\nwhere = "Table 1"\n', "").replace('topic = "Tests"', 'topic = "Tests"\nno_result = "A list."')
    box.write("study.toml", no_number.replace('in_sample = ["1970-01", "1989-12"]', 'development = ["1970-01-01", "1974-12-31"]'))
    box.publish()
    verdict = box.study.finalize()["verdict"]
    assert verdict["reproduction"] == "not testable" and verdict["after_sample"] == "present"
    report.write_study(box.study)
    assert "| – | other data |" in report.scoreboard([box.study])


@pytest.mark.parametrize("old,new,problem", [
    ("main = true", "", "main"),
    ('published = 1.0\npublished_t = 4.0\nwhere = "Table 1"\n', "", "no_result"),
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
    (None, "–"), (0.0, "0.00"), (1.234, "1.23"), (-0.5, "−0.50"), (0.0123, "0.012"), (123.4, "123"), (-0.00001, "−0.000010"), (1e-9, "0.00"),
])
def test_numbers_in_tables(value, text):
    assert report.number(value) == text


def test_stars_and_small_probabilities():
    assert report.with_t({"estimate": 0.5, "t": 2.0, "clear": False}) == "0.50 (2.0)"
    assert report.with_t({"estimate": 0.5, "t": 2.4, "clear": True}) == "0.50 (2.4)\\*"
    assert report.with_t({"estimate": 0.5, "t": None}) == "0.50"
    assert [report.chance(p) for p in (0.0004, 0.0234, 0.31)] == ["p < 0.001", "p = 0.023", "p = 0.31"]
    assert report.percent(-0.003) == "0%"


def test_no_study_keeps_results_on_the_study_object():
    """``finalize`` estimates twice with the same object: the open pass would find the rows of the sealed one and see no later day."""
    known = {"execution-timing"}  # its first open pass did so; it was run again in a new process, and its report says it
    keeps = {file.parent.name for file in sorted((study.ROOT / "papers").glob("*/*.py"))
             if re.search(r"\bstudy\.\w+ *=[^=]|setattr\(study\b", file.read_text(encoding="utf-8"))}
    assert keeps <= known
