"""
What a trade costs in fees, by exchange, product, client and date. Most sources are pages of the exchanges, some kept by a web archive.

catalogue/fees.csv has one line per fee with the first and the last day on which a source shows it. ``regular`` is a client
without any discount, ``best`` the lowest public tier, which asks for a very large volume. Between two sightings of different fees the
day of the change is not known: the higher one is used, so that a strategy never looks better than it was.
"""

from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import pandas as pd

FILE = Path(__file__).resolve().parents[2] / "catalogue" / "fees.csv"


class Fee(NamedTuple):
    """Basis points of the value traded, per side; negative is a rebate."""

    maker: float
    taker: float


@lru_cache(maxsize=1)
def table() -> pd.DataFrame:
    return pd.read_csv(FILE, parse_dates=["first", "last"])


def fee(exchange: str, product: str, client: str, day: object) -> Fee:
    """``product`` is 'linear', 'inverse' or 'spot' on Bybit, 'futures/um' or 'spot' on Binance."""
    return _fee(exchange, product, client, pd.Timestamp(day).normalize())


@lru_cache(maxsize=65536)
def _fee(exchange: str, product: str, client: str, day: pd.Timestamp) -> Fee:
    all_fees = table()
    own = all_fees[(all_fees["exchange"] == exchange) & (all_fees["product"] == product) & (all_fees["client"] == client)]
    if not len(own):
        raise KeyError(f"no fee for {exchange}, {product}, {client}")
    now = own[(own["first"] <= day) & (day <= own["last"])]
    if len(now):  # two tiers on the day of a change: the lower one was open to the best client
        return Fee(float(now["maker_bps"].min()), float(now["taker_bps"].min()))
    near = pd.concat([own[own["last"] < day].nlargest(1, "last"), own[own["first"] > day].nsmallest(1, "first")])
    return Fee(float(near["maker_bps"].max()), float(near["taker_bps"].max()))
