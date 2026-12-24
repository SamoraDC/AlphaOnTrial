"""The search for crashes on made-up candles in which they were planted."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

FILE = Path(__file__).resolve().parents[2] / "papers" / "intraday-crash-reversal" / "replicate.py"
spec = importlib.util.spec_from_file_location("intraday_crash_reversal", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
events = code.events


def candles(days=70, crash=(65, 100), size=0.06, back=0.02, seed=1):
    """Quiet five-minute prices; on one day the price falls by ``size`` in three candles and an hour later has won back ``back``."""
    rng = np.random.default_rng(seed)
    n = days * events.DAY
    log = np.cumsum(rng.choice([-1.0, 0.0, 1.0], n) * 2e-4)
    at = crash[0] * events.DAY + crash[1]
    shape = np.zeros(n)
    shape[at - 2:] -= size / 3.0
    shape[at - 1:] -= size / 3.0
    shape[at:] -= size / 3.0
    shape[at + 6:] += back
    close = 100.0 * np.exp(log + shape)
    index = pd.date_range("2024-01-01", periods=n, freq="5min", name="time")
    value = np.full(n, 1e5)
    value[at - 2: at + 1] = 1e6
    return pd.DataFrame({"open": close, "high": close, "low": close, "close": close, "volume": value / close, "value": value, "bought": 0.4 * value}, index), at


def test_a_planted_crash_is_found_at_its_end():
    frame, at = candles()
    found = events.find(frame)
    falls = found[(found["side"] == -1) & (found["percent"] == 4.0) & (found["times"] == 8.0)]
    assert len(falls) == 1 and falls.index[0] == frame.index[at] + events.CANDLE
    row = falls.iloc[0]
    assert 5.0 < row["size"] < 6.5 and abs(row["after_60"] - 2.0) < 0.5 and abs(row["after_15"]) < 0.5 and abs(row["late"] - 2.0) < 0.5
    assert np.isclose(row["bought_before"], 40.0) and np.isclose(row["dollars"], 2.88e7) and row["traded"] == 1.0


def test_two_percent_is_reached_a_candle_earlier_and_a_rise_is_no_fall():
    frame, at = candles()
    found = events.find(frame)
    small = found[(found["side"] == -1) & (found["percent"] == 2.0) & (found["times"] == 6.0)]
    assert small.index[0] in (frame.index[at - 2] + events.CANDLE, frame.index[at - 1] + events.CANDLE)
    assert not len(found[(found["side"] == 1) & (found["percent"] == 4.0)])


def test_the_event_does_not_depend_on_what_comes_later():
    frame, at = candles()
    known = ["side", "percent", "times", "size", "usual", "traded", "dollars", "step", "bought_before"]
    whole, cut = events.find(frame), events.find(frame.iloc[: (at // events.DAY + 1) * events.DAY])
    pd.testing.assert_frame_equal(whole.loc[: cut.index[-1], known], cut[known])


def test_a_contract_that_ends_keeps_its_last_price():
    frame, at = candles()
    row = events.find(frame.iloc[: at + 3]).iloc[-1]
    assert np.isclose(row["after_60"], (frame["close"].iloc[at + 2] / frame["close"].iloc[at] - 1.0) * 100.0)


def test_events_are_an_hour_apart_and_the_most_traded_contract_wins():
    moments = pd.DatetimeIndex(["2024-01-01 10:00", "2024-01-01 10:00", "2024-01-01 10:55", "2024-01-01 11:00", "2024-01-01 11:30", "2024-01-02 00:00"])
    frame = pd.DataFrame({"side": -1, "percent": 4.0, "times": 8.0, "contract": list("ABCDEF"), "after_60": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]}, moments)
    own = code.chosen(frame, -1)
    assert list(own["contract"]) == ["A", "D", "F"] and list(code.by_day(own, "after_60")) == [2.5, 6.0]
    assert not len(code.chosen(frame, 1))


def test_a_late_buyer_of_a_contract_that_ends_gets_its_last_price():
    frame, at = candles()
    row = events.find(frame.iloc[: at + 3]).iloc[-1]
    assert np.isclose(row["late"], (frame["close"].iloc[at + 2] / frame["close"].iloc[at + 1] - 1.0) * 100.0)


def test_a_new_price_after_a_pause_is_no_fall_within_the_hour_and_costs_stay_known():
    frame, _ = candles(size=0.0, back=0.0)
    after = frame.index >= frame.index[65 * events.DAY]
    frame.loc[after, ["open", "high", "low", "close"]] *= 0.9
    pause = (frame.index >= frame.index[63 * events.DAY]) & ~after
    assert not len(events.find(frame[~pause]))
    frame.loc[frame.index >= frame.index[66 * events.DAY], "close"] *= 0.9  # a fall without a pause, days after it
    row = events.find(frame[~pause]).iloc[0]
    assert np.isfinite(row["step"]) and abs(row["size"] - 10.0) < 1.0


def test_the_buyer_pays_the_funding_that_falls_due_after_he_bought():
    rate = pd.Series([0.001, 0.002, -0.004], pd.DatetimeIndex(["2024-01-01 08:00", "2024-01-01 09:00", "2024-01-01 16:00"]))
    moments = pd.DatetimeIndex(["2024-01-01 07:30", "2024-01-01 08:00", "2024-01-01 08:30", "2024-01-01 10:00", "2024-01-01 15:05"])
    assert np.allclose(code.paid_in_the_hour(rate, moments), [0.1, 0.2, 0.2, 0.0, -0.4])
