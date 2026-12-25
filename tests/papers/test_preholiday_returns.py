"""The calendar and the measures of papers/preholiday-returns on made-up data with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab.study import Study

holidays = Study("preholiday-returns").module("replicate")


def sessions(first: str, last: str) -> pd.DatetimeIndex:
    """Weekdays without the eight holidays; one on a Sunday closes the Monday, one on a Saturday nothing."""
    closed = []
    for year in range(int(first[:4]), int(last[:4]) + 1):
        closed += [d + pd.Timedelta(days=int(d.weekday() == 6)) for d in holidays.holiday_dates(year).values()]
    return pd.bdate_range(first, last).difference(pd.DatetimeIndex(closed))


@pytest.mark.parametrize("year, dates", [
    (1938, ["01-01", "02-22", "04-15", "05-30", "07-04", "09-05", "11-24", "12-25"]),
    (1940, ["01-01", "02-22", "03-22", "05-30", "07-04", "09-02", "11-21", "12-25"]),
    (1963, ["01-01", "02-22", "04-12", "05-30", "07-04", "09-02", "11-28", "12-25"]),
    (1982, ["01-01", "02-15", "04-09", "05-31", "07-04", "09-06", "11-25", "12-25"]),
])
def test_holidays_of_the_exchange(year, dates):
    assert [d.strftime("%m-%d") for d in holidays.holiday_dates(year).values()] == dates


def test_days_before_holidays():
    dates = sessions("1981-01-02", "1982-12-31").difference([pd.Timestamp("1982-12-24")])  # closed for Christmas on a Saturday
    found = holidays.days_before(dates)
    assert list(found.index[found.index.year == 1982].strftime("%m-%d")) == ["02-12", "04-08", "05-28", "07-02", "09-03", "11-24", "12-23", "12-31"]
    assert found.iloc[-1] == "New Year"  # 1 January 1983 is a Saturday: the Friday counts, as in the paper


@pytest.mark.parametrize("last, day", [("1982-11-22", "09-03"), ("1982-11-24", "11-24")])
def test_a_day_counts_only_when_the_holiday_is_next(last, day):
    assert holidays.days_before(sessions("1982-01-04", last)).index[-1].strftime("%m-%d") == day


def test_later_years_do_not_move_earlier_results():
    rng = np.random.default_rng(1)
    dates = sessions("1963-01-02", "1990-12-31")
    returns = pd.Series(rng.normal(0.0, 0.01, len(dates)), dates)
    early = returns[:"1982-12-31"]
    for measure in (holidays.excess, holidays.with_next_day):
        before = measure(early, holidays.days_before(early.index))
        pd.testing.assert_series_equal(before, measure(returns, holidays.days_before(dates))[: before.index[-1]])
        assert before.index[-1] <= early.index[-1]


def test_measures_find_what_was_put_in():
    dates = sessions("1963-01-02", "1982-12-31")
    chosen = holidays.days_before(dates)
    assert len(chosen) == 160
    drift = pd.Series(0.0001 * (dates.year - 1960), dates)  # good and bad years do not matter
    returns = drift.copy()
    returns[chosen.index] += 0.003
    assert holidays.excess(returns, chosen).to_numpy() == pytest.approx(0.003)
    away = ~holidays.turn_of_month(dates, 3)
    apart = holidays.excess(returns, chosen, away)
    assert apart.to_numpy() == pytest.approx(0.003) and 0 < len(apart) < 160
    next_days = dates[dates.get_indexer(chosen.index[:-1]) + 1]
    fading = pd.Series(0.0, dates)
    fading[chosen.index], fading[next_days] = 0.003, -0.003  # a push that is gone after one day
    both = holidays.with_next_day(fading, chosen)
    assert both.index.equals(next_days) and 0.0 < both.max() < 0.00025  # the fall also lowers the average of the other days a little
    monday = returns - drift + 0.002 * (dates.day_of_week == 0) + 0.001 * (dates.day_of_week == 4)
    test = holidays.coefficient(monday, holidays.dummies(dates, chosen), np.ones(len(dates), bool))
    assert test.estimate == pytest.approx(0.3) and np.isfinite(test.freedom)


def test_turn_of_the_month():
    dates = pd.bdate_range("1982-10-01", "1982-12-31")
    turn = dates[holidays.turn_of_month(dates, 3)]
    assert list(turn.strftime("%m-%d")) == ["10-01", "10-04", "10-05", "10-29", "11-01", "11-02", "11-03", "11-30", "12-01", "12-02", "12-03", "12-31"]


def test_an_effect_that_is_not_there_is_found_one_time_in_twenty():
    rng = np.random.default_rng(2)
    dates = sessions("1963-01-02", "1982-12-31")
    chosen = holidays.days_before(dates)
    columns, everything = holidays.dummies(dates, chosen), np.ones(len(dates), bool)
    found = []
    for _ in range(300):
        calm = np.exp(np.convolve(rng.normal(0.0, 0.15, len(dates) + 199), np.ones(200) / 200**0.5, "valid"))  # slow swings of the noise
        returns = pd.Series(0.01 * calm * rng.standard_t(4, len(dates)), dates)
        tests = [stats.mean_test(holidays.excess(returns, chosen)), holidays.coefficient(returns, columns, everything)]
        found.append([abs(test.t) > stats.quantile(0.975, test.freedom) for test in tests])
    assert (np.mean(found, axis=0) > 0.01).all() and (np.mean(found, axis=0) < 0.09).all()
