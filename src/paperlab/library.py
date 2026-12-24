"""
Readers of the data sources that several studies share.

Returns are decimals, one row per period, indexed by the last day of the period.
A study must pass what it reads through ``study.visible``.
"""

import io
import json
import re
import zipfile
from typing import Dict, List, Tuple

import pandas as pd

from paperlab.sources import fetch

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip"
OPENAP = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/{path}"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
YAHOO = ("https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
         "?period1=-2208988800&period2={end}&interval=1d&events=div%2Csplits")
BINANCE = "https://data.binance.vision/data/{market}/monthly/klines/{symbol}/{interval}/{symbol}-{interval}-{month}.zip"

_FRENCH_MISSING = (-99.99, -999.0)
_FRENCH_ROW = re.compile(r"^\s*(\d{8}|\d{6}|\d{4})\s*,")


# ------------------------------------------------------ Kenneth French's library


def french_tables(name: str) -> List[Tuple[str, pd.DataFrame]]:
    """Every table of a file, as (title, frame) in file order; annual tables have year-end dates."""
    with zipfile.ZipFile(fetch(FRENCH.format(name=name))) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin-1")
    return parse_french(text)


def parse_french(text: str) -> List[Tuple[str, pd.DataFrame]]:
    tables, lines, title, i = [], text.splitlines(), "", 0
    while i < len(lines):
        if not lines[i].lstrip().startswith(","):
            title = lines[i].strip() or title
            i += 1
            continue
        columns = [c.strip() for c in lines[i].split(",")[1:]]
        dates, rows = [], []
        i += 1
        while i < len(lines) and _FRENCH_ROW.match(lines[i]):
            date, *values = lines[i].split(",")
            dates.append(date.strip())
            rows.append([float(v) for v in values[: len(columns)]])
            i += 1
        if rows:
            style, offset = {8: ("%Y%m%d", None), 6: ("%Y%m", pd.offsets.MonthEnd(0)),
                             4: ("%Y", pd.offsets.YearEnd(0))}[len(dates[0])]
            stamps = pd.to_datetime(dates, format=style)
            frame = pd.DataFrame(rows, index=stamps if offset is None else stamps + offset, columns=columns)
            tables.append((title, frame.mask(frame.isin(_FRENCH_MISSING))))
    return tables


def french(name: str, weighting: str = "value") -> pd.DataFrame:
    """
    The main table in decimals.

    Factor files hold one untitled table. Portfolio files hold a monthly table of value
    weighted and one of equal weighted returns.
    """
    tables = french_tables(name)
    wanted = re.compile(rf"{weighting}.*(monthly|daily)", re.IGNORECASE)
    titled = [frame for title, frame in tables if wanted.search(title)]
    if titled:
        return titled[0] / 100.0
    if weighting != "value" or any("weighted returns" in title.lower() for title, _ in tables):
        raise ValueError(f"{name} has no {weighting} weighted table")
    return tables[0][1] / 100.0


# ---------------------------------- Open Source Asset Pricing (Chen and Zimmermann)


def openap_signals() -> pd.DataFrame:
    """What each of their predictors is, from which paper, with the published numbers."""
    return pd.read_csv(fetch(OPENAP.format(path="SignalDoc.csv"))).set_index("Acronym")


def openap(path: str = "Portfolios/Full Sets OP/PredictorLSretWide.parquet") -> pd.DataFrame:
    """One of their parquet files as stored: returns in percent, dates in a column."""
    return pd.read_parquet(fetch(OPENAP.format(path=path.replace(" ", "%20"))))


def openap_long_short() -> pd.DataFrame:
    """Monthly long-short returns of every predictor, in decimals."""
    frame = openap()
    frame.index = pd.to_datetime(frame.pop("date")) + pd.offsets.MonthEnd(0)
    return frame.sort_index() / 100.0


# -------------------------------------------------------------- single series


def fred(series: str) -> pd.Series:
    """A FRED series as published; missing values dropped."""
    frame = pd.read_csv(fetch(FRED.format(series=series)), index_col=0, parse_dates=True, na_values=".")
    return frame.iloc[:, 0].dropna().rename(series)


def yahoo(symbol: str, end: str) -> pd.DataFrame:
    """
    Daily open, high, low, close, volume and ``adjusted`` close up to ``end``.

    Use ``adjusted`` only for returns: its level contains later dividends.
    """
    stamp = int((pd.Timestamp(end) + pd.Timedelta(days=1)).timestamp())
    payload = json.loads(fetch(YAHOO.format(symbol=symbol, end=stamp)).read_text())
    return parse_yahoo(payload)


def parse_yahoo(payload: Dict) -> pd.DataFrame:
    result = payload["chart"]["result"][0]
    frame = pd.DataFrame(result["indicators"]["quote"][0], dtype=float)
    frame["adjusted"] = result["indicators"].get("adjclose", [{}])[0].get("adjclose", frame["close"])
    zone = result["meta"]["exchangeTimezoneName"]
    frame.index = pd.to_datetime(result["timestamp"], unit="s", utc=True).tz_convert(zone).tz_localize(None).normalize()
    frame = frame[["open", "high", "low", "close", "volume", "adjusted"]].astype(float).dropna(subset=["close"])
    return frame[~frame.index.duplicated(keep="last")].sort_index()


def binance_klines(symbol: str, interval: str, first: str, last: str, market: str = "spot") -> pd.DataFrame:
    """
    Candles from Binance's public files, indexed by the time each candle closed.

    ``market`` is 'spot' or 'futures/um'. Times are UTC. Months are 'YYYY-MM'.
    """
    parts = []
    for month in pd.period_range(first, last, freq="M"):
        file = fetch(BINANCE.format(market=market, symbol=symbol, interval=interval, month=month))
        with zipfile.ZipFile(file) as archive:
            parts.append(parse_klines(archive.read(archive.namelist()[0]).decode()))
    return pd.concat(parts).sort_index()


def parse_klines(text: str) -> pd.DataFrame:
    names = ["opened", "open", "high", "low", "close", "volume", "closed", "quote_volume", "trades", "taker_buy_volume",
             "taker_buy_quote", "ignore"]
    first = text.split(",", 1)[0]
    frame = pd.read_csv(io.StringIO(text), names=names, skiprows=0 if first.isdigit() else 1).drop(columns="ignore")
    unit = "us" if frame["closed"].iloc[0] > 10**14 else "ms"  # spot files switched to microseconds in 2025
    frame.index = pd.to_datetime(frame.pop("closed"), unit=unit).dt.ceil("s")
    frame["opened"] = pd.to_datetime(frame["opened"], unit=unit)
    return frame
