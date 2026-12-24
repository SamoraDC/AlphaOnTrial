import os

import pandas as pd
import pytest

from paperlab import crew, sources


def test_order_sources_and_limits_survive(monkeypatch):
    monkeypatch.setattr(sources, "_used", {"old": {"url": "old"}})

    def work(x):
        sources._used[f"u{x}"] = {"url": f"u{x}", "sha256": str(x)}
        try:
            sources.check_day("2024-01-01")
            seen = True
        except RuntimeError:
            seen = False
        return x * x, seen, os.getpid()

    with sources.only(None, pd.Timestamp("2023-06-08")):
        done = crew.each(work, range(12), processes=3)
    assert [x for x, _, _ in done] == [x * x for x in range(12)] and not any(seen for _, seen, _ in done)
    assert set(sources._used) == {"old", *(f"u{x}" for x in range(12))}
    if "fork" in __import__("multiprocessing").get_all_start_methods():
        assert os.getpid() not in {pid for _, _, pid in done}


def test_an_error_in_a_helper_is_not_lost():
    def work(x):
        if x == 7:
            raise ValueError("seven")
        return x

    with pytest.raises(ValueError, match="seven"):
        crew.each(work, range(10))
    assert crew.each(work, [1, 2]) == [1, 2]
