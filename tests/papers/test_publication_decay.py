"""The pooled estimates and the tables of the study, on made-up signals whose decay is known."""

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

FILE = Path(__file__).resolve().parents[2] / "papers" / "publication-decay" / "replicate.py"
spec = importlib.util.spec_from_file_location("publication_decay", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)


def made_up(seed=1, signals=60, noise=1.0, gap_share=0.7, later_share=0.4):
    """In-sample means near 1; 70 percent is left until publication and 40 percent after it."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range("1960-01-31", "2020-12-31", freq="ME")
    years = dates.year.to_numpy()[:, None]
    first = rng.integers(1960, 1970, signals)
    last = rng.integers(1985, 1998, signals)
    published = last + rng.integers(2, 7, signals)
    sample, gap = (years >= first) & (years <= last), (years > last) & (years <= published)
    later = years > published
    mean = rng.uniform(0.6, 1.4, signals)
    y = mean * (sample + gap_share * gap + later_share * later) + noise * rng.standard_normal((len(dates), signals))
    y += 0.3 * noise * rng.standard_normal((len(dates), 1))
    y = np.where(sample | gap | later, y, np.nan)
    about = pd.DataFrame({
        "LongDescription": "made up", "Authors": "Nobody", "Year": published, "Journal": "JF", "SampleStartYear": first,
        "SampleEndYear": last, "Cat.Data": np.where(np.arange(signals) % 2, "Price", "Accounting"),
        "Stock Weight": np.where(np.arange(signals) % 3, "EW", "VW"), "Test in OP": "port sort", "Return": 1.0, "T-Stat": 5.0,
    }, index=[f"S{i}" for i in range(signals)])
    return code.Data(dates, about, y, 0.25 * y, 0.75 * y, 0.5 * y, sample, gap, later, 10)


@pytest.fixture(scope="module")
def data():
    return made_up()


def everything(data):
    return np.ones(len(data.dates), bool)


def test_the_regression_recovers_the_decay(data):
    after = code.decline(data, everything(data), (0, 1))
    before = code.decline(data, everything(data), (1, 0))
    extra = code.decline(data, everything(data), (-1, 1))
    assert after.estimate == pytest.approx(60, abs=6) and before.estimate == pytest.approx(30, abs=8)
    assert extra.estimate == pytest.approx(after.estimate - before.estimate, abs=1e-9)
    assert code.decline(data, everything(data), (0, 1), month_effects=True).estimate == pytest.approx(60, abs=12)


def test_later_months_alone_give_the_same_answer(data):
    months = np.asarray(data.dates.year >= 2010)
    assert code.decline(data, months, (0, 1)).estimate == pytest.approx(60, abs=8)
    assert code.decline(data, months, (1, 0)) is None, "nobody is waiting for publication any more"
    assert code.decline(data, months, (0, 1), month_effects=True) is None


def test_early_months_with_few_published_signals_say_nothing(data):
    assert code.decline(data, np.asarray(data.dates.year <= 1988), (0, 1)) is None


def test_what_is_left_and_its_interval(data):
    share = code.left(data, data.later)
    assert share.estimate == pytest.approx(40, abs=6)
    assert code.left(data, data.sample).estimate == pytest.approx(100, abs=1e-9)
    assert code.left(data, data.sample).std_error == pytest.approx(0, abs=1e-9)


def test_the_interval_of_what_is_left_covers_the_truth():
    inside = 0
    for seed in range(150):
        d = made_up(seed=seed, signals=25, noise=4.0)
        low, high = code.left(d, d.later).interval()
        truth = 40.0
        inside += low < truth < high
    assert inside / 150 > 0.87  # weights of the signals vary with their means, a few points are lost


def test_every_table_is_built_when_the_study_is_open(data, monkeypatch):
    design = {"signals": {"minimum_months": 36, "clean_tests": ["port sort"], "minimum_signals": 10}}
    monkeypatch.setattr(code, "load", lambda study: data)
    monkeypatch.setattr(code, "monthly_costs", lambda study, d: pd.DataFrame(0.1, index=d.dates, columns=d.signals.index))
    tables = code.tables(SimpleNamespace(design=design, sealed=False))
    signals = tables["signals"]
    assert len(signals) == 60 and signals["Left %"].median() == pytest.approx(48, abs=12)
    assert np.allclose(signals["After sample %"] - signals["After costs %"], 0.1)
    assert np.allclose(signals["Short side share %"], 75)
    assert set(signals["Verdict"]) <= {"holds", "decayed", "still positive", "mostly gone", "inconclusive", "reversed", "nothing to follow"}
    assert tables["groups"].loc[0, "Number"] == 60 and tables["groups"].loc[0, "Left %"] == pytest.approx(40, abs=6)
    assert tables["groups"].set_index("Signals").loc[["Data: Accounting", "Data: Price"], "Number"].sum() == 60
    assert np.allclose(tables["sides"]["Share of the short side %"], 75)
    assert tables["verdicts"]["Signals"].sum() == 60
    calendar = tables["calendar"].set_index("Years")
    assert calendar.loc["2011–2015", "Left after publication %"] == pytest.approx(40, abs=10)
    assert pd.isna(calendar.loc["1976–1980", "Left after publication %"])


def test_a_sealed_study_shows_nothing_after_the_sample(data, monkeypatch):
    design = {"signals": {"minimum_months": 36, "clean_tests": ["port sort"], "minimum_signals": 10}}
    monkeypatch.setattr(code, "load", lambda study: data)
    monkeypatch.setattr(code, "monthly_costs", lambda study, d: pd.DataFrame(0.1, index=d.dates, columns=d.signals.index))
    tables = code.tables(SimpleNamespace(design=design, sealed=True))
    assert list(tables) == ["signals"] and not [c for c in tables["signals"] if "fter" in c or c == "Verdict"]


def test_the_counts_in_the_text_are_those_of_the_table():
    """Sentences with numbers that no generated table shows."""
    folder = FILE.parent
    if json.loads((folder / "results" / "results.json").read_text())["sealed"]:
        pytest.skip("the text speaks of the opened study")
    text = " ".join((folder / "README.md").read_text(encoding="utf-8").split())
    signals = pd.read_csv(folder / "results" / "signals.csv")
    good = signals[signals["Reproduced"] == "yes"]
    printed = signals[signals["Published %"].notna()]
    weighted = good[good["Value-weighted after sample %"].notna()]
    priced = good[good["After costs %"].notna()]
    count = good["Verdict"].value_counts()
    above = (good["Above zero after the sample"] == "yes").sum()
    assert above == count["holds"] + count["still positive"] + count["decayed"]
    assert good["Verdict"].isin(["nothing to follow"]).sum() == 0
    for sentence in (
        f"For the {len(printed)} signals whose paper prints a plain long-short return, our median is "
        f"{100 * (printed['In sample %'] / printed['Published %']).median():.0f}% of it",
        f"{(signals['Textbook t'] >= 1.96).sum()} of the {len(signals)} reach 1.96 in their own sample",
        f"by that measure {len(good)} are clearly above zero",
        f"So {above} signals are still clearly above zero, and {count['decayed']} of them are clearly smaller than before",
        f"{count['mostly gone']} have clearly lost more than half",
        f"For {count['inconclusive']}, about two in three",
        f"about {0.025 * len(good):.0f} of the {above} would be there by luck",
        f"{(good['Adjusted p'] < 0.05).sum()} pass at a false discovery rate of 5%",
        f"earns {weighted['Value-weighted after sample %'].mean():.2f}% a month after its sample instead of "
        f"{weighted['After sample %'].mean():.2f}%",
        f"{(weighted['Above zero by size'] == 'yes').sum()} of {len(weighted)} are clearly above zero instead of "
        f"{(weighted['Above zero after the sample'] == 'yes').sum()}",
        f"For {len(priced)} signals there is an estimate",
        f"falls from {priced['After sample %'].mean():.2f}% to {priced['After costs %'].mean():.2f}% a month",
        f"and {(priced['Above zero after costs'] == 'yes').sum()} stay clearly above zero",
        f"clearly above zero fell from 64 to {above}",
    ):
        assert sentence in text, sentence
