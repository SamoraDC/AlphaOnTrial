"""Portfolios sorted on a signal: the spread and who is on each side of it."""

from typing import NamedTuple

import pandas as pd


class Sides(NamedTuple):
    spread: pd.Series  # long minus short
    long_side: pd.Series  # long portfolio minus the average portfolio of the sort
    short_side: pd.Series  # average portfolio minus the short one; the two sides add up to the spread


def sides(portfolios: pd.DataFrame, long: str, short: str) -> Sides:
    """
    Split a spread at the average of all portfolios of the same sort.

    ``portfolios`` holds every portfolio of one sort once, such as the ten deciles,
    and nothing else. Months in which one of them is missing are left out.
    """
    table = portfolios.dropna()
    average = table.mean(axis=1)
    return Sides(table[long] - table[short], table[long] - average, average - table[short])
