"""
Tests of the data builder: the pure parsers and ``build.build``.

Every input is written by hand and every expected number is worked out in the test.
Nothing here uses the network.
"""

import hashlib
import io
import json
import zipfile

import numpy as np
import pandas as pd
import pytest

from src.research import build, sources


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


# --- End to end -----------------------------------------------------------------------

def factors(columns, row):
    return f",{columns}\n202401,{row}\n\n Annual\n,{columns}\n  2024,{row}\n"


def portfolios(columns, value_row, equal_row):
    return (
        f"  Average Value Weighted Returns -- Monthly\n,{columns}\n202401,{value_row}\n\n"
        f"  Average Equal Weighted Returns -- Monthly\n,{columns}\n202401,{equal_row}\n"
    )


PRIOR = "Lo PRIOR,PRIOR 2,Hi PRIOR"
QUINTILES = "Lo 20,Qnt 2,Hi 20"
FRENCH = {
    "F-F_Research_Data_Factors": factors("Mkt-RF,SMB,HML,RF", "1,2,3,4"),
    # its Mkt-RF, SMB, HML and RF must not be used
    "F-F_Research_Data_5_Factors_2x3": factors("Mkt-RF,SMB,HML,RMW,CMA,RF", "91,92,93,5,6,94"),
    "F-F_Momentum_Factor": factors("Mom", "7"),
    "Portfolios_Formed_on_RESVAR": portfolios(QUINTILES, "11,12,13", "81,82,83"),
    "10_Portfolios_Prior_12_2": portfolios(PRIOR, "14,95,15", "16,95,17"),
    "10_Portfolios_Prior_1_0": portfolios(PRIOR, "18,95,19", "20,95,21"),
    "10_Portfolios_Prior_60_13": portfolios(PRIOR, "22,95,23", "24,95,25"),
    "Portfolios_Formed_on_E-P": portfolios(QUINTILES, "26,95,27", "28,95,29"),
    "17_Industry_Portfolios": portfolios("Food,Mines", "31,32", "33,34"),
    "F-F_Research_Data_Factors_daily": ",Mkt-RF,SMB,HML,RF\n20240104,0.5,9,9,0.01\n20240105,-0.25,9,9,0.02\n",
}
# output column of monthly.csv -> percent in the file it must come from
MONTHLY_PERCENT = {
    "mkt_rf": 1, "smb": 2, "hml": 3, "rf": 4, "rmw": 5, "cma": 6, "mom": 7,
    "low_idio_vol_vw": 11, "high_idio_vol_vw": 13,
    "losers_vw": 14, "winners_vw": 15, "losers_ew": 16, "winners_ew": 17,
    "last_month_losers_vw": 18, "last_month_winners_vw": 19,
    "last_month_losers_ew": 20, "last_month_winners_ew": 21,
    "long_term_losers_vw": 22, "long_term_winners_vw": 23,
    "long_term_losers_ew": 24, "long_term_winners_ew": 25,
    "low_ep_vw": 26, "high_ep_vw": 27, "low_ep_ew": 28, "high_ep_ew": 29,
}

TICKERS = (
    "SPY IWM EFA EEM VNQ IEF TLT LQD TIP HYG GLD SLV USO DBC DBA DBB UNG FXE FXB FXY FXA FXC FXF "
    "XLB XLE XLF XLI XLK XLP XLU XLV XLY EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ "
    "EWS EWU EWW IWD IWF IWB PRF"
).split()
# Wed 3 to Wed 10 January 2024; the last row lies after the end used below.
WEEK = ["2024-01-03", "2024-01-04", "2024-01-05", "2024-01-08", "2024-01-09", "2024-01-10"]
END = pd.Timestamp("2024-01-09")
SESSIONS = WEEK[1:5]
FLAT = [(d, 10, 10, 10, 10, 10, 100) for d in WEEK]
SPY = [
    ("2024-01-03", 100, 101, 99, 100, 50, 1000),
    ("2024-01-04", 101, 103, 100, 102, 51, 1100),           # total +2%, open +1%
    ("2024-01-05", 103.02, 105, 102, 104.04, 52.02, 1200),  # total +2%, open +1%
    ("2024-01-08", 104.04, 105, 103, 104.04, 52.02, 1300),
    ("2024-01-09", 104.04, 105, 103, 104.04, 52.02, 1400),
    ("2024-01-10", 110, 111, 109, 110, 55, 1500),
]
DTB3 = """observation_date,DTB3
2024-01-03,3.60
2024-01-04,7.20
2024-01-05,.
2024-01-08,10.80
2024-01-09,1.80
2024-01-10,9.00
"""


