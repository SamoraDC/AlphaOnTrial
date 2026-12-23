"""Helpers for causality tests: rows after ``CUT`` must never influence the past."""

from typing import Any, List, Tuple

import numpy as np
import pandas as pd

CUT = 260
N = 400


def make_ohlcv(n: int = N, seed: int = 7, freq: str = "D") -> pd.DataFrame:
    """Seeded random-walk OHLCV data with a timezone-aware index."""
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, n)))
    open_ = close * np.exp(rng.normal(0, 0.005, n))
    return pd.DataFrame(
        {
            "open": open_,
            "high": np.maximum(open_, close) * (1 + rng.uniform(0, 0.01, n)),
            "low": np.minimum(open_, close) * (1 - rng.uniform(0, 0.01, n)),
            "close": close,
            "volume": rng.uniform(1e5, 2e6, n),
        },
        index=pd.date_range("2023-01-02 15:00", periods=n, freq=freq, tz="UTC"),
    )


def perturb_future(data: pd.DataFrame, cut: int = CUT, seed: int = 99) -> pd.DataFrame:
    """Replace every row after position ``cut`` with very different values."""
    rng = np.random.default_rng(seed)
    other = data.copy()
    n = len(data) - cut - 1
    scale = np.exp(np.cumsum(rng.normal(-0.01, 0.08, n)))
    for col in other.columns:
        other.iloc[cut + 1 :, other.columns.get_loc(col)] = (
            other[col].iloc[cut + 1 :].to_numpy() * scale
        )
    other.attrs = dict(data.attrs)
    return other


def signal_key(signals: List[Any], until: pd.Timestamp) -> List[Tuple]:
    """Comparable representation of the signals emitted up to ``until``."""
    keys = []
    for s in signals:
        if s.timestamp <= until:
            keys.append(
                (s.timestamp, s.signal_type.value, round(float(s.price), 8),
                 round(float(s.confidence), 8))
            )
    return keys
