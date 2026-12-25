import json
from types import SimpleNamespace

import pytest

from paperlab import numbers
from paperlab.report import END, START


@pytest.mark.parametrize("text,tokens", [
    ("It lost 9% per month after 12 points", ["9", "12"]), ("About 1,950 funds in 1950, 7 of them large", ["1,950"]),
    ("A loss of 47bp, or 47x the cost of $4.7m", ["47", "47", "4.7"]), ("from 1993-03 to 2016-12-23, the 47th", []),
    ("t = 1.9.", ["1.9"]), ("0.35, 0.36", ["0.35", "0.36"]),
])
def test_which_numbers_are_listed(tmp_path, text, tokens):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "results.json").write_text("{}")
    (tmp_path / "README.md").write_text(text)
    assert [token for _, token, _, _ in numbers.audit(SimpleNamespace(path=tmp_path, slug="s", design={}))] == tokens


def test_every_number_shows_where_it_may_come_from(tmp_path):
    (tmp_path / "results").mkdir()
    effect = {"spread": {"windows": {"after_sample": {"estimate": 0.671, "t": -1.94, "n": 1300}}, "decay": {"kept": 0.5267}}}
    (tmp_path / "results" / "results.json").write_text(json.dumps({"effects": effect, "sources": [{"bytes": 71}]}))
    (tmp_path / "results" / "small.csv").write_text("Name,Value\na,0.6666\n")
    (tmp_path / "results" / "large.csv").write_text("Name,Value\n" + "a,0.71\n" * 100)
    (tmp_path / "README.md").write_text(
        f"{START}\n99.99\n{END}\n"
        "> 53% was left, and the value 0.67.\n"
        "Left 53%, t = −1.9, 1,300 rows in 1993, 10 deciles, [paper](https://x.y/77.77).\n"
        "Invented 0.71 and 14%. Not a share: 53.\n"
        "<!-- table small -->\n| 88.88 |\n<!-- /table -->\n"
        "After the sample the spread was 0.67.\n")
    study = SimpleNamespace(path=tmp_path, slug="s", design={"cost": {"pct": 0.65}})
    found = {(line, token): places for line, token, _, places in numbers.audit(study)}
    assert [k for k, places in found.items() if not places] == [(6, "0.71"), (6, "14"), (6, "53")]
    assert found[(4, "0.67")] and found[(5, "1,300")] == ["results effects spread windows after_sample n = 1300"]
    assert found[(10, "0.67")][0] == "results effects spread windows after_sample estimate = 0.671"
    text = numbers.listing(study)
    assert "9 numbers in the prose, 3 without a source" in text and text.index("NO SOURCE") < text.index("1,300")
