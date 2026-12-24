"""
Tests of the parsers for the public data sources.

Every input is written by hand and every expected number is worked out in the test.
"""

import numpy as np
import pandas as pd
import pytest

from src.research import sources


def days(*texts):
    return pd.DatetimeIndex(list(texts))


# --- Kenneth French files -----------------------------------------------------------

PORTFOLIO_FILE = """This file was created by hand.

  Average Value Weighted Returns -- Monthly
,Lo PRIOR,Hi PRIOR
192607,   -1.50,  3.25
192608,  -99.99,  -999
192802,    0.00, -9.99

  Average Equal Weighted Returns -- Monthly
,Lo PRIOR,Hi PRIOR
192607,    7.00,  8.00
192608,    9.00, 10.00
192802,   11.00, 12.00

  Average Value Weighted Returns -- Annual
,Lo PRIOR,Hi PRIOR
  1926,   50.00, 60.00

  Average Equal Weighted Returns -- Annual
,Lo PRIOR,Hi PRIOR
  1926,   70.00, 80.00

  Number of Firms in Portfolios
,Lo PRIOR,Hi PRIOR
192607,      40,    41

Copyright
"""


def test_french_value_table_is_decimal_with_month_ends_and_missing_codes():
    table = sources.french_table(PORTFOLIO_FILE, "value")
    assert list(table.columns) == ["Lo PRIOR", "Hi PRIOR"]
    assert list(table.index) == list(days("1926-07-31", "1926-08-31", "1928-02-29"))
    expected = [[-0.015, 0.0325], [np.nan, np.nan], [0.0, -0.0999]]
    np.testing.assert_allclose(table.to_numpy(), expected, rtol=1e-12)


def test_french_equal_table_is_not_the_value_table():
    table = sources.french_table(PORTFOLIO_FILE, "equal")
    np.testing.assert_allclose(table.to_numpy(), [[0.07, 0.08], [0.09, 0.10], [0.11, 0.12]], rtol=1e-12)


def test_french_weighting_is_chosen_by_title_not_by_position():
    text = """  Average Equal Weighted Returns -- Monthly
,A
200001, 2.00

  Average Value Weighted Returns -- Monthly
,A
200001, 1.00
"""
    assert sources.french_table(text, "value").iloc[0, 0] == pytest.approx(0.01)
    assert sources.french_table(text, "equal").iloc[0, 0] == pytest.approx(0.02)


def test_french_annual_tables_are_skipped_and_values_stay_in_percent():
    sections = sources.parse_french_sections(PORTFOLIO_FILE)
    assert [title for title, _ in sections] == [
        "Average Value Weighted Returns -- Monthly",
        "Average Equal Weighted Returns -- Monthly",
        "Number of Firms in Portfolios",
    ]
    assert sections[0][1].loc["1926-07-31", "Hi PRIOR"] == 3.25


def test_french_single_untitled_monthly_table():
    text = "Created by hand.\n\n,Mkt-RF,RF\n202401,  0.71, 0.47\n\n Annual Factors: January-December\n,Mkt-RF,RF\n  2024, 19.00, 5.00\n"
    table = sources.french_table(text)
    assert list(table.index) == list(days("2024-01-31"))
    assert table.iloc[0].tolist() == pytest.approx([0.0071, 0.0047])
    with pytest.raises(ValueError, match="equal-weighted"):
        sources.french_table(text, "equal")


def test_french_daily_dates_are_not_moved_to_month_end():
    text = ",Mkt-RF,RF\n20240102, -0.50, 0.02\n20240103,  1.00, 0.02\n"
    table = sources.french_table(text)
    assert list(table.index) == list(days("2024-01-02", "2024-01-03"))
    assert table["Mkt-RF"].tolist() == pytest.approx([-0.005, 0.01])


def test_french_rejects_unknown_weighting_and_empty_file():
    with pytest.raises(ValueError, match="weighting"):
        sources.french_table(PORTFOLIO_FILE, "median")
    with pytest.raises(ValueError, match="No data table"):
        sources.french_table("nothing here\n")


# --- Yahoo chart responses ------------------------------------------------------------

def chart(rows, times=None, zone="America/New_York"):
    """rows: (date, open, high, low, close, adjusted, volume); 15:00 UTC unless ``times``."""
    times = times or [f"{row[0]}T15:00" for row in rows]
    cols = list(zip(*rows))
    quote = dict(zip(("open", "high", "low", "close"), (list(c) for c in cols[1:5])))
    quote["volume"] = list(cols[6])
    return {"chart": {"result": [{
        "meta": {"exchangeTimezoneName": zone},
        "timestamp": [int(pd.Timestamp(t, tz="UTC").timestamp()) for t in times],
        "indicators": {"quote": [quote], "adjclose": [{"adjclose": list(cols[5])}]},
    }]}}


