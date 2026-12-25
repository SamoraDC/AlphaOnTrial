"""The calendar and the estimators of papers/pre-fomc-drift on made-up data with a known answer."""

import numpy as np
import pandas as pd
import pytest

from paperlab import stats
from paperlab.study import Study

study = Study("pre-fomc-drift")
drift, meetings = study.module("replicate"), study.module("meetings")


def made_up(rng, n=4000, every=31, extra=0.0, base=0.0):
    """Fat-tailed days in decimals; every 31st is a meeting and earns ``extra`` more."""
    meeting = np.arange(n) % every == every - 1
    return base + 0.01 * rng.standard_t(4, n) / np.sqrt(2.0) + extra * meeting, meeting


def test_a_meeting_counts_on_its_last_day_and_calls_do_not_count():
    page = ("<h5>February 2-3 Meeting - 1981</h5><h5 class='x'>January 31-February 1 Meeting - 1981</h5>"
            "<h5>May 18 Meeting - 1981</h5><h5>May 6 Conference Call - 1981</h5>")
    assert [f"{day:%m-%d}" for day in meetings.last_days(page)] == ["02-03", "02-01", "05-18"]


def test_the_extra_gain_is_the_difference_of_two_means():
    market, meeting = made_up(np.random.default_rng(1), extra=0.004)
    expected = 100.0 * (market[meeting].mean() - market[~meeting].mean())
    assert drift.extra_test(market, meeting).estimate == pytest.approx(expected)
    slope, t = drift.white_test(100.0 * market, meeting.astype(float))
    assert slope == pytest.approx(expected)
    error = 100.0 * np.sqrt(market[meeting].var() / meeting.sum() + market[~meeting].var() / (~meeting).sum())
    assert slope / t == pytest.approx(error)  # what the error of Huber and White is for two groups


def test_no_extra_gain_is_seldom_called_one():
    rng, alarms = np.random.default_rng(2), 0
    for _ in range(400):
        test = drift.extra_test(*made_up(rng))
        low, high = test.interval()
        alarms += low > 0 or high < 0
    assert 0.01 <= alarms / 400 <= 0.08


def test_runs_of_good_and_bad_meetings_are_seldom_called_a_gain():
    rng, alarms = np.random.default_rng(6), np.zeros(2)
    for _ in range(400):
        market, meeting = made_up(rng, 4175)
        run = np.zeros(meeting.sum())  # half of a unit of lasting luck: the error of the mean is 1.5 times that of unrelated meetings
        for i in range(1, len(run)):
            run[i] = 0.7 * run[i - 1] + np.sqrt(0.51) * rng.standard_normal()
        market[meeting] = 0.5 * 0.01 * run + np.sqrt(0.75) * market[meeting]
        intervals = [test(market, meeting).interval() for test in (drift.extra_test, drift.sharpe_gain)]
        alarms += [low > 0 or high < 0 for low, high in intervals]
    assert (alarms / 400 <= 0.1).all()  # 0.16 and 0.10 with one error over all days


def test_the_gain_in_the_sharpe_ratio_is_the_difference_of_two():
    market, meeting = made_up(np.random.default_rng(7), extra=0.004, base=0.0003)
    ours, shared = drift.sharpe_gain(market, meeting), stats.sharpe_difference(np.where(meeting, market, 0.0), market, drift.YEAR)
    assert ours.estimate == pytest.approx(shared.estimate)
    assert ours.std_error == pytest.approx(shared.std_error, rel=0.3)  # unrelated days: both errors estimate the same


def test_the_two_sharpe_ratios_agree_with_the_theorem():
    rng = np.random.default_rng(3)
    for extra, base, wins in ((0.005, 0.0002, True), (0.0, 0.002, False)):  # it takes 1 + the root of 31, 6.6 times as much
        market, meeting = made_up(rng, 40000, extra=extra, base=base)
        row = drift.share_row("made up", pd.DataFrame({"market": market, "meeting": meeting}))
        assert (row["Premium on meeting days %"] > row["Share needed %"]) == wins
        assert (row["Sharpe, only these days"] > row["Sharpe, always"]) == wins
        assert (drift.sharpe_gain(market, meeting).estimate > 0) == wins


def test_the_absent_share_is_one_minus_the_two_prices_of_risk():
    rng = np.random.default_rng(4)
    market, meeting = made_up(rng, 400000, extra=0.003, base=0.001)
    row = drift.share_row("made up", pd.DataFrame({"market": market, "meeting": meeting}))
    assert row["Capacity absent %"] == pytest.approx(75.0, abs=4.0)  # 0.1% on a usual day, 0.4% at a meeting, the same variance


def test_few_meetings_say_nothing():
    market, meeting = made_up(np.random.default_rng(5), 300)
    assert meeting.sum() < drift.FEW and drift.extra_test(market, meeting) is None and drift.sharpe_gain(market, meeting) is None

