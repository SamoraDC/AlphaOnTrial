"""The comparison of a rebuilt copy with the published one."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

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
