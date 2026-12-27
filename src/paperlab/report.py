"""
The tables of every report are written by this module from results.json, never by hand.

``study_block`` fills one report, ``scoreboard`` the page library/SCOREBOARD.md.
"""

import json
import math
import re
from collections import Counter
from pathlib import Path
from statistics import median
from typing import Any, Dict, List, Optional

import pandas as pd

from paperlab import catalogue, decay, shelf
from paperlab.study import PAPERS, ROOT, Study, engine_sha256

START, END = "<!-- results: written by `python -m paperlab report`, do not edit -->", "<!-- /results -->"
# Between the marks goes results/NAME.csv, all of it or the columns listed after a colon.
TABLE = re.compile(r"<!-- table ([\w-]+)(?:: ([^>]*?))? -->\n.*?<!-- /table -->", re.DOTALL)
MARK = re.compile(r"<!--\s*/?\s*table", re.IGNORECASE)
WINDOWS = [
    ("in_sample", "Ours, in sample"),
    ("before_sample", "Before the sample"),
    ("after_sample", "After the sample"),
    ("until_publication", "Sample end to publication"),
    ("after_publication", "After publication"),
]
STALE = "**The design, its code or the shared code changed after these results were made. Run the study again.**"
STAR = "\\* the 95% interval excludes “no effect”."
WORDS = " In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md)."
ARROW = "a → b: the version of the strategy that can be traded is not the one in the rest of the row; a is its result before costs, b its result after them. If this version has another unit, the unit stands below."


UNITS = {  # units that do not explain themselves in a table of many studies
    ("har-volatility", "explained_tomorrow"): "% of the variation explained", ("intraday-crash-reversal", "rebound"): "% per trade",
    ("intraday-crash-reversal", "late_buyer"): "% per trade", ("mechanical-arbitrage", "gap_profit"): "basis points per gap",
    ("spread-impact-volatility", "level"): "% of the break-even spread", ("imbalance-maker-taker", "taker_loss"): "basis points lost per round trip",
}


NAMES = {"trading-strategies-151": "32 rules from 151 Trading Strategies", "formulaic-alphas": "100 of the 101 formulas"}  # what was tested, where the title of the source promises more
MEASURES = {  # effects that are no gain, so that a larger share left is no good news about money
    "har-volatility": "a law of volatility", "market-making": "a cut in risk", "exploratory-latency": "the error of a backtest", "imbalance-maker-taker": "the loss of a rule",
    "publication-decay": "the fall of published signals", "equity-premium-prediction": "the error of a forecast",
}
SITE = "https://github.com/SamoraDC/AlphaOnTrial/blob/"


def name_of(slug: str, paper: Dict[str, Any]) -> str:
    """The short name of a study in tables."""
    return NAMES.get(slug) or paper.get("short") or paper.get("title", slug)


def unit(slug: str, effect: Dict[str, Any]) -> str:
    """The unit of an effect without its explanation; a ratio per year gets its name."""
    said = effect["unit"].split(",")[0]
    return UNITS.get((slug, effect.get("id"))) or {"per year": "Sharpe ratio a year", "a year": "Sharpe ratio a year"}.get(said, said)


def number(value: Any) -> str:
    """At least two significant digits, enough for a table."""
    if value is None:
        return "–"
    if isinstance(value, str):
        return value
    size = abs(value)
    digits = 0 if size >= 100 else 1 if size >= 10 else 2 if size >= 0.1 or size < 1e-7 else 1 - math.floor(math.log10(size))
    text = f"{value:,.{digits}f}"
    if float(text.replace(",", "")) == 0:
        text = text.lstrip("-")
    return text.replace("-", "−")


def percent(value: Any) -> str:
    if value is None or isinstance(value, str):
        return "–"
    return f"{round(value * 100.0) + 0:.0f}%".replace("-", "−")


def chance(p: Optional[float]) -> str:
    return "–" if p is None else "p < 0.001" if p < 0.001 else f"p = {p:.3f}" if p < 0.1 else f"p = {p:.2f}"


def with_t(test: Optional[Dict[str, Any]]) -> str:
    """An estimate, its t-statistic and a star when the interval excludes 'no effect'."""
    if not test:
        return ""
    clear = test.get("clear", test["t"] is not None and abs(test["t"]) >= 1.96)
    t = "" if test["t"] is None else f" ({round(test['t'], 1) + 0.0:.1f})".replace("-", "−")  # adding zero takes the sign from a zero
    return number(test["estimate"]) + t + ("\\*" if clear else "")


