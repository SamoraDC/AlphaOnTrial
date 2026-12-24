"""The comparison of a rebuilt copy with the published one."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import arena, books, manifest, sources

SPEC = importlib.util.spec_from_file_location("rebuild", Path(__file__).resolve().parents[2] / "rebuild.py")
rebuild = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(rebuild)


def test_the_hash_of_a_table_changes_with_its_values_names_and_types_only(tmp_path):
    table = pd.DataFrame({"a": np.array([1.0, np.nan]), "b": np.array([1, 2], dtype=np.int16)})
    table.to_parquet(tmp_path / "x.parquet", compression="gzip")
    assert manifest.content(pd.read_parquet(tmp_path / "x.parquet")) == manifest.content(table)
    others = [table.assign(a=[1.0, 2.0]), table.rename(columns={"a": "c"}), table.astype({"b": np.int32}), table[:1]]
    assert len({manifest.content(other) for other in [table, *others]}) == 5


def test_a_day_is_compared_table_by_table(monkeypatch):
    urls = books.addresses("BTCUSDT", "2023-02-03", "linear")
    monkeypatch.setattr(sources, "kept", lambda name, make: True)
    monkeypatch.setattr(sources, "origin", lambda name, make: [{"url": u, "sha256": c * 64} for u, c in zip(urls, "ab")])
    monkeypatch.setattr(sources, "cached", lambda name, make: pd.DataFrame({"x": [len(name)]}))
    here = manifest.describe("linear", "BTCUSDT", "2023-02-03")
    assert list(here) == ["book", "trades", *books.TABLES] and here["trades"] == "b" * 16
    assert manifest.difference("linear", "BTCUSDT", "2023-02-03", here) == ""
    assert "other tables (seconds)" in manifest.difference("linear", "BTCUSDT", "2023-02-03", {**here, "seconds": "0"})
    assert "other files (book)" in manifest.difference("linear", "BTCUSDT", "2023-02-03", {**here, "book": "0"})
    assert "deep" not in manifest.describe("linear", "ETHUSDT", "2023-02-03") if urls[0].count("ETHUSDT") else True


def test_the_shared_days():
    days = manifest.shared_days()
    assert len(days) == len(set(days)) == 9 * 96 + 3 * 40
    assert not {pd.Timestamp(day) for _, _, day in days} & set(arena.RESERVE)


def test_numbers_are_compared_with_rounding():
    old = {"a": {"estimate": 1.0, "n": 5, "interval": [0.5, None]}, "b": 2.0}
    assert rebuild.differences(old, {"a": {"estimate": 1.00001, "n": 5, "interval": [0.5, None]}, "b": 2}) == []
    found = rebuild.differences(old, {"a": {"estimate": 1.1, "n": 6, "interval": [0.5, None]}})
    assert found == ["a.estimate: published 1.0, here 1.1", "a.n: published 5, here 6", "b: published 2.0, here None"]


def test_the_other_tables_are_named_once_and_compared(monkeypatch):
    names = manifest.others()
    assert len(names) == len(set(names)) == 9 * 96 + 2 * len(manifest.candles.contracts()) and ("trades", "spot BTCUSDT 2023-01-19") in names
    index = pd.DatetimeIndex(["2024-01-01", "2024-01-01 00:05"])
    monkeypatch.setattr(manifest.candles, "read", lambda symbol: pd.DataFrame({"close": [1.0, 2.0]}, index))
    here = manifest.other("candles", "BTCUSDT")
    assert rebuild.one_table(("candles", "BTCUSDT", here, True)) == "" and "other values" in rebuild.one_table(("candles", "BTCUSDT", "0", True))
    monkeypatch.setattr(manifest.candles, "read", lambda symbol: pd.DataFrame({"close": [1.0, 2.0]}, index.as_unit("ms") + pd.Timedelta(minutes=5)))
    assert manifest.other("candles", "BTCUSDT") != here


def test_a_check_downloads_nothing():
    fetch = sources.fetch
    with manifest.offline(), pytest.raises(FileNotFoundError, match="not here"):
        sources.fetch("https://example.com/x")
    assert sources.fetch is fetch
    answer = rebuild.one_table(("trades", "futures/um NOSUCH 2023-01-19", "0", True))
    assert "FileNotFoundError" in answer and sources.fetch is fetch
