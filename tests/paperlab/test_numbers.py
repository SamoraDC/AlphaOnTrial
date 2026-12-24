import json
from types import SimpleNamespace

from paperlab import numbers
from paperlab.report import END, START


def test_every_number_shows_where_it_may_come_from(tmp_path):
    (tmp_path / "results").mkdir()
    effect = {"spread": {"windows": {"after_sample": {"estimate": 0.671, "t": -1.94, "n": 1300}}, "decay": {"kept": 0.5267}}}
    (tmp_path / "results" / "results.json").write_text(json.dumps({"effects": effect, "sources": [{"bytes": 71}]}))
    (tmp_path / "results" / "small.csv").write_text("Name,Value\na,0.6666\n")
    (tmp_path / "results" / "large.csv").write_text("Name,Value\n" + "a,0.71\n" * 100)
    (tmp_path / "README.md").write_text(
        f"{START}\n99.99\n{END}\n"
        "> Sobrou 53% e o valor 0,67.\n"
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
