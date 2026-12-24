"""
Find numbers in the prose of a report that none of its results contains.

A number passes when some value of results.json, of a saved table or of study.toml rounds to it,
or a hundred times that value when the text says percent. Years, dates, and whole numbers up to 12 are not checked. The
rest is listed for a person to look at: it may come from the paper, which is fine, or be wrong.
"""

import csv
import json
import re
from typing import Any, Iterator, List, Set, Tuple

from paperlab.report import END, START, TABLE
from paperlab.study import Study

NUMBER = re.compile(r"(?<![\w.,/-])[−-]?\d[\d,]*(?:\.\d+)?(?![\w/]|[.,]\d|-\d)")


def values(study: Study) -> Set[float]:
    """Every number that the study knows."""
    found: Set[float] = set()

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            for item in node.values():
                walk(item)
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, (int, float)) and not isinstance(node, bool):
            found.add(float(node))
        elif isinstance(node, str):
            for text in re.findall(r"-?\d+(?:\.\d+)?", node):
                found.add(float(text))

    folder = study.path / "results"
    walk({k: v for k, v in json.loads((folder / "results.json").read_text(encoding="utf-8")).items() if k != "sources"})
    walk(study.design)
    for file in folder.glob("*.csv"):
        with file.open(encoding="utf-8") as lines:
            walk([_number(cell) for row in csv.reader(lines) for cell in row])
    return found


def _number(text: str) -> Any:
    try:
        return float(text)
    except ValueError:
        return text


def prose(text: str) -> Iterator[Tuple[int, str]]:
    """Lines written by hand, with their numbers, without tables, code, links and headings."""
    text = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda m: "\n" * m[0].count("\n"), text, flags=re.DOTALL)
    text = TABLE.sub(lambda m: "\n" * m[0].count("\n"), text)
    text = re.sub(r"\]\([^)]*\)|`[^`]*`|https?://\S+", "]", text)
    for number, line in enumerate(text.splitlines(), start=1):
        yield number, line


def unmatched(study: Study) -> List[str]:
    known, out = values(study), []
    for line_number, line in prose((study.path / "README.md").read_text(encoding="utf-8")):
        line = re.sub(r"(?<=\d),(?=\d\d(?!\d))", ".", line) if line.startswith(">") else line  # 1,31 in Portuguese
        for match in NUMBER.finditer(line):
            token = match[0].replace("−", "-").replace(",", "")
            digits = len(token.split(".")[1]) if "." in token else 0
            value = abs(float(token))
            if digits == 0 and (value <= 12 or 1800 <= value <= 2100):
                continue
            half = 0.5 * 10.0**-digits + 1e-9
            scales = (1.0, 100.0) if re.match(r"\s?%| points", line[match.end():]) else (1.0,)
            if not any(abs(abs(v) * scale - value) <= half for v in known for scale in scales):
                out.append(f"{study.slug}/README.md:{line_number}: {match[0]} in: {line.strip()[:110]}")
    return out
