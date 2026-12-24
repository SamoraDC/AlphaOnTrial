"""
The numbers of every README are written by this module from results.json, never by hand.

``study_block`` fills one report, ``scoreboard`` the front page.
"""

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd

from paperlab import catalogue, decay
from paperlab.study import PAPERS, ROOT, Study

START, END = "<!-- results: written by `python -m paperlab report`, do not edit -->", "<!-- /results -->"
# Between the marks goes results/NAME.csv, all of it or the columns listed after a colon.
TABLE = re.compile(r"<!-- table ([\w-]+)(?:: ([^>]*?))? -->\n.*?<!-- /table -->", re.DOTALL)
WINDOWS = [
    ("in_sample", "Ours, in sample"),
    ("before_sample", "Before the sample"),
    ("after_sample", "After the sample"),
    ("until_publication", "Sample end to publication"),
    ("after_publication", "After publication"),
]


def number(value: Optional[float], signed: bool = False) -> str:
    """Three significant digits, enough for a table."""
    if value is None:
        return "–"
    if isinstance(value, str):
        return value
    size = abs(value)
    digits = 0 if size >= 100 else 1 if size >= 10 else 2 if size >= 0.1 or size == 0 else 3 if size >= 0.01 else 4
    text = f"{value:,.{digits}f}"
    if float(text.replace(",", "")) == 0:
        text = text.lstrip("-")
    return ("+" if signed and value > 0 else "") + text.replace("-", "−")


def percent(value: Optional[float]) -> str:
    return "–" if value is None else f"{round(value * 100.0) + 0:.0f}%".replace("-", "−")


def with_t(test: Optional[Dict[str, Any]]) -> str:
    if not test:
        return ""
    return number(test["estimate"]) + ("" if test["t"] is None else f" ({test['t']:.1f})".replace("-", "−"))


def years_text(value: Any) -> str:
    if value is None:
        return "–"
    if value == "infinite":
        return "never"
    return "0" if value < 0.05 else number(value)


def load(study: Study) -> Dict[str, Any]:
    return json.loads((study.path / "results" / "results.json").read_text(encoding="utf-8"))


def _effect_rows(study: Study, results: Dict[str, Any], shown: List[str]) -> List[str]:
    rows = []
    for name, design in study.effects.items():
        effect = results["effects"][name]
        published = "" if "published" not in design else with_t(
            {"estimate": design["published"], "t": design.get("published_t")})
        label = f"**{design['label']}**" if name == study.main else design["label"]
        cells = [with_t(effect["windows"].get(w)) for w in shown]
        rows.append(f"| {label}, {design['unit']} | {published} | " + " | ".join(cells) + " |")
        if any((effect["windows"].get(w) or {}).get("net") for w in shown):
            cells = [with_t((effect["windows"].get(w) or {}).get("net")) for w in shown]
            rows.append("| … after trading costs | | " + " | ".join(cells) + " |")
    return rows


def _decay_text(effect: Dict[str, Any]) -> str:
    d = effect.get("decay")
    if not d:
        return ""
    interval = d["kept_interval"]
    share = f"{percent(interval[0])} to {percent(interval[1])}" if interval else "no finite interval"
    lines = [f"- Left after the sample: **{percent(d['kept'])}** of the earlier size (95% interval {share}); "
             f"the drop is {number(d['drop'])}, t = {number(d['drop_t'])}, p = {d['drop_p']:.3f}."]
    if d["half_life_years"] is not None:
        between = ""
        if d["half_life_interval"]:
            between = " (95% interval " + " to ".join(years_text(v) for v in d["half_life_interval"]) + ")"
        life = years_text(d["half_life_years"])
        lines.append("- Half-life, if the decay was exponential from the end of the sample: "
                     f"{'none, the estimate did not fall' if life == 'never' else life + ' years'}{between}.")
    if effect.get("break"):
        b = effect["break"]
        lines.append(f"- Most likely single break since the start of the sample: {b['date'][:7]}, from "
                     f"{number(b['before'])} to {number(b['after'])}, p = {b['p']:.3f}.")
    if d["power"] is not None:
        lines.append(f"- An unchanged effect would have been found with probability {percent(d['power'])}; the smallest "
                     f"effect found with 80% is {number(d['detectable'])}.")
    return "\n".join(lines)


