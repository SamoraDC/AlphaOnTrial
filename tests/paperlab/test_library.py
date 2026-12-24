"""The readers on small copies of each format; nothing here needs a network."""

import json
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from paperlab import crypto, library, sources

FRENCH = """This file was made up.

,Mkt-RF,SMB
192607,    2.89,  -2.55
192608,    2.64, -99.99

 Annual Factors: January-December
,Mkt-RF,SMB
  1927,   29.47,  -2.04

Copyright
"""


def test_french_tables_are_split_and_missing_codes_removed():
    (_, monthly), (title, annual) = library.parse_french(FRENCH)
    assert list(monthly.index) == [pd.Timestamp("1926-07-31"), pd.Timestamp("1926-08-31")]
    assert monthly.loc["1926-07-31", "Mkt-RF"] == 2.89 and np.isnan(monthly.loc["1926-08-31", "SMB"])
    assert "Annual" in title and annual.index[0] == pd.Timestamp("1927-12-31")


@pytest.mark.parametrize("first", [datetime(1985, 1, 31), "01/31/1985", 198501])
def test_aqr_workbooks_in_their_three_date_formats(first):
    raw = pd.DataFrame([["Some notes", None, None], [None, "GROUP", None], ["DATE", "BAB", "Empty"], [first, 0.02, None],
                        ["Source: AQR", None, None]])
    frame = library.parse_aqr(raw)
    assert list(frame.columns) == ["BAB"] and frame.loc["1985-01-31", "BAB"] == 0.02 and len(frame) == 1


def test_aqr_names_are_found_without_a_date_heading():
    raw = pd.DataFrame([[None, None], [None, "TSMOM"], [datetime(1985, 1, 31), 0.04]])
    assert library.parse_aqr(raw)["TSMOM"].iloc[0] == 0.04


def test_yahoo_days_use_the_time_of_the_exchange():
    quote = {"open": [1, 2, None], "high": [1, 2, None], "low": [1, 2, None], "close": [1, 2, None], "volume": [5, 6, None]}
    stamps = [int(pd.Timestamp(d, tz="America/New_York").timestamp()) for d in ("2024-01-02 09:30", "2024-01-03 09:30", "2024-01-04")]
    frame = library.parse_yahoo({"chart": {"result": [{"timestamp": stamps, "meta": {"exchangeTimezoneName": "America/New_York"},
                                                       "indicators": {"quote": [quote], "adjclose": [{"adjclose": [1, 2, None]}]}}]}})
    assert list(frame.index) == [pd.Timestamp("2024-01-02"), pd.Timestamp("2024-01-03")] and frame["volume"].iloc[1] == 6


@pytest.mark.parametrize("scale,header", [(1, ""), (1000, "open_time,open,high,low,close,volume,close_time,q,n,a,b,ignore\n")])
def test_binance_candles_in_milliseconds_and_microseconds(scale, header):
    opened = 1735689600000 * scale
    closed = opened + 60_000 * scale - 1
    frame = library.parse_klines(f"{header}{opened},1,2,0.5,1.5,10,{closed},15,3,4,6,0\n")
    assert frame.index[0] == pd.Timestamp("2025-01-01 00:01:00") and frame["close"].iloc[0] == 1.5
    assert frame["opened"].iloc[0] == pd.Timestamp("2025-01-01") and "ignore" not in frame


def message(kind, bids, asks, at):
    data = {"b": bids, "a": asks}
    return json.dumps({"type": kind, "ts": at + 5, "cts": at, "data": data}).encode()


def test_the_book_follows_snapshots_and_changes():
    lines = [
        message("snapshot", [["10", "1"], ["9", "2"]], [["11", "3"], ["12", "4"]], 0),
        message("delta", [["10", "0"], ["9.5", "7"]], [["11", "5"]], 100),
        message("snapshot", [["8", "1"]], [["13", "1"]], 200),
    ]
    first, second, third = crypto.rebuild(iter(lines), levels=2)
    assert first.bids == [(10.0, 1.0), (9.0, 2.0)] and first.asks == [(11.0, 3.0), (12.0, 4.0)]
    assert second.bids == [(9.5, 7.0), (9.0, 2.0)] and second.asks[0] == (11.0, 5.0)
    assert third.bids == [(8.0, 1.0)] and third.asks == [(13.0, 1.0)] and third.time == pd.Timestamp("1970-01-01 00:00:00.200")


def test_binance_files_with_and_without_a_header():
    body = "1,100.5,2,10,11,1700000000000,true\n"
    for text in (body, "agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker\n" + body):
        frame = crypto._csv(text, crypto.TRADES)
        assert frame["price"].iloc[0] == 100.5 and crypto._times(frame["time"])[0] == pd.Timestamp("2023-11-14 22:13:20")


def test_reduced_tables_are_made_once_and_remember_their_sources(tmp_path, monkeypatch):
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(sources, "_download", lambda url, file, headers, timeout: (file.write_bytes(b"raw"), ("abc", 3))[1])
    calls = []

    def make():
        calls.append(sources.fetch("https://example.invalid/big.zip"))
        return pd.DataFrame({"x": [1.0]})

    sources.forget_used()
    sources.fetch("https://example.invalid/other.csv")
    for _ in range(2):
        assert sources.cached("a", make, keep_raw=False)["x"].iloc[0] == 1.0
        assert [r["url"][-9:] for r in sources.used()] == ["d/big.zip", "other.csv"]
        sources.forget_used()
        sources.fetch("https://example.invalid/other.csv")
    assert len(calls) == 1 and not calls[0].exists()
    sources.forget_used()
