"""
Where the numbers in the prose of a report come from.

For every number that a person wrote, this lists the results that round to it, the closest words
first, so that a reader can check that the sentence is about that result. Numbers without any
source come first: they may come from the paper, which is fine, or be wrong. Years, dates and plain
whole numbers up to 12 are left out, and signs are not compared. A match is a hint and not a proof:
large tables contain many values.
"""

import csv
import json
import re
from typing import Any, Iterator, List, NamedTuple, Tuple

from paperlab.report import END, START, TABLE
from paperlab.study import Study

NUMBER = re.compile(r"(?<![\w.,/-])[−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?(?=(?:bps?|x|k|m|bn)\b|(?!\w))(?!/|[.,]\d|-\d)")
COUNTED = re.compile(r"\s?%| points| percent")
LARGE_TABLE = 60  # rows; longer tables hold a value for almost any number and are not searched
WORD = re.compile(r"[a-z]{4,}")


class Known(NamedTuple):
    value: float
    place: str


def values(study: Study) -> List[Known]:
    """Every number of the results and of the design, with its place."""
    found: List[Known] = []

    def walk(node: Any, place: str) -> None:
        if isinstance(node, dict):
            for key, item in node.items():
                walk(item, f"{place} {key}".strip())
        elif isinstance(node, list):
            for item in node:
                walk(item, place)
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            found.append(Known(float(node), place))
        elif isinstance(node, str):
            found.extend(Known(float(text), place) for text in re.findall(r"(?<![\w-])-?\d+(?:\.\d+)?", node))

    folder = study.path / "results"
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    walk({"results": {k: results[k] for k in ("effects",) if k in results}}, "")
    walk({"design": study.design}, "")
    for file in sorted(folder.glob("*.csv")):
        with file.open(encoding="utf-8") as lines:
            rows = list(csv.reader(lines))
        if len(rows) <= LARGE_TABLE:
            for row in rows[1:]:
                for column, cell in zip(rows[0], row):
                    walk(_number(cell), f"table {file.stem} {row[0]} {column}")
    return found


def _number(text: str) -> Any:
    try:
        return float(text)
    except ValueError:
        return text


def prose(text: str) -> Iterator[Tuple[int, str]]:
    """Lines written by hand, with their numbers, without tables, code and links."""
    text = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: "\n" * m[0].count("\n"), text, flags=re.DOTALL)
    text = TABLE.sub(lambda m: "\n" * m[0].count("\n"), text)
    text = re.sub(r"\]\([^)]*\)|`[^`]*`|https?://\S+", "]", text)
    yield from enumerate(text.splitlines(), start=1)


def audit(study: Study) -> List[Tuple[int, str, str, List[str]]]:
    """Line, number, sentence and the most likely places, for every number in the prose."""
    known, out = values(study), []
    lines = dict(prose((study.path / "README.md").read_text(encoding="utf-8")))
    for line_number, line in lines.items():
        line = re.sub(r"(?<=\d),(?=\d\d?(?!\d))", ".", line) if line.startswith(">") else line  # 1,31 in Portuguese
        around = " ".join(lines.get(line_number + k, "") for k in (-1, 0, 1)).lower()
        words = set(WORD.findall(around))
        for match in NUMBER.finditer(line):
            token = match[0].replace("−", "-").replace(",", "")
            digits = len(token.split(".")[1]) if "." in token else 0
            value = abs(float(token))
            plain = digits == 0 and "," not in match[0] and not COUNTED.match(line[match.end():])
            if plain and (value <= 12 or 1800 <= value <= 2100):
                continue
            half = 0.5 * 10.0**-digits + 1e-9
            scales = (1.0, 100.0) if re.match(r"\s?%| points", line[match.end():]) else (1.0,)
            places = {k.place: k.value for k in known if any(abs(abs(k.value) * s - value) <= half for s in scales)}
            best = sorted(places, key=lambda p: -len(words & set(WORD.findall(p.lower().replace("_", " ")))))
            out.append((line_number, match[0], line.strip()[:100], [f"{p} = {places[p]:g}" for p in best[:3]]))
    return out


def listing(study: Study) -> str:
    """The audit as text, numbers without a source first."""
    found = audit(study)
    lines = [f"{study.slug}: {len(found)} numbers in the prose, {sum(not places for *_, places in found)} without a source in the results"]
    for line_number, token, sentence, places in sorted(found, key=lambda f: bool(f[3])):
        lines.append(f"  line {line_number}: {token}   [{sentence}]")
        lines += [f"      {place}" for place in places] or ["      NO SOURCE: must be in the article or in a linked source"]
    return "\n".join(lines)