def one_day(open_, high, low, close, adjusted, volume=500):
    """The parsed second day after a first day closing at 100 (adjusted 100)."""
    out = sources.parse_yahoo_chart(chart([
        ("2024-01-02", 100, 100, 100, 100, 100, 1),
        ("2024-01-03", open_, high, low, close, adjusted, volume),
    ]))
    return out.iloc[0], out.attrs["bad_opens"]


def test_yahoo_legs_compound_to_total_return_and_first_row_is_dropped():
    out = sources.parse_yahoo_chart(chart([
        ("2024-01-02", 99, 101, 98, 100, 50, 10),
        ("2024-01-03", 101, 103, 100, 102, 51, 20),
        ("2024-01-04", 100, 103, 99, 101, 50.49, 30),
    ]))
    assert list(out.index) == list(days("2024-01-03", "2024-01-04"))
    assert list(out.columns) == ["overnight", "intraday", "volume"]
    assert out["intraday"].tolist() == pytest.approx([102 / 101 - 1, 0.01])
    # total returns are +2% and -1%
    assert out["overnight"].tolist() == pytest.approx([1.02 * 101 / 102 - 1, 0.99 / 1.01 - 1])
    compounded = (1 + out["overnight"]) * (1 + out["intraday"]) - 1
    assert compounded.tolist() == pytest.approx([0.02, -0.01])
    assert out["volume"].tolist() == [20, 30]


def test_yahoo_dividend_raises_the_overnight_leg():
    # A 2 dollar dividend: the price gaps from 100 to 98, the adjusted close was 98 already.
    out = sources.parse_yahoo_chart(chart([
        ("2024-01-02", 100, 100, 100, 100, 98, 1),
        ("2024-01-03", 98, 99, 98, 99, 99, 1),
    ]))
    assert out["overnight"].iloc[0] == pytest.approx(0.0, abs=1e-12)  # without the dividend -2%
    assert out["intraday"].iloc[0] == pytest.approx(99 / 98 - 1)


def test_yahoo_split_changes_nothing():
    # The raw close halves, the adjusted close does not.
    out = sources.parse_yahoo_chart(chart([
        ("2024-01-02", 100, 100, 100, 100, 50, 1),
        ("2024-01-03", 50, 51, 50, 51, 51, 1),
    ]))
    assert out["overnight"].iloc[0] == pytest.approx(0.0, abs=1e-12)
    assert out["intraday"].iloc[0] == pytest.approx(0.02)


@pytest.mark.parametrize("zone, times", [
    # 01:00 UTC is still the previous evening in New York.
    ("America/New_York", ["2024-01-03T01:00", "2024-01-04T01:00", "2024-01-05T01:00"]),
    # 23:00 UTC is already the next morning in Tokyo.
    ("Asia/Tokyo", ["2024-01-01T23:00", "2024-01-02T23:00", "2024-01-03T23:00"]),
])
def test_yahoo_timestamps_become_exchange_dates(zone, times):
    rows = [("unused", 10, 10, 10, 10, 10, 1)] * 3
    out = sources.parse_yahoo_chart(chart(rows, times, zone))
    assert list(out.index) == list(days("2024-01-03", "2024-01-04"))


def test_yahoo_duplicated_day_keeps_the_last_row_and_incomplete_rows_are_dropped():
    out = sources.parse_yahoo_chart(chart([
        ("2024-01-02", 100, 100, 100, 100, 100, 1),
        ("2024-01-03", 100, 105, 100, 104, 104, 2),
        ("2024-01-03", 100, 102, 100, 102, 102, 3),
        ("2024-01-04", None, 108, 100, 107, 107, 4),
        ("2024-01-05", 102, 108, 100, None, 107, 4),
        ("2024-01-08", 102, 108, 100, 107, None, 4),
        ("2024-01-09", 102, 108, 100, 107.1, 107.1, None),
    ]))
    assert list(out.index) == list(days("2024-01-03", "2024-01-09"))
    assert out["intraday"].tolist() == pytest.approx([0.02, 0.05])
    assert out["overnight"].tolist() == pytest.approx([0.0, 0.0], abs=1e-12)
    assert out["volume"].tolist() == [3, 0]  # missing volume is zero


