"""The last tests on reserved days: what is published follows from the published rows."""

import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from paperlab import arena

FOLDER = Path(__file__).resolve().parents[2] / "library" / "reserve"
TESTS = sorted(FOLDER.glob("*.py"))


def load(file: Path):
    spec = importlib.util.spec_from_file_location(f"reserve_{file.stem}", file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_shared_reader_refuses_reserved_days():
    assert not set(arena.RESERVE) & set(arena.CALENDAR)
    with pytest.raises(RuntimeError, match="final test"):
        arena.market("BTCUSDT", arena.RESERVE[3])


@pytest.mark.parametrize("file", TESTS, ids=lambda file: file.stem)
def test_the_answers_follow_from_the_published_rows(file):
    module = load(file)
    rows, record = FOLDER / f"{module.SLUG}.csv", FOLDER / f"{module.SLUG}.json"
    assert file.name in (FOLDER / "README.md").read_text(encoding="utf-8")
    if not rows.exists():
        assert not record.exists()
        return  # the design is public, the days are not read yet
    frame, said = pd.read_csv(rows, parse_dates=["day"]), json.loads(record.read_text(encoding="utf-8"))
    assert set(frame["day"]) <= set(arena.RESERVE)
    for ours, theirs in zip(module.answers(frame), said["answers"], strict=True):
        assert ours["question"] == theirs["question"] and ours["answer"] == theirs["answer"] and ours["days"] == theirs["days"]
        assert [ours[k] for k in ("estimate", "t", "low", "high")] == pytest.approx([theirs[k] for k in ("estimate", "t", "low", "high")], rel=1e-4, abs=1e-5)