def write_raw(raw):
    raw.mkdir(parents=True)
    for name, text in FRENCH.items():
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr(f"{name}.CSV", text)
        (raw / f"{name}.zip").write_bytes(buffer.getvalue())
    special = {
        "SPY": SPY,
        "TLT": FLAT[2:],                  # listed on the 5th, first return on the 8th
        "GLD": FLAT[:3] + FLAT[4:],       # no row on the 8th
    }
    for ticker in TICKERS:
        (raw / f"{ticker}.json").write_text(json.dumps(chart(special.get(ticker, FLAT))))
    (raw / "DTB3.csv").write_text(DTB3)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    data = tmp_path_factory.mktemp("data")
    write_raw(data / "raw")
    return data, build.build(data, END)


def panel(built, name):
    return pd.read_csv(built[0] / "panels" / f"{name}.csv", index_col="date", parse_dates=True)


def test_raw_urls_list_exactly_these_files():
    urls = build.raw_urls(END)
    expected = [f"{n}.zip" for n in FRENCH] + [f"{t}.json" for t in TICKERS] + ["DTB3.csv"]
    assert sorted(urls) == sorted(expected)
    for name in FRENCH:
        assert urls[f"{name}.zip"].endswith(f"/{name}_CSV.zip")
    for ticker in TICKERS:
        assert f"/chart/{ticker}?" in urls[f"{ticker}.json"]
    assert "period2=1704844800&" in urls["SPY.json"]  # 2024-01-10 00:00 UTC, the day after END
    assert urls["DTB3.csv"].endswith("id=DTB3")


def test_monthly_columns_come_from_the_right_file_weighting_and_column(built):
    monthly = panel(built, "monthly")
    assert sorted(monthly.columns) == sorted(MONTHLY_PERCENT)
    assert list(monthly.index) == list(days("2024-01-31"))
    got = monthly.iloc[0].to_dict()
    assert got == pytest.approx({name: value / 100 for name, value in MONTHLY_PERCENT.items()})


def test_industries_are_value_weighted_and_daily_market_is_renamed(built):
    industries = panel(built, "industries_monthly")
    assert industries.iloc[0].to_dict() == pytest.approx({"Food": 0.31, "Mines": 0.32})
    market = panel(built, "market_daily")
    assert list(market.columns) == ["mkt_rf", "rf"]
    assert list(market.index) == list(days("2024-01-04", "2024-01-05"))
    np.testing.assert_allclose(market.to_numpy(), [[0.005, 0.0001], [-0.0025, 0.0002]], rtol=1e-12)


def test_etf_panels_have_the_spy_sessions_up_to_end(built):
    for name in ("etf_overnight", "etf_intraday", "etf_volume", "bills_daily"):
        assert list(panel(built, name).index) == list(days(*SESSIONS)), name
    for name in ("etf_overnight", "etf_intraday", "etf_volume"):
        assert sorted(panel(built, name).columns) == sorted(TICKERS)