@pytest.mark.parametrize("open_, high, low, close", [
    (110, 103, 99, 101),   # open above the day's high
    (90, 103, 99, 101),    # open below the day's low
    (120, 121, 100, 101),  # +20% at the open, undone by the close
    (88, 101, 88, 101),    # -12% at the open, undone by the close
])
def test_yahoo_misprinted_open(open_, high, low, close):
    day, bad = one_day(open_, high, low, close, close)
    assert bad == 1
    assert day["intraday"] == 0.0
    assert day["overnight"] == pytest.approx(close / 100 - 1)  # the return is kept
    assert day["volume"] == 0.0


@pytest.mark.parametrize("open_, high, low, close", [
    (120, 122, 119, 121),        # gap up that holds
    (80, 82, 79, 81),            # gap down that holds
    (100, 121, 99, 120),         # large move during the day
    (120, 121, 105, 106),        # large reversal, but the day still ends 6% up
    (111, 112, 103, 104),        # 11% gap, only 6% of it undone during the day
    (109, 110, 99, 100),         # 9% gap undone: below the 10% threshold
    (103.05, 103, 99, 101),      # a rounding error above the high is tolerated
    (98.95, 103, 99, 101),       # and below the low
])
def test_yahoo_real_moves_are_kept(open_, high, low, close):
    day, bad = one_day(open_, high, low, close, close)
    assert bad == 0
    assert day["overnight"] == pytest.approx(open_ / 100 - 1)
    assert day["intraday"] == pytest.approx(close / open_ - 1)
    assert day["volume"] == 500


# --- T-bills and calendar -------------------------------------------------------------

def test_fred_dots_and_blanks_are_missing():
    text = "observation_date,DTB3\n2024-01-02,5.25\n2024-01-03,.\n2024-01-04,\n2024-01-05,5.00\n"
    series = sources.parse_fred(text)
    assert list(series.index) == list(days("2024-01-02", "2024-01-05"))
    assert series.tolist() == [5.25, 5.00]


def test_bills_use_the_previous_rate_actual_days_and_carry_missing_quotes():
    # Thu, Fri, Mon, Tue; no quote on Friday.
    rates = pd.Series([3.6, 7.2, 1.8], index=days("2024-01-04", "2024-01-08", "2024-01-09"))
    sessions = days("2024-01-04", "2024-01-05", "2024-01-08", "2024-01-09")
    got = sources.bill_returns(rates, sessions)
    assert list(got.index) == list(sessions)
    assert np.isnan(got.iloc[0])
    # 3.6% for 1 day; 3.6% carried over 3 days; Monday's 7.2% for 1 day
    assert got.iloc[1:].tolist() == pytest.approx([0.036 / 360, 0.036 * 3 / 360, 0.072 / 360])


def test_bills_use_a_quote_from_a_day_that_is_not_a_session():
    rates = pd.Series([3.6, 7.2], index=days("2024-01-04", "2024-01-06"))
    got = sources.bill_returns(rates, days("2024-01-05", "2024-01-08", "2024-01-09"))
    assert got.iloc[1:].tolist() == pytest.approx([0.036 * 3 / 360, 0.072 / 360])


def etf_frame(dates):
    return pd.DataFrame({"overnight": 0.01, "intraday": 0.02, "volume": 100.0}, index=days(*dates))


def test_align_blank_before_listing_and_zero_for_a_later_missing_session():
    sessions = days("2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05", "2024-01-08")
    out = sources.align_to_sessions(etf_frame(["2024-01-03", "2024-01-05"]), sessions)
    assert list(out.index) == list(sessions)
    assert out.iloc[0].isna().all()
    assert out.loc["2024-01-03"].tolist() == [0.01, 0.02, 100.0]
    assert out.loc["2024-01-04"].tolist() == [0.0, 0.0, 0.0]
    assert out.loc["2024-01-08"].tolist() == [0.0, 0.0, 0.0]  # also at the end
    assert out.attrs["missing_sessions"] == 2


def test_align_rejects_a_row_that_is_not_a_session():
    with pytest.raises(ValueError, match="1 rows are not trading sessions, first 2024-01-06"):
        sources.align_to_sessions(etf_frame(["2024-01-05", "2024-01-06"]), days("2024-01-05", "2024-01-08"))


def test_french_never_answers_with_the_other_weighting():
    only_equal = PORTFOLIO_FILE[PORTFOLIO_FILE.index("  Average Equal") : PORTFOLIO_FILE.index("  Average Value Weighted Returns -- Annual")]
    with pytest.raises(ValueError, match="value-weighted"):
        sources.french_table(only_equal, "value")
