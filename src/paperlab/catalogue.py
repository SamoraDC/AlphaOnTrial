"""The list of candidate papers, catalogue/papers.csv, as a page with the state of each one."""

from pathlib import Path
from typing import Dict, List

import pandas as pd

from paperlab.study import ROOT, Study

FILE = ROOT / "catalogue" / "papers.csv"
START, END = "<!-- papers: written by `python -m paperlab report`, do not edit -->", "<!-- /papers -->"
FIDELITY = {"authors_data": "authors' data", "same_data": "same source", "open_replication": "open replication",
            "similar_data": "similar data", "other_market": "other market"}


def load(file: Path = FILE) -> pd.DataFrame:
    return pd.read_csv(file, keep_default_na=False)


def state(row: pd.Series, studies: Dict[str, Study]) -> str:
    study = studies.get(row["study"])
    if study is None:
        return "open"
    link = f"[{study.slug}](../papers/{study.slug}/README.md)"
    return f"{link}" if not study.sealed else f"{link} (design)"


def page(papers: pd.DataFrame, studies: List[Study]) -> str:
    """One table per area, by year; the numbers are what the article reports."""
    by_name = {s.slug: s for s in studies}
    finished = sum(name in by_name and not by_name[name].sealed for name in papers["study"])
    parts = [f"**{len(papers)} papers**, {finished} studied.", ""]
    for area, group in papers.groupby("area", sort=True):
        parts += [f"## {area}", "", "| Paper | Claim | Data | Study |", "| --- | --- | --- | --- |"]
        for _, row in group.sort_values(["year", "authors"]).iterrows():
            name = f"[{row['title']}](https://doi.org/{row['doi']})" if row["doi"] else row["title"]
            claim = row["claim"].replace("|", "/").replace("\n", " ")
            data = FIDELITY.get(row["fidelity"], row["fidelity"])
            parts.append(f"| {row['authors']} ({row['year']}), {name}, *{row['journal']}* | {claim} | {data} | "
                         f"{state(row, by_name)} |")
        parts.append("")
    return "\n".join(parts).rstrip()


def write(studies: List[Study]) -> List[str]:
    """Refresh catalogue/README.md; its name if it changed."""
    readme = FILE.parent / "README.md"
    if not (FILE.exists() and readme.exists()):
        return []
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    new = f"{head}{START}\n{page(load(), studies)}\n{END}{rest.split(END, 1)[1]}"
    if new == text:
        return []
    readme.write_text(new, encoding="utf-8")
    return [str(readme.relative_to(ROOT))]
