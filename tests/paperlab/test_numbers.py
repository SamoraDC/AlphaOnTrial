import json
from types import SimpleNamespace

from paperlab import numbers
from paperlab.report import END, START


def test_only_numbers_without_a_source_are_listed(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "results.json").write_text(json.dumps({"kept": 0.5267, "t": -1.94, "text": "1965-01", "n": 1300}))
    (tmp_path / "results" / "extra.csv").write_text("Name,Value\na,0.6666\n")
    (tmp_path / "README.md").write_text(
        f"{START}\n99.99\n{END}\n"
        "> Sobrou 53% e o valor 0,67.\n"
        "Left 53%, t = −1.9, 1,300 rows in 1993, 10 deciles, table 0.67, [paper](https://x.y/77.77).\n"
        "Invented 0.71 and 14%. Not a share: 53.\n"
        "<!-- table extra -->\n| 88.88 |\n<!-- /table -->\n")
    study = SimpleNamespace(path=tmp_path, slug="s", design={"cost": {"pct": 0.65}})
    assert [line.split(": ")[1].split(" in")[0] for line in numbers.unmatched(study)] == ["0.71", "14", "53"]
    assert numbers.unmatched(study)[0].startswith("s/README.md:6")