def test_etf_panel_values(built):
    overnight, intraday, volume = (panel(built, f"etf_{k}") for k in ("overnight", "intraday", "volume"))
    assert overnight["SPY"].tolist() == pytest.approx([0.01, 0.01, 0.0, 0.0], abs=1e-12)
    assert intraday["SPY"].tolist() == pytest.approx([102 / 101 - 1, 104.04 / 103.02 - 1, 0.0, 0.0], abs=1e-12)
    assert volume["SPY"].tolist() == [1100, 1200, 1300, 1400]
    for frame in (overnight, intraday, volume):
        assert frame["TLT"].isna().tolist() == [True, True, False, False]
    assert volume["GLD"].tolist() == [100, 100, 0, 100]
    assert overnight.loc["2024-01-08", "GLD"] == 0.0
    assert intraday.loc["2024-01-08", "GLD"] == 0.0


def test_bills_panel_values(built):
    rf = panel(built, "bills_daily")["rf"]
    # The builder leaves the first session blank; the simulators set it to zero.
    assert np.isnan(rf.iloc[0])
    # Friday: Thursday's 7.2% for 1 day; Monday: the same rate for 3 days (no quote on Friday);
    # Tuesday: Monday's 10.8% for 1 day.
    assert rf.iloc[1:].tolist() == pytest.approx([0.072 / 360, 0.072 * 3 / 360, 0.108 / 360])


def test_quality_report(built):
    quality = built[1]["etf_quality"]
    assert sorted(quality) == sorted(TICKERS)
    gld = {key: value for key, value in quality["GLD"].items() if key != "last"}
    assert gld == {
        "first": "2024-01-04", "sessions": 4, "missing_sessions": 1,
        "bad_opens": 0, "zero_volume": 1, "moves_over_20pct": 0,
    }
    assert quality["TLT"]["first"] == "2024-01-08"
    assert quality["TLT"]["sessions"] == 2


def test_manifest_matches_the_files(built):
    data, manifest = built
    assert json.loads((data / "manifest.json").read_text()) == manifest
    assert manifest["etf_end"] == "2024-01-09"
    assert sorted(manifest["raw"]) == sorted(build.raw_urls(END))
    for name, info in manifest["raw"].items():
        body = (data / "raw" / name).read_bytes()
        assert info["sha256"] == hashlib.sha256(body).hexdigest(), name
        assert info["bytes"] == len(body)
        assert info["url"].startswith("https://")
    assert "?" not in manifest["raw"]["SPY.json"]["url"]
    assert sorted(manifest["panels"]) == sorted(p.stem for p in (data / "panels").glob("*.csv"))
    for name, info in manifest["panels"].items():
        assert info["sha256"] == hashlib.sha256((data / "panels" / f"{name}.csv").read_bytes()).hexdigest(), name
    spy = manifest["panels"]["etf_overnight"]
    assert (spy["rows"], spy["columns"], spy["first"], spy["last"]) == (4, len(TICKERS), "2024-01-04", "2024-01-09")


def test_a_second_build_gives_identical_panels(built):
    data, first = built
    before = {p.name: p.read_bytes() for p in (data / "panels").iterdir()}
    second = build.build(data, END)
    assert {p.name: p.read_bytes() for p in (data / "panels").iterdir()} == before
    assert second["panels"] == first["panels"]
    assert second["raw"] == first["raw"]


def test_a_missing_raw_file_is_an_error(tmp_path):
    write_raw(tmp_path / "raw")
    (tmp_path / "raw" / "EWW.json").unlink()
    with pytest.raises(FileNotFoundError, match="Missing raw files.*EWW.json.*--download"):
        build.build(tmp_path, END)
    assert not (tmp_path / "manifest.json").exists()


def test_download_fetches_only_missing_files_unless_refreshing(tmp_path, monkeypatch):
    fetched = []
    monkeypatch.setattr(build, "_fetch", lambda name, url, folder: fetched.append(name))
    (tmp_path / "have").write_text("x")
    urls = {"have": "u1", "need": "u2"}
    build.download(urls, tmp_path)
    assert fetched == ["need"]
    fetched.clear()
    build.download(urls, tmp_path, refresh=True)
    assert sorted(fetched) == ["have", "need"]
