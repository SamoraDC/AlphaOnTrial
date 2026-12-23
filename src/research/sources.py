"""
Parsers for the public data sources used in the research protocol.

Pure functions only: text or parsed JSON in, tidy frames out. Downloading lives in
``src/research/build.py`` so that everything here can be tested without a network.
"""

import re
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

_KF_MISSING = (-99.99, -999.0)
_ROW = re.compile(r"^\s*(\d{8}|\d{6})\s*,")


def parse_french_sections(text: str) -> List[Tuple[str, pd.DataFrame]]:
    """
    Split a Kenneth French data-library CSV into its tables.

    Returns (title, frame) pairs in file order. Values stay in percent, missing
    codes become NaN. Annual tables (four-digit dates) are skipped.
    """
    sections: List[Tuple[str, pd.DataFrame]] = []
    lines = text.splitlines()
    title, index = "", 0
    while index < len(lines):
        line = lines[index]
        if not line.lstrip().startswith(","):
            if line.strip():
                title = line.strip()
            index += 1
            continue
        columns = [c.strip() for c in line.split(",")[1:]]
        dates, rows = [], []
        index += 1
        while index < len(lines) and _ROW.match(lines[index]):
            date, *values = lines[index].split(",")
            dates.append(date.strip())
            rows.append([float(v) for v in values[: len(columns)]])
            index += 1
        if not rows:
            continue
        if len(dates[0]) == 8:
            stamps = pd.to_datetime(dates, format="%Y%m%d")
        else:
            stamps = pd.to_datetime(dates, format="%Y%m") + pd.offsets.MonthEnd(0)
        frame = pd.DataFrame(rows, index=stamps, columns=columns)
        sections.append((title, frame.mask(frame.isin(_KF_MISSING))))
    return sections


def french_table(text: str, weighting: str = "value") -> pd.DataFrame:
    """
    Return the first table, or the monthly table with the given weighting.

    Factor files have one untitled monthly (or daily) table. Portfolio files have
    'Value ... Monthly' and 'Equal ... Monthly' tables.
    """
    if weighting not in ("value", "equal"):
        raise ValueError(f"weighting must be 'value' or 'equal', got {weighting!r}")
    sections = parse_french_sections(text)
    if not sections:
        raise ValueError("No data table found")
    wanted = re.compile(rf"{weighting}.*monthly", re.IGNORECASE)
    for title, frame in sections:
        if wanted.search(title):
            return frame / 100.0
    if weighting == "equal" or any("weighted returns" in title.lower() for title, _ in sections):
        raise ValueError(f"No {weighting}-weighted monthly table found")
    return sections[0][1] / 100.0


def parse_yahoo_chart(payload: Dict) -> pd.DataFrame:
    """
    Daily total-return components of one ETF from a Yahoo chart response.

    Columns: overnight (previous close to open, dividends included), intraday
    (open to close), volume. Prices are never returned: back-adjusted price
    levels embed future dividends, while returns do not.
    """
    result = payload["chart"]["result"][0]
    quote = result["indicators"]["quote"][0]
    frame = pd.DataFrame(
        {
            "open": quote["open"],
            "high": quote["high"],
            "low": quote["low"],
            "close": quote["close"],
            "volume": quote["volume"],
            "adjusted": result["indicators"]["adjclose"][0]["adjclose"],
        },
        dtype=float,
    )
    stamps = pd.to_datetime(result["timestamp"], unit="s", utc=True)
    frame.index = stamps.tz_convert(result["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize()
    frame = frame.dropna(subset=["open", "close", "adjusted"])
    frame = frame[~frame.index.duplicated(keep="last")].sort_index()

    total = frame["adjusted"].pct_change()
    bad_open = ~(frame["open"] > 0) | (frame["open"] > frame["high"] * 1.001) | (frame["open"] < frame["low"] * 0.999)
    raw_intraday = frame["close"] / frame["open"] - 1.0
    raw_overnight = (1.0 + total) / (1.0 + raw_intraday) - 1.0
    # A jump at the open that is fully undone by the close is a misprint.
    bad_open |= (raw_overnight.abs() > 0.10) & (raw_intraday.abs() > 0.10) & (total.abs() < 0.05)
    intraday = raw_intraday.mask(bad_open, 0.0)
    overnight = (1.0 + total) / (1.0 + intraday) - 1.0
    out = pd.DataFrame({"overnight": overnight, "intraday": intraday, "volume": frame["volume"].fillna(0.0)})
    # An unusable open cannot be traded; the day's return is kept in 'overnight'.
    out.loc[bad_open, "volume"] = 0.0
    out.attrs["bad_opens"] = int(bad_open.sum())
    return out.iloc[1:]


def parse_fred(text: str) -> pd.Series:
    """A FRED CSV series; '.' and blanks are missing."""
    lines = [line.split(",") for line in text.strip().splitlines()[1:]]
    values = pd.to_numeric(pd.Series([v[1] for v in lines]), errors="coerce")
    values.index = pd.to_datetime([v[0] for v in lines])
    return values.dropna()


def bill_returns(discount_rate_pct: pd.Series, sessions: pd.DatetimeIndex) -> pd.Series:
    """
    Simple T-bill return earned between consecutive sessions.

    Uses the rate known at the previous session, actual days over 360.
    """
    known = discount_rate_pct.reindex(discount_rate_pct.index.union(sessions)).ffill().reindex(sessions)
    days = np.r_[np.nan, np.diff(sessions.to_numpy()).astype("timedelta64[D]").astype(float)]
    return known.shift(1) / 100.0 * days / 360.0


def align_to_sessions(frame: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """
    Put one ETF on the common calendar.

    Before its first session values are NaN. A later missing session becomes a
    zero return with zero volume (not tradable); the following return already
    covers the gap.
    """
    unknown = frame.index.difference(sessions)
    if len(unknown):
        raise ValueError(f"{len(unknown)} rows are not trading sessions, first {unknown[0].date()}")
    aligned = frame.reindex(sessions)
    listed = sessions >= frame.index[0]
    missing = aligned["intraday"].isna().to_numpy() & listed
    aligned.loc[missing, ["overnight", "intraday", "volume"]] = 0.0
    aligned.attrs["missing_sessions"] = int(missing.sum())
    return aligned
