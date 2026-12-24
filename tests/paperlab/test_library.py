"""The readers on small copies of each format; nothing here needs a network."""

import json
from datetime import date, datetime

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


def test_a_blank_line_after_a_header_does_not_lose_the_table():
    text = FRENCH.replace("Annual Factors: January-December\n,Mkt-RF,SMB\n", "Annual Factors: January-December\n,Mkt-RF,SMB\n\n")
    assert text != FRENCH and [len(frame) for _, frame in library.parse_french(text)] == [2, 1]


def test_aqr_dates_before_1900_and_blocks_side_by_side():
    raw = pd.DataFrame([["DATE", "Spot"], ["1877-02-28", 0.01], ["1877-03-31", 0.02], [datetime(1900, 1, 31), 0.03]])
    assert list(library.parse_aqr(raw).index.year) == [1877, 1877, 1900]
    raw.iloc[1:3, 0] = ["28 Feb 1877", "31 Mar 1877"]
    with pytest.raises(ValueError, match="writes its dates in another way"):
        library.parse_aqr(raw)
    raw = pd.DataFrame([[None, "US", None, "Global", None], [None, "P1", "P2", "P1", "P2"], [datetime(1985, 1, 31), 1.0, 2.0, 3.0, 4.0]])
    frame = library.parse_aqr(raw)
    assert list(frame.columns) == ["US: P1", "US: P2", "Global: P1", "Global: P2"] and frame["Global: P1"].iloc[0] == 3.0


def test_aqr_names_are_found_without_a_date_heading():
    raw = pd.DataFrame([[None, None], [None, "TSMOM"], [datetime(1985, 1, 31), 0.04]])
    assert library.parse_aqr(raw)["TSMOM"].iloc[0] == 0.04


def test_aqr_monthly_sheets_end_on_the_last_day_of_the_month():
    raw = pd.DataFrame([[None, "TSMOM"], [datetime(1985, 1, 31), 0.04], [datetime(1985, 3, 29), 0.01], [datetime(1985, 4, 30), 0.0]])
    assert list(library.parse_aqr(raw).index.day) == [31, 31, 30]
    daily = pd.DataFrame([[None, "TSMOM"], [datetime(1985, 1, 30), 0.04], [datetime(1985, 1, 31), 0.01], [datetime(1985, 2, 1), 0.0]])
    assert list(library.parse_aqr(daily).index.day) == [30, 31, 1]
    with pytest.raises(ValueError, match="no dates"):
        library.parse_aqr(pd.DataFrame([["Disclosures", None], ["text", None]]))


def test_a_web_page_instead_of_data_is_not_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    pages = [b"<html>robot check</html>", b"year,month,R_F\n1967,1,0.39\n"]
    monkeypatch.setattr(sources, "_download", lambda url, file, headers, timeout: (file.write_bytes(pages.pop(0)), ("abc", 3))[1])
    with pytest.raises(ValueError, match="web page"):
        library.global_q("made_up")
    assert library.global_q("made_up").loc["1967-01-31", "R_F"] == pytest.approx(0.0039)


def test_bybit_files_that_run_backwards_are_turned_around(monkeypatch):
    rows = pd.DataFrame({"timestamp": [3.0, 2.0, 2.0, 1.0], "side": ["Buy", "Sell", "Buy", "Buy"], "size": 1, "price": [13, 12, 11, 10]})
    for frame in (rows, rows[::-1]):
        monkeypatch.setattr(crypto.pd, "read_csv", lambda path, compression, frame=frame: frame.copy())
        monkeypatch.setattr(crypto, "fetch", lambda url: url)
        assert list(crypto.bybit_trades("X", "2021-02-01")["price"]) == [10, 11, 12, 13]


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
    last = pd.Timestamp("2025-01-01 00:00:59.999999" if scale > 1 else "2025-01-01 00:00:59.999")
    assert frame.index[0] == last and frame["close"].iloc[0] == 1.5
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


@pytest.fixture
def offline(tmp_path, monkeypatch):
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(sources, "_download", lambda url, file, headers, timeout: (file.write_bytes(b"raw"), ("abc", 3))[1])
    sources.forget_used()
    yield tmp_path
    sources.forget_used()


