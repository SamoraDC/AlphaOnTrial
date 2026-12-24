"""
Readers of the data sources that several studies share.

Returns are decimals, one row per period, indexed by the last day of the period. That is the day a
return is earned, not always the day a number is known: read the warnings of each reader. A study
passes what it reads through ``study.visible`` at once; while it is sealed, the readers marked
``limited`` stop at the end of the sample by themselves.
"""

import io
import json
import re
import zipfile
from datetime import datetime
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from paperlab.sources import fetch, forget_file, limited

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip"
OPENAP = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/{path}"
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
YAHOO = ("https://query2.finance.yahoo.com/v8/finance/chart/{symbol}"
         "?period1=-2208988800&period2={end}&interval=1d&events=div%2Csplits")
BINANCE = "https://data.binance.vision/data/{market}/monthly/klines/{symbol}/{interval}/{symbol}-{interval}-{month}.zip"

_FRENCH_MISSING = (-99.99, -999.0)
_FRENCH_ROW = re.compile(r"^\s*(\d{8}|\d{6}|\d{4})\s*,")


# ------------------------------------------------------ Kenneth French's library


@limited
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
        while i < len(lines) and not lines[i].strip():  # some headers are followed by a blank line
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


@limited
def openap(path: str = "Portfolios/Full Sets OP/PredictorLSretWide.parquet") -> pd.DataFrame:
    """One of their parquet files as stored: returns in percent, dates in a column."""
    return pd.read_parquet(fetch(OPENAP.format(path=path.replace(" ", "%20"))))


def openap_long_short() -> pd.DataFrame:
    """Monthly long-short returns of every predictor, in decimals."""
    frame = openap()
    frame.index = pd.to_datetime(frame.pop("date")) + pd.offsets.MonthEnd(0)
    return frame.sort_index() / 100.0


# -------------------------------------------------------------- single series


@limited
def fred(series: str) -> pd.Series:
    """
    A FRED series as published; missing values dropped.

    Monthly and quarterly series carry the first day of their period and become known only after
    it ends; many are averages of the period and many are revised later.
    """
    frame = pd.read_csv(fetch(FRED.format(series=series)), index_col=0, parse_dates=True, na_values=".")
    return frame.iloc[:, 0].dropna().rename(series)


@limited
def yahoo(symbol: str, end: str) -> pd.DataFrame:
    """
    Daily open, high, low, close, volume and ``adjusted`` close up to ``end``.

    No level is the price of that day: all are divided by later splits, and ``adjusted`` also
    contains later dividends. Use them for returns only. The terms of Yahoo forbid automated
    collection without permission; prefer another source.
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


@limited
def binance_klines(symbol: str, interval: str, first: str, last: str, market: str = "spot") -> pd.DataFrame:
    """
    Candles from Binance's public files, indexed by the last instant of each candle.

    ``market`` is 'spot' or 'futures/um'. Times are UTC. Months are 'YYYY-MM'. Hours without
    trading, for example in February 2018, are absent and not marked, and the candles after an
    outage may start at an odd minute: look at the time between rows before taking returns.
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
    frame.index = pd.DatetimeIndex(pd.to_datetime(frame.pop("closed").to_numpy(), unit=unit))
    frame["opened"] = pd.to_datetime(frame["opened"], unit=unit)
    return frame


# ----------------------------------------------------- factors and predictors

AQR = "https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/{file}.xlsx"
GOOGLE_SHEET = "https://docs.google.com/spreadsheets/d/{id}/export?format=xlsx"
GOYAL_WELCH = "1qwpl2R_DNujpU5YUkk8lacP1tTeMb9iJ"
LIU_WU = "1-wmStGZHLx55dSYi3gQK2vb3F8dMw_Nb"
GLOBAL_Q = "https://global-q.org/uploads/1/2/2/6/122679606/{file}.csv"
SHILLER = ("https://img1.wsimg.com/blobby/go/e5e77e0b-59d1-44d9-ab25-4763ac982e53/downloads/"
           "0d0587e6-7cac-4f90-aca1-314aab25f4ae/ie_data.xls")
FED_CURVE = "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv"


@limited
def aqr(file: str, sheet: str) -> pd.DataFrame:
    """One sheet of an AQR workbook, for example ``Betting-Against-Beta-Equity-Factors-Monthly``, in decimals."""
    return parse_aqr(pd.read_excel(fetch(AQR.format(file=file)), sheet_name=sheet, header=None))


def parse_aqr(raw: pd.DataFrame) -> pd.DataFrame:
    """The table begins at the first row that starts with a date; the row above it holds the names."""
    dates = pd.DatetimeIndex([_aqr_date(v) for v in raw.iloc[:, 0]])
    if not dates.notna().any():
        raise ValueError("this sheet has no dates in its first column")
    first = int(np.argmax(dates.notna()))
    names = [str(c).strip() for c in raw.iloc[first - 1, 1:]]
    if sum(re.fullmatch(r"-?\d*\.\d+(e-?\d+)?", n) is not None for n in names) > len(names) / 2:
        raise ValueError("the row above the first known date holds numbers: this sheet writes its dates in another way")
    known = [n for n in names if n != "nan"]
    if len(set(known)) < len(known):  # several blocks side by side, named in the row above
        blocks = raw.iloc[first - 2, 1:].ffill()
        names = [n if n == "nan" else f"{str(b).strip()}: {n}" for b, n in zip(blocks, names)]
    frame = raw.iloc[:, 1:][dates.notna()].apply(pd.to_numeric, errors="coerce")
    frame.columns, frame.index = names, dates[dates.notna()]
    if len(frame) > 1 and np.median(np.diff(frame.index.to_numpy()).astype("timedelta64[D]").astype(int)) > 25:
        frame.index = frame.index + pd.offsets.MonthEnd(0)  # some monthly sheets use the last trading day
    return frame.dropna(axis=1, how="all")


