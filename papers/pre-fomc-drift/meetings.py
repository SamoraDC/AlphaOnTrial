"""The days of the scheduled meetings of the Fed's policy committee, and what the S&P 500 did around each announcement."""

import re
from typing import List

import pandas as pd

from paperlab.sources import fetch

HISTORY = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{year}.htm"
EVENTS = "https://www.frbsf.org/wp-content/uploads/USMPD.xlsx"

# Days that the paper leaves out: news about the discount rate came out on the meeting day itself (footnote 5), and the
# announcement of 26 March 1996 came in the morning (footnote 7). From February to August 1994 the hours still changed.
LEFT_OUT = ["1990-12-18", "1994-02-04", "1994-03-22", "1994-05-17", "1994-07-06", "1994-08-16", "1996-03-26"]


def last_days(page: str) -> List[pd.Timestamp]:
    """The last day of every meeting on one page: '4-5 February' counts as the 5th, telephone conferences do not count."""
    days = []
    for heading in re.findall(r"<h5[^>]*>(.*?)</h5>", page, flags=re.S):
        found = re.fullmatch(r"\s*([A-Z][a-z]+) (\d+)(?:-(?:([A-Z][a-z]+) )?(\d+))? Meeting - (\d{4})\s*", heading)
        if found:
            month, first, other, last, year = found.groups()
            days.append(pd.to_datetime(f"{last or first} {other or month} {year}", format="%d %B %Y"))
    return days


def scheduled() -> pd.DataFrame:
    """
    One row per scheduled meeting since 1980, by the day of the announcement (before 1994: the last day of the meeting).

    ``press`` marks a press conference after it and ``around`` is the move of the S&P 500 in percent from 10 minutes before
    the announcement to 20 minutes after it, or to one hour after the start of the press conference. It is unknown before 1996.
    """
    early = [day for year in range(1980, 1994) for day in last_days(fetch(HISTORY.format(year=year)).read_text(encoding="utf-8"))]
    events = pd.read_excel(fetch(EVENTS), sheet_name="Monetary Events")
    events.index = pd.DatetimeIndex(pd.to_datetime(events["Date"]))
    events = events[events["Unscheduled"] == 0]
    late = pd.DataFrame({"press": events["PC"] == 1, "around": events["SP500"]})
    table = pd.concat([pd.DataFrame({"press": False, "around": float("nan")}, index=pd.DatetimeIndex(early)), late]).sort_index()
    return table[~table.index.isin(pd.to_datetime(LEFT_OUT))]


def left_out() -> pd.DatetimeIndex:
    return pd.to_datetime(LEFT_OUT)
