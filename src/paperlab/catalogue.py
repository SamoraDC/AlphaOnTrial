"""The list of candidate papers, catalogue/papers.csv, as a page with the state of each one."""

from pathlib import Path
from typing import Dict, List

import pandas as pd

from paperlab.study import Study

START, END = "<!-- papers: written by `python -m paperlab report`, do not edit -->", "<!-- /papers -->"
FIDELITY = {"authors_data": "authors' data", "same_data": "same source", "open_replication": "open replication",
            "similar_data": "similar data", "other_market": "other market"}


def state(row: pd.Series, studies: Dict[str, Study]) -> str:
    study = studies.get(row["study"])
    if study is None:
        return ""
    link = f"[{study.slug}](../papers/{study.slug}/README.md)"
    return f"{link}" if not study.sealed else f"{link} (design)"


def page(papers: pd.DataFrame, studies: List[Study]) -> str:
    """One table per area, by year; the numbers are what the article reports."""
    by_name = {s.slug: s for s in studies}
    finished = sum(name in by_name and not by_name[name].sealed for name in papers["study"])
    parts = [f"**{len(papers)} papers**, {finished} studied.", ""]
    for area, group in papers.groupby("area", sort=True):
        parts += [f"## {area}", "", "| Paper | Claim | Data | Open copies | Study |", "| --- | --- | --- | --- | --- |"]
        for _, row in group.sort_values(["year", "authors"]).iterrows():
            name = f"[{row['title']}](https://doi.org/{row['doi']})" if row["doi"] else row["title"]
            claim = row["claim"].replace("|", "/").replace("\n", " ") + ("" if row["number_seen_in_article"] == "yes" else " †")
            links = " · ".join(f"[{label}]({row[key]})" for label, key in (("article", "open_copy"), ("code", "code")) if row[key])
            data = FIDELITY.get(row["fidelity"], row["fidelity"])
            parts.append(f"| {row['authors'].replace(';', ',')} ({row['year']}), {name}, *{row['journal']}* | {claim} | {data} | "
                         f"{links} | {state(row, by_name)} |")
        parts.append("")
    return "\n".join(parts).rstrip()


def missing(folder: Path, studies: List[Study]) -> List[str]:
    """Studies that no paper of the list names."""
    papers = folder / "papers.csv"
    named = set(pd.read_csv(papers, keep_default_na=False)["study"]) if papers.exists() else {s.slug for s in studies}
    return [f"{s.slug}: write its name in the column 'study' of catalogue/papers.csv" for s in studies if s.slug not in named]


def write(folder: Path, studies: List[Study], save: bool = True) -> List[str]:
    """Refresh README.md in ``folder`` from papers.csv; its name if it changed. Without ``save`` the file stays as it is."""
    readme, papers = folder / "README.md", folder / "papers.csv"
    if not (papers.exists() and readme.exists()):
        return []
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    new = f"{head}{START}\n{page(pd.read_csv(papers, keep_default_na=False), studies)}\n{END}{rest.split(END, 1)[1]}"
    if new == text:
        return []
    if save:
        readme.write_text(new, encoding="utf-8")
    return [f"{folder.name}/README.md"]