def _aqr_date(value: object) -> pd.Timestamp:
    """The workbooks use real dates, month/day/year, yearmonth and, before 1900, year-month-day as text."""
    if isinstance(value, datetime):
        return pd.Timestamp(value)
    text = str(value).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return pd.Timestamp(text)
    if re.fullmatch(r"(19|20)\d{4}", text):
        return pd.Timestamp(f"{text[:4]}-{text[4:]}-01") + pd.offsets.MonthEnd(0)
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", text):
        return pd.to_datetime(text, format="%m/%d/%Y")
    return pd.NaT


@limited
def global_q(file: str = "q5_factors_monthly_2025") -> pd.DataFrame:
    """The q factors of Hou, Xue and Zhang in decimals; the site may answer with a web page instead."""
    url = GLOBAL_Q.format(file=file)
    text = fetch(url).read_text()
    if text.lstrip().startswith("<"):
        forget_file(url)
        raise ValueError("global-q.org sent a web page instead of data; try again later")
    frame = pd.read_csv(io.StringIO(text))
    if "year" in frame:
        frame.index = pd.to_datetime(dict(year=frame.pop("year"), month=frame.pop("month"), day=1)) + pd.offsets.MonthEnd(0)
    else:
        frame.index = pd.to_datetime(frame.pop(frame.columns[0]).astype(str))
    return frame / 100.0


@limited
def goyal_welch(sheet: str = "Monthly") -> pd.DataFrame:
    """
    Predictors of the equity premium, updated yearly; 'Monthly', 'Quarterly' or 'Annual'.

    Not all of it was known on its date. Monthly dividends and earnings are interpolated between
    quarter ends, so the first two months of a quarter contain a part of its end; earnings are
    published months later; inflation has the label of its own month and is published in the next.
    """
    frame = pd.read_excel(fetch(GOOGLE_SHEET.format(id=GOYAL_WELCH)), sheet_name=sheet)
    key = frame.pop(frame.columns[0]).astype(int).astype(str)
    if sheet == "Monthly":
        frame.index = pd.to_datetime(key, format="%Y%m") + pd.offsets.MonthEnd(0)
    elif sheet == "Quarterly":
        frame.index = pd.PeriodIndex([f"{k[:4]}Q{k[4]}" for k in key], freq="Q").to_timestamp(how="end").normalize()
    else:
        frame.index = pd.to_datetime(key, format="%Y") + pd.offsets.YearEnd(0)
    return frame.apply(pd.to_numeric, errors="coerce")


@limited
def shiller() -> pd.DataFrame:
    """
    Shiller's monthly S&P composite since 1871. Prices are averages of the month, not closing prices.

    Dividends and earnings are interpolated between quarter ends and look ahead by up to two
    months, as in ``goyal_welch``. The last row is the running month: price and rate of one day,
    and the last two values of ``cpi`` are guesses. The ``real_`` columns are in today's dollars.
    """
    raw = pd.read_excel(fetch(SHILLER), sheet_name="Data", header=None)
    head = int((raw.iloc[:, 0].astype(str).str.strip() == "Date").to_numpy().argmax())
    names = ["date", "price", "dividend", "earnings", "cpi", "date_fraction", "rate_10y", "real_price", "real_dividend",
             "real_total_return_price", "real_earnings", "real_total_return_earnings", "cape"]
    frame = raw.iloc[head + 1 :, : len(names)].copy()
    frame.columns = names
    year_month = pd.to_numeric(frame.pop("date"), errors="coerce")
    frame, year_month = frame[year_month.notna()], year_month.dropna()
    year = year_month.astype(int)
    frame.index = pd.to_datetime(dict(year=year, month=((year_month - year) * 100).round().astype(int), day=1)) + pd.offsets.MonthEnd(0)
    return frame.apply(pd.to_numeric, errors="coerce")


@limited
def fed_yields() -> pd.DataFrame:
    """Daily Treasury curve of Gurkaynak, Sack and Wright: SVENY01 is the one-year zero yield, in percent."""
    text = fetch(FED_CURVE).read_text()
    start = text.index("Date,")
    return pd.read_csv(io.StringIO(text[start:]), index_col="Date", parse_dates=True, na_values=["NA", -999.99])


@limited
def liu_wu_yields() -> pd.DataFrame:
    """Monthly zero yields of Liu and Wu, one column per maturity in months, continuously compounded, in percent."""
    raw = pd.read_excel(fetch(GOOGLE_SHEET.format(id=LIU_WU)), header=None)
    first = pd.to_numeric(raw.iloc[:, 0], errors="coerce")
    rows = first.between(190000, 210012)
    frame = raw[rows].iloc[:, 1:361].apply(pd.to_numeric, errors="coerce")
    frame.columns = range(1, frame.shape[1] + 1)
    frame.index = pd.to_datetime(first[rows].astype(int).astype(str), format="%Y%m") + pd.offsets.MonthEnd(0)
    return frame
