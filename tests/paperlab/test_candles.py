"""Candles: old and new forms of the monthly file, and the frozen rows after the end of a contract."""

import zipfile

import numpy as np
import pandas as pd

from paperlab import candles, sources

HEAD = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore\n"


def month(folder, name: str, start: str, values: list, header: bool, micro: bool):
    t0, scale = int(pd.Timestamp(start).timestamp()) * 1000, 1000 if micro else 1
    rows = [f"{(t0 + 300_000 * i) * scale},{10 + i},{12 + i},{9 + i},{11 + i},{v / 10},{t0 * scale},{v},3,1,{v / 2},0" for i, v in enumerate(values)]
    with zipfile.ZipFile(folder / name, "w") as archive:
        archive.writestr("x.csv", (HEAD if header else "") + "\n".join(rows) + "\n")
    return folder / name


def test_months_are_joined_and_the_frozen_end_is_cut(tmp_path):
    files = [month(tmp_path, "a.zip", "2021-01-31 23:50", [100, 0], False, False),
             month(tmp_path, "b.zip", "2021-02-01 00:00", [300, 0, 500, 0, 0], True, True)]
    frame = candles.reduce(files)
    assert list(frame.columns) == candles.KEPT and len(frame) == 5  # a candle without trades stays, the frozen end does not
    assert frame.index[0] == pd.Timestamp("2021-01-31 23:50") and (np.diff(frame.index) == np.timedelta64(5, "m")).all()
    assert list(frame["value"]) == [100, 0, 300, 0, 500] and frame["close"].iloc[2] == 11.0 and frame["bought"].iloc[4] == 250


def test_a_sealed_study_sees_only_its_window(monkeypatch, tmp_path):
    file = month(tmp_path, "a.zip", "2021-01-01", [1] * 2000, True, False)
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(candles, "_fetch", lambda url: file)
    with sources.only(None, pd.Timestamp("2021-01-03")):
        assert candles.read("XUSDT", "2021-01", "2021-01").index[-1] == pd.Timestamp("2021-01-03")
    assert candles.read("XUSDT", "2021-01", "2021-01").index[-1] > pd.Timestamp("2021-01-07")


def test_the_list_of_contracts():
    table = candles.contracts()
    assert len(table) == 935 and table["symbol"].is_unique and (table["first"] <= table["last"]).all()