def test_reduced_tables_are_made_once_and_remember_their_sources(offline):
    global FILES
    FILES = []

    def make():
        FILES.append(sources.fetch("https://example.invalid/big.zip"))
        return pd.DataFrame({"x": [1.0]})

    for _ in range(2):
        sources.forget_used()
        sources.fetch("https://example.invalid/other.csv")
        assert sources.cached("a", make, keep_raw=False)["x"].iloc[0] == 1.0
        assert [r["url"][-9:] for r in sources.used()] == ["d/big.zip", "other.csv"]
    assert len(FILES) == 1 and not FILES[0].exists()


def test_reducing_a_table_ignores_the_limits_but_reading_it_does_not(offline):
    days = pd.date_range("2020-01-01", "2020-01-10")
    limited = sources.limited(lambda: pd.DataFrame({"x": 1.0}, index=days))
    with sources.only(None, pd.Timestamp("2020-01-04")):
        assert len(limited()) == 4 and len(sources.cached("days", lambda: limited())) == 4
        with pytest.raises(RuntimeError, match="sealed"):
            sources.check_day("2020-01-05")
    assert len(limited()) == 10 and len(sources.cached("days", lambda: limited())) == 10
    long = pd.DataFrame({"date": days, "x": 1.0})
    with sources.only(pd.Timestamp("2020-01-02"), pd.Timestamp("2020-01-04")):
        assert len(sources.cut(long)) == 3 and len(sources.cut(long[["x"]])) == 10 and len(sources.cut([("a", long)])[0][1]) == 3


def test_a_failure_while_reducing_keeps_the_sources_on_record(offline):
    sources.fetch("https://example.invalid/other.csv")

    def make():
        sources.fetch("https://example.invalid/big.zip")
        raise OSError("disk full")

    with pytest.raises(OSError):
        sources.cached("a", make)
    assert [r["url"][-9:] for r in sources.used()] == ["other.csv"]


@pytest.mark.parametrize("values", [
    list(np.unique([2000, 2001])), [date(2008, 1, 1), date(2009, 1, 1)], [np.datetime64("2008-01-01"), np.datetime64("2009-01-01")],
    [pd.Timedelta("1D"), pd.Timedelta("2D")], [np.array([1.0]), np.array([2.0])], [{"a": pd.Series(range(500))}, {"a": pd.Series(range(500)) + (pd.Series(range(500)) == 250)}],
])
def test_every_value_that_a_reduction_holds_makes_another_table(offline, values):
    made = [sources._fingerprint(lambda value=value: value) for value in values]
    assert made[0] != made[1] and made[0] == sources._fingerprint(lambda value=values[0]: value)
    with pytest.raises(TypeError, match="Generator"):
        sources._fingerprint(lambda value=np.random.default_rng(1): value)


def test_reduced_tables_are_not_shared_by_accident(offline):
    """The same name with another value, or in another study, is another table."""
    tables = [sources.cached("same", lambda value=value: pd.DataFrame({"x": [value]}))["x"].iloc[0] for value in (1.0, 2.0)]
    assert tables == [1.0, 2.0]
    made = []
    for study in ("one", "two"):
        file = offline / study / "replicate.py"
        file.parent.mkdir()
        file.write_text("import pandas as pd\ndef make():\n    return pd.DataFrame({'x': ['%s']})\n" % study)
        scope = {}
        exec(compile(file.read_text(), str(file), "exec"), scope)
        made.append(sources.cached("same", scope["make"])["x"].iloc[0])
    assert made == ["one", "two"]


def test_a_source_file_is_read_again_only_after_it_changed(tmp_path, monkeypatch):
    file, parsed = tmp_path / "study.py", []
    parse = sources.ast.parse
    monkeypatch.setattr(sources.ast, "parse", lambda text: parsed.append(text) or parse(text))
    file.write_text('"""Words."""\nfrom paperlab import stats\nx = 1\n')
    first = [(sources.meaning(file), tuple(sources._imported(file))) for _ in range(5)]
    assert len(set(first)) == 1 and len(parsed) == 2 and first[0][1] == ("stats",)
    file.write_text('"""Words."""\nfrom paperlab import fees, stats\nx = 22\n')
    assert sources.meaning(file) != first[0][0] and tuple(sources._imported(file)) == ("fees", "stats")