def surnames(authors: Any) -> List[str]:
    """Surnames of a list or a sentence of authors; some of them have two words, such as De Bondt."""
    people = authors if isinstance(authors, list) else re.split(r",\s*|\s+and\s+", authors)
    return [re.search(r"(?:\b(?:[Dd]e|[Vv]on|[Vv]an|Muni) )?\S+$", person)[0] for person in people]


def years_text(value: Any) -> str:
    if value is None:
        return "–"
    if value == "infinite":
        return "never"
    return "0" if value < 0.05 else number(value)


def load(study: Study) -> Dict[str, Any]:
    return json.loads((study.path / "results" / "results.json").read_text(encoding="utf-8"))


def current(study: Study, results: Dict[str, Any]) -> bool:
    """Whether the results come from the design, its code and the shared code as they are now."""
    return (results["design_sha256"] == study.design_sha256 and results["sealed"] == study.sealed
            and results["engine_sha256"] == engine_sha256(study))


# ----------------------------------------------------------------- one study


def _row(cells: List[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _span(windows: Dict[str, Any], name: str) -> str:
    return f"{windows[name]['from'][:7]} to {windows[name]['to'][:7]}" if name in windows else ""


def _other_dates(windows: Dict[str, Any], main: Dict[str, Any]) -> str:
    """The dates of an effect when they differ by more than a year from those in the head of the table."""
    if not windows:
        return ""
    first, last = min(w["from"] for w in windows.values()), max(w["to"] for w in windows.values())
    ours = [pd.Timestamp(d) for d in (first, last)]
    head = [pd.Timestamp(d) for d in (min(w["from"] for w in main.values()), max(w["to"] for w in main.values()))]
    far = any(abs((a - b).days) > 366 for a, b in zip(ours, head))
    return f" (data {first[:7]} to {last[:7]})" if far else ""


def _effect_rows(study: Study, results: Dict[str, Any], shown: List[str]) -> List[str]:
    rows, main = [], results["effects"][study.main]["windows"]
    for name, design in study.effects.items():
        windows = results["effects"][name]["windows"]
        published = "" if "published" not in design else with_t({"estimate": design["published"], "t": design.get("published_t")})
        label = f"**{design['label']}**" if name == study.main else design["label"]
        rows.append(_row([f"{label}, {design['unit']}{_other_dates(windows, main)}", published, *(with_t(windows.get(w)) for w in shown)]))
        if any((windows.get(w) or {}).get("net") for w in shown):
            rows.append(_row(["… the same after trading costs", "", *(with_t((windows.get(w) or {}).get("net")) for w in shown)]))
    return rows


def _decay_text(effect: Dict[str, Any], null: float = 0.0) -> str:
    """What is left, how fast it went and what the data could have shown; ``null`` is the value that means "no effect"."""
    d = effect.get("decay")
    if not d:
        if effect.get("over_published") is None:
            return ""
        low, high = effect["over_published_interval"]
        size = f"Our number is {percent(effect['over_published'])} of the published one" if not null else \
            f'The distance from "no effect" ({null:g}) is {percent(effect["over_published"])} of the same distance in the paper'
        return (f"- {size} (95% interval {percent(low)} to {percent(high)}). It comes from another market or period, so a difference need not be decay.")
    interval = d["kept_interval"]
    share = f"95% interval {percent(interval[0])} to {percent(interval[1])}" if interval else \
        "no interval, the effect in the sample is not clearly above zero"
    lines = [f"- After the sample **{percent(d['kept'])}** of the effect is left ({share}). "
             f"The drop is {number(d['drop'])} (t = {number(d['drop_t'])}, {chance(d['drop_p'])})."]
    if d["half_life_years"] is not None:
        lines.append(f"- {_half_life_text(d)}")
    if d["power"] is not None:
        lines.append(f"- Had nothing changed, the effect would have come out above zero with probability {percent(d['power'])}. Had half of it gone, that would "
                     f"have shown as a drop with probability {percent(d['power_of_halving'])}. The smallest effect found with a probability of 80% is {number(d['detectable'])}.")
    if effect.get("break"):
        b = effect["break"]
        lines.append(f"- If there was one sudden break, its most likely date is {b['date'][:7]}, from {number(b['before'])} to {number(b['after'])} "
                     f"({chance(b['p'])}, searched from {b['searched'][0][:7]} to {b['searched'][1][:7]}).")
    return "\n".join(lines)


def _half_life_text(d: Dict[str, Any]) -> str:
    life, between = years_text(d["half_life_years"]), ""
    if d["half_life_interval"]:
        low, high = (years_text(v) for v in d["half_life_interval"])
        if low == "never":
            return "The estimate did not fall, and no fall fits the 95% interval either, so there is no half-life."
        between = f" (95% interval: {low} years or longer, or no fall at all)" if high == "never" else f" (95% interval {low} to {high} years)"
    if life == "never":
        return f"The estimate did not fall, so there is no half-life{between}."
    return f"If the effect decayed exponentially from the end of the sample, its half-life is {life} years{between}."


def study_block(study: Study, results: Dict[str, Any]) -> str:
    """Verdict, table, decay and provenance of one study."""
    main, verdict = results["effects"][study.main], results["verdict"]
    if study.sample is None:
        shown = [("development", "Ours, days used to write the code"), ("after_sample", "Ours, all other days")]
    else:
        shown = WINDOWS
    shown = [w for w in shown if any(w[0] in e["windows"] for e in results["effects"].values())]
    parts = [] if current(study, results) else [STALE, ""]
    parts += ["| Reproduction | After the sample | Tradable after costs |", "| --- | --- | --- |",
              f"| **{verdict.get('reproduction', '–')}** | **{verdict.get('after_sample', 'sealed')}** | "
              f"**{verdict.get('tradable', 'sealed')}** |", ""]
    parts += [_row(["Estimate (t)", "Published", *(label for _, label in shown)]), "| --- | ---: |" + " ---: |" * len(shown),
              _row(["", _published_span(study), *(_span(main["windows"], name) for name, _ in shown)]),
              *_effect_rows(study, results, [name for name, _ in shown]), "", STAR + WORDS, ""]
    text = _decay_text(main, study.effects[study.main].get("null", 0.0))
    parts += [text, ""] if text else []
    if (study.path / "results" / "effect.svg").exists():
        parts += [f"![{study.effects[study.main]['label']} over time](results/effect.svg)", ""]
    parts.append(_provenance(study, results))
    return "\n".join(parts)


def _published_span(study: Study) -> str:
    sample = study.design["windows"].get("in_sample") or study.design["paper"].get("sample")
    return " to ".join(sample) if sample else ""


CREDITS = {  # providers whose licence also covers what is made from their data
    "data.binance.vision": "[Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)",
    "community-api.coinmetrics.io": "[Coin Metrics](https://github.com/coinmetrics/data) keeps its licence, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)",
}


def credits(made: List[Dict[str, Any]]) -> str:
    """One sentence for each provider whose licence asks for it and whose data are behind these results."""
    used = {source["url"].split("/")[2] for results in made for source in results["sources"]}
    return "".join(f"What is made from the data of {credit}. " for host, credit in CREDITS.items() if host in used)


def _design(study: Study, opening: Dict[str, Any]) -> str:
    """The commit of a design with a link to the file as it was then: in this history a commit shows only one of its files."""
    commit = opening["design_commit"]
    return f"[`{commit[:7]}`]({SITE}{commit[:10]}/papers/{study.slug}/study.toml)"


def _provenance(study: Study, results: Dict[str, Any]) -> str:
    files = sum(int(source.get("files", 1)) for source in results["sources"])
    text = f"Data: {files:,} public file{'s' if files != 1 else ''}, addresses and hashes in `results/results.json`. "
    text += credits([results])
    own = [o for o in results["openings"] if not o.get("inherited")]
    for old in (o for o in results["openings"] if o.get("inherited")):
        named = "; ".join(study.effects[e]["label"] if e in study.effects else e for e in old["effects"])
        text += f"Later data seen before this design existed, on {old['opened']}, {old['note']}: *{named}*. "
    if results["sealed"] and own:
        return text + (f"An earlier form of the design was opened on {own[-1]['opened']}. The present form cannot use the later data until it is public.")
    if not own:
        return text + "The later data are still sealed."
    first, last = own[0], own[-1]
    text += f"The design was public in commit {_design(study, first)} before the later data were opened on {first['opened']}."
    if len(own) > 1:
        text += (f" It was corrected after that, so it is no longer blind; the design used here is that of commit "
                 f"{_design(study, last)} (opening {len(own)}, {last['opened']}). The deviations below say what changed.")
    if results["engine_sha256"] != last.get("engine_sha256"):
        text += " The shared statistics or data readers were corrected after the opening, and all numbers were computed again."
    if last.get("moved"):
        text += " **Numbers of the sample moved when the later data were opened: " + "; ".join(last["moved"]) + ".**"
    return text


def studies() -> List[Study]:
    return [Study(f.parent) for f in sorted(PAPERS.glob("*/study.toml"))]


# --------------------------------------------------------------- the scoreboard

SCORES = Path("library") / "SCOREBOARD.md"


def scoreboard(found: List[Study]) -> str:
    """One table per topic, who pays, and the totals."""
    rows: Dict[str, List[str]] = {}
    payers: Dict[str, List[str]] = {}
    totals: Counter = Counter()
    made = []
    for study in found:
        if not (study.path / "results" / "results.json").exists():
            continue
        results = load(study)
        if results["sealed"]:
            continue
        made.append(results)
        main, design, paper = results["effects"][study.main], study.effects[study.main], study.design["paper"]
        verdict, name = results["verdict"], name_of(study.slug, paper)
        totals.update([("reproduction", verdict["reproduction"]), ("after", verdict["after_sample"]),
                       ("tradable", verdict["tradable"]), "studies"])
        windows = main["windows"]
        kept = main["decay"]["kept"] if "decay" in main else None
        traded = results["effects"][study.traded]["windows"].get("after_sample") or {}
        after_costs = with_t(traded.get("net")) or "n/a"
        if traded.get("net") and study.traded != study.main:
            own = unit(study.slug, study.effects[study.traded])
            after_costs = f"{number(traded['estimate'])} → {after_costs}" + (f"<br>{own}" if own != unit(study.slug, design) else "")
        rows.setdefault(paper["topic"], []).append(
            f"| [{name}](../papers/{study.slug}/README.md) | {citation(paper)} | {unit(study.slug, design)} | {number(design.get('published'))} | "
            f"{number(windows['in_sample']['estimate']) if 'in_sample' in windows else 'other data'} | "
            f"{with_t(windows.get('after_sample'))} | {percent(kept)} | {after_costs} | {verdict['after_sample']} |")
        if "who_pays" in study.design.get("summary", {}):
            payers.setdefault(paper["topic"], []).append(f"- **{name}**: {study.design['summary']['who_pays']}")
    parts = [_totals_text(totals), "", *_followed_text(found)]
    for topic in sorted(rows):
        parts += [f"### {topic}", "",
                  "| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |",
                  "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |", *rows[topic], ""]
        if topic in payers:
            parts += ["Who pays:", "", *payers[topic], ""]
    return "\n".join(parts + ([STAR, "", ARROW, "", credits(made)] if rows else [])).rstrip()


def citation(paper: Dict[str, Any]) -> str:
    names = surnames(paper["authors"])
    who = names[0] if len(names) == 1 else " and ".join(names) if len(names) == 2 else f"{names[0]} et al."
    return f"{who} ({paper['year']}), {paper.get('journal_short', paper['journal'])}"


def followed(found: List[Study]) -> List[float]:
    """The share left of every gain that could be followed from the paper's own sample into later years."""
    made = [load(s)["effects"][s.main].get("decay") for s in found if s.slug not in MEASURES and (s.path / "results" / "results.json").exists() and not load(s)["sealed"]]
    return [d["kept"] for d in made if d and d["kept"] is not None]


def _followed_text(found: List[Study]) -> List[str]:
    shares = followed(found)
    if len(shares) < 2:
        return []
    ready = [s for s in found if s.slug in MEASURES and (s.path / "results" / "results.json").exists()]
    holds = [MEASURES[s.slug] for s in ready if load(s)["verdict"].get("after_sample") == decay.HOLDS]
    all_holds = sum(load(s)["verdict"].get("after_sample") == decay.HOLDS for s in found if (s.path / "results" / "results.json").exists())
    text = (f"Of the {len(shares)} gains that could be followed from the paper's own years into later ones, {sum(x < 1 for x in shares)} got smaller, and the median kept "
            f"{percent(median(shares))}.")
    if holds and len(holds) == all_holds:
        text += f" None of the {len(holds)} results that hold is a gain: they are {', '.join(holds[:-1])} and {holds[-1]}."
    return [text, ""]


def _totals_text(totals: Counter) -> str:
    if not totals["studies"]:
        return "No finished study yet."

    def count(kind: str, names: List[str]) -> str:
        return ", ".join(f"{n} {totals[(kind, n)]}" for n in names if totals[(kind, n)])

    return (f"**{totals['studies']} stud{'y' if totals['studies'] == 1 else 'ies'}.** Reproduction: "
            f"{count('reproduction', [decay.REPRODUCED, decay.PARTLY, decay.NOT_REPRODUCED, decay.NOT_TESTABLE])}. "
            "After the sample: "
            f"{count('after', [decay.HOLDS, decay.PRESENT, decay.POSITIVE, decay.DECAYED, decay.INCONCLUSIVE, decay.MOSTLY_GONE, decay.ABSENT, decay.REVERSED, decay.NO_BASE, decay.TOO_FEW])}. "
            "Tradable after costs: "
            f"{count('tradable', [decay.TRADABLE, decay.NOT_SHOWN, decay.LOSES, decay.NOT_TESTED, decay.TOO_FEW, decay.NOT_A_STRATEGY])}.")


# ------------------------------------------------------------- writing the pages


def insert(file: Path, block: str, save: bool = True) -> bool:
    """Replace the generated part of a Markdown file; True if it is not what it was. Without ``save`` the file stays as it is."""
    text = file.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise ValueError(f"{file.relative_to(ROOT)} has no place for the results")
    head, rest = text.split(START, 1)
    new = f"{head}{START}\n{block}\n{END}{rest.split(END, 1)[1]}"
    if new != text and save:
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
        cells = ["" if pd.isna(v) else f"{v:{'.0f' if c == 'Year' else ',.0f'}}".replace("-", "−") if w else number(v) if n else str(v).replace("|", "/")
                 for c, v, n, w in zip(frame.columns, row, numeric, whole)]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def insert_tables(file: Path, sealed: bool = False, save: bool = True) -> bool:
    """Refresh every saved table that a page of a study shows; True if one was old. Without ``save`` the file stays as it is."""

    def fresh(found: re.Match) -> str:
        head = found[0].split("\n", 1)[0]
        columns = [c.strip() for c in found[2].split(",")] if found[2] else None
        try:
            table = table_block(file.parent / "results" / f"{found[1]}.csv", columns)
        except (FileNotFoundError, KeyError):
            if not sealed:
                raise
            table = "*This table needs the later data, which are sealed.*"
        return f"{head}\n{table}\n<!-- /table -->"

    text = file.read_text(encoding="utf-8")
    if len(MARK.findall(text)) != 2 * len(TABLE.findall(text)):
        raise ValueError(f"{file}: a mark of a table is misspelt or has no end, so the table would never be refreshed")
    new = TABLE.sub(fresh, text)
    if new != text and save:
        file.write_text(new, encoding="utf-8")
    return new != text


def write_study(study: Study, save: bool = True) -> List[str]:
    """Refresh the pages of one study; the names of the files that changed or, without ``save``, that are old."""
    changed, readme = [], study.path / "README.md"
    if readme.exists() and (study.path / "results" / "results.json").exists():
        results = load(study)
        if insert(readme, study_block(study, results), save):
            changed.append(str(readme.relative_to(ROOT)))
        changed += [str(f.relative_to(ROOT)) for f in sorted(study.path.glob("*.md")) if insert_tables(f, results["sealed"], save)]
    return list(dict.fromkeys(changed))


def write_all(save: bool = True) -> List[str]:
    """Refresh every report, the catalogue, the scoreboard and the library; the names of the files that changed or, without ``save``, that are old."""
    found = studies()
    changed = [name for study in found for name in write_study(study, save)] + catalogue.write(ROOT / "catalogue", found, save)
    if insert(ROOT / SCORES, scoreboard(found), save):
        changed.append(SCORES.as_posix())
    made = {study.slug: load(study) for study in found if (study.path / "results" / "results.json").exists()}
    return changed + shelf.write(ROOT / "library", found, made, save)


def stale(found: List[Study]) -> List[str]:
    """What is old or missing although the pages agree with the results."""
    out = []
    for study in found:
        if (study.path / "results" / "results.json").exists():
            if not current(study, load(study)):
                out.append(f"{study.slug}: results are older than the design or the shared code, run it again")
            if not (study.path / "README.md").exists():
                out.append(f"{study.slug}: has results but no report")
    return out + catalogue.missing(ROOT / "catalogue", found) + (shelf.missing(found) if (ROOT / "library").exists() else [])