def study_block(study: Study, results: Dict[str, Any]) -> str:
    """Verdict, table, decay and provenance of one study."""
    main = results["effects"][study.main]
    verdict = main["verdict"]
    if study.sample is None:
        shown = [("after_sample", "Ours, later data")]
    else:
        shown = [w for w in WINDOWS if any(w[0] in e["windows"] for e in results["effects"].values())]
    parts = ["| Reproduction | After the sample | Tradable after costs |", "| --- | --- | --- |",
             f"| **{verdict.get('reproduction', '–')}** | **{verdict.get('after_sample', 'sealed')}** | "
             f"**{verdict.get('tradable', 'sealed')}** |", ""]
    spans = []
    for name, _ in shown:
        window = main["windows"].get(name)
        spans.append(f"{window['from'][:7]} to {window['to'][:7]}" if window else "")
    parts += ["| Estimate (t) | Published | " + " | ".join(label for _, label in shown) + " |",
              "| --- | ---: |" + " ---: |" * len(shown),
              f"| | {_published_span(study)} | " + " | ".join(spans) + " |",
              *_effect_rows(study, results, [name for name, _ in shown]), ""]
    text = _decay_text(main)
    parts += [text, ""] if text else []
    if (study.path / "results" / "effect.svg").exists():
        label = study.effects[study.main]["label"]
        parts += [f"![{label} in blocks of years](results/effect.svg)", ""]
    parts.append(_provenance(results))
    return "\n".join(parts)


def _published_span(study: Study) -> str:
    sample = study.design["windows"].get("in_sample") or study.design["paper"].get("sample")
    return " to ".join(sample) if sample else ""


def _provenance(results: Dict[str, Any]) -> str:
    files = len(results["sources"])
    text = f"Data: {files} public file{'s' if files != 1 else ''}, addresses and hashes in `results/results.json`. "
    openings = results["openings"]
    if not openings:
        return text + "The later data are still sealed."
    first = openings[0]
    text += f"The design was public in commit `{first['design_commit'][:7]}` before the later data were opened on {first['opened']}."
    if len(openings) > 1:
        text += f" It changed {len(openings) - 1} time(s) after that; see the deviations below."
    if results["design_sha256"] != openings[-1]["design_sha256"]:
        text += " **The code changed after the last recorded run.**"
    return text


def studies() -> List[Study]:
    return [Study(f.parent) for f in sorted(PAPERS.glob("*/study.toml"))]


def scoreboard(found: List[Study]) -> str:
    """One table per topic and the totals."""
    rows: Dict[str, List[str]] = {}
    payers: Dict[str, List[str]] = {}
    totals: Counter = Counter()
    for study in found:
        file = study.path / "results" / "results.json"
        if not file.exists():
            continue
        results = load(study)
        if results["sealed"]:
            continue
        main, design, paper = results["effects"][study.main], study.effects[study.main], study.design["paper"]
        verdict = main["verdict"]
        totals.update({("reproduction", verdict["reproduction"]): 1, ("after", verdict["after_sample"]): 1,
                       ("tradable", verdict["tradable"]): 1, "studies": 1})
        windows = main["windows"]
        rows.setdefault(paper["topic"], []).append(
            f"| [{paper.get('short', paper['title'])}](papers/{study.slug}/README.md) | {_citation(paper)} | {design['unit']} | "
            f"{number(design['published'])} | {number((windows.get('in_sample') or {}).get('estimate'))} | "
            f"{with_t(windows['after_sample'])} | {percent(main['decay']['kept'])} | "
            f"{with_t(windows['after_sample']['net']) or 'n/a'} | {verdict['after_sample']} |")
        if "who_pays" in study.design.get("summary", {}):
            payers.setdefault(paper["topic"], []).append(
                f"- **{paper.get('short', paper['title'])}**: {study.design['summary']['who_pays']}")
    parts = [_totals_text(totals), ""]
    for topic in sorted(rows):
        parts += [f"### {topic}", "",
                  "| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |",
                  "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |", *rows[topic], ""]
        if topic in payers:
            parts += ["Who pays:", "", *payers[topic], ""]
    return "\n".join(parts).rstrip()


