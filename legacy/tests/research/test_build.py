"""
Tests of the data builder from invented raw files to panels and manifest.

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

from src.research import build
from tests.research.test_sources import chart, days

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
    assert quality["GLD"] == {
        "first": "2024-01-04", "last": "2024-01-09", "sessions": 4, "missing_sessions": 1,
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


def test_the_last_session_must_exist(tmp_path):
    write_raw(tmp_path / "raw")
    for end in ("2024-01-31", "2024-01-06"):
        with pytest.raises(ValueError, match=f"{end} is not a session"):
            build.build(tmp_path, pd.Timestamp(end))


def test_a_file_that_stops_early_is_an_error_not_a_flat_price(tmp_path):
    write_raw(tmp_path / "raw")
    (tmp_path / "raw" / "GLD.json").write_text(json.dumps(chart(FLAT[:3])))
    with pytest.raises(ValueError, match="GLD ends on 2024-01-05.*--refresh"):
        build.build(tmp_path, END)
    assert not (tmp_path / "manifest.json").exists()
