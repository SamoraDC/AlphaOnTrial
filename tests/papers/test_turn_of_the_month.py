"""The calendar and the sums of papers/turn-of-the-month on made-up data with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab.study import Study

turn = Study("turn-of-the-month").module("replicate")


def test_places_of_the_days_around_a_month_end():
    dates = pd.bdate_range("2001-01-01", "2001-04-30").drop("2001-03-30")  # a holiday on the last weekday of March
    days = turn.calendar(dates)
    april = days[days["cycle"] == days.loc["2001-04-10", "cycle"]]
    assert list(april.index[april["turn"]].strftime("%m-%d")) == ["03-29", "04-02", "04-03", "04-04"]
    assert list(april["after"][:5]) == [-1, 1, 2, 3, 4]
    assert april["before"].iloc[-1] == -2 and april.index[-1] == pd.Timestamp("2001-04-27")  # the 30th is day -1 of the next cycle


@pytest.mark.parametrize("end, last", [("2001-04-30", "2001-04-27"), ("2001-04-27", "2001-03-28"), ("2001-05-02", "2001-04-27")])
def test_a_month_counts_only_when_it_is_over(end, last):
    days = turn.calendar(pd.bdate_range("2001-01-01", end).drop("2001-03-30"))
    assert days.index[-1] == pd.Timestamp(last)


def test_later_days_do_not_move_earlier_cycles():
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("1990-01-01", "1999-12-31")
    returns = pd.Series(rng.normal(0.0, 0.01, len(dates)), dates)
    early = turn.turn_and_rest(returns[:"1995-06-30"])
    pd.testing.assert_frame_equal(early, turn.turn_and_rest(returns)[: early.index[-1]])
    assert early.index[-1] == pd.Timestamp("1995-06-29")


def test_the_excess_is_the_one_put_in_and_leaves_out_the_drift():
    dates = pd.bdate_range("1990-01-01", "1999-12-31")
    days = turn.calendar(dates)
    returns = pd.Series(0.0002, dates)
    assert turn.turn_and_rest(returns)["excess"].abs().max() < 1e-15
    returns[days.index[days["turn"]]] += 0.001
    parts = turn.turn_and_rest(returns)
    length = days.groupby("cycle").size().to_numpy()
    assert parts["excess"].to_numpy() == pytest.approx(0.004 * (1.0 - 4.0 / length))
    assert (parts["turn"] + parts["rest"]).to_numpy() == pytest.approx(0.0002 * length + 0.004)


def test_an_effect_that_is_not_there_is_found_one_time_in_twenty():
    rng = np.random.default_rng(2)
    dates = pd.bdate_range("1990-01-01", "2009-12-31")
    found = []
    for _ in range(200):
        calm = np.exp(np.convolve(rng.normal(0.0, 0.15, len(dates) + 199), np.ones(200) / 200**0.5, "valid"))  # slow swings of the noise
        excess = turn.turn_and_rest(pd.Series(0.01 * calm * rng.standard_t(4, len(dates)), dates))["excess"]
        found.append(abs(stats.mean_test(excess).t) > stats.quantile(0.975, stats.cosine_terms(len(excess))))
    assert 0.01 < np.mean(found) < 0.09