def _citation(paper: Dict[str, Any]) -> str:
    names = [a.split()[-1] for a in paper["authors"]]
    who = names[0] if len(names) == 1 else " and ".join(names) if len(names) == 2 else f"{names[0]} et al."
    return f"{who} ({paper['year']}), {paper.get('journal_short', paper['journal'])}"


def _totals_text(totals: Counter) -> str:
    if not totals["studies"]:
        return "No finished study yet."
    count = lambda kind, names: ", ".join(f"{n} {totals[(kind, n)]}" for n in names if totals[(kind, n)])  # noqa: E731
    return (f"**{totals['studies']} stud{'y' if totals['studies'] == 1 else 'ies'}.** Reproduction: "
            f"{count('reproduction', [decay.REPRODUCED, decay.PARTLY, decay.NOT_REPRODUCED, decay.NOT_TESTABLE])}. "
            f"After the sample: "
            f"{count('after', [decay.HOLDS, decay.DECAYED, decay.VANISHED, decay.INCONCLUSIVE, decay.REVERSED])}. "
            f"Tradable after costs: {count('tradable', [decay.TRADABLE, decay.NOT_TRADABLE, decay.NOT_A_STRATEGY])}.")


def insert(file: Path, block: str) -> bool:
    """Replace the generated part of a Markdown file; True if it changed."""
    text = file.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise ValueError(f"{file.relative_to(ROOT)} has no place for the results")
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    new = f"{head}{START}\n{block}\n{END}{tail}"
    if new != text:
        file.write_text(new, encoding="utf-8")
    return new != text


def table_block(file: Path, columns: Optional[List[str]] = None) -> str:
    """A saved table as Markdown; numbers are aligned to the right."""
    frame = pd.read_csv(file, keep_default_na=False, na_values=[""])
    frame = frame[columns] if columns else frame
    numeric = [pd.api.types.is_numeric_dtype(frame[c]) for c in frame.columns]
    whole = [n and (frame[c].dropna() % 1 == 0).all() for c, n in zip(frame.columns, numeric)]
    lines = ["| " + " | ".join(frame.columns) + " |", "| " + " | ".join("---:" if n else "---" for n in numeric) + " |"]
    for row in frame.itertuples(index=False):
        cells = ["" if pd.isna(v) else f"{v:.0f}" if w else number(v) if n else str(v).replace("|", "/")
                 for v, n, w in zip(row, numeric, whole)]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def insert_tables(file: Path) -> bool:
    """Refresh every saved table that a page of a study shows; True if one changed."""

    def fresh(found: re.Match) -> str:
        head = found[0].split("\n", 1)[0]
        columns = [c.strip() for c in found[2].split(",")] if found[2] else None
        return f"{head}\n{table_block(file.parent / 'results' / (found[1] + '.csv'), columns)}\n<!-- /table -->"

    text = file.read_text(encoding="utf-8")
    new = TABLE.sub(fresh, text)
    if new != text:
        file.write_text(new, encoding="utf-8")
    return new != text


def write_study(study: Study) -> List[str]:
    """Refresh the pages of one study; the names of the files that changed."""
    changed, readme = [], study.path / "README.md"
    if readme.exists() and (study.path / "results" / "results.json").exists():
        if insert(readme, study_block(study, load(study))):
            changed.append(str(readme.relative_to(ROOT)))
        changed += [str(f.relative_to(ROOT)) for f in sorted(study.path.glob("*.md")) if insert_tables(f)]
    return list(dict.fromkeys(changed))


def write_all() -> List[str]:
    """Refresh every report, the catalogue and the front page; the names of the files that changed."""
    found = studies()
    changed = [name for study in found for name in write_study(study)] + catalogue.write(found)
    if insert(ROOT / "README.md", scoreboard(found)):
        changed.append("README.md")
    return changed
