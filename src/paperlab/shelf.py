"""
The library of strategies: every finished study on the shelf where its results put it, not where anybody would like it.

The shelf follows from the verdicts of the program. The kind of the strategy, how long it holds a position and one sentence on
why it worked or failed come from the [summary] table of study.toml: ``kind``, ``horizon``, ``who_pays`` and ``why``; ``fades``
only where the share that is left would mislead.
"""

from pathlib import Path
from typing import Any, Dict, List

from paperlab import decay
from paperlab.study import Study

START, END = "<!-- shelves: written by `python -m paperlab report`, do not edit -->", "<!-- /shelves -->"
WORKS, THERE, OPEN, LOSES, LAWS = "works", "there", "open", "loses", "laws"
SHELVES = {
    WORKS: ("Works after costs", "The version that can be traded earned something after costs, after the sample."),
    THERE: ("There before costs, no profit shown after them", "The effect is still visible in later data. What is left after costs is too small or too uncertain."),
    OPEN: ("Cannot be told yet", "The later data are too few or too noisy, or there was no clear effect to follow."),
    LOSES: ("Loses after costs", "The version that can be traded lost money after costs, and that is not bad luck."),
    LAWS: ("Laws and measurements", "Not a strategy by itself: facts that strategies build on, such as volatility, impact and spread."),
}
HEAD = "| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |"


def shelf(verdict: Dict[str, str]) -> str:
    """The shelf that follows from the verdict of a study."""
    after, tradable = verdict["after_sample"], verdict["tradable"]
    if tradable == decay.TRADABLE:
        return WORKS
    if tradable == decay.LOSES:
        return LOSES
    if tradable == decay.NOT_A_STRATEGY:
        return LAWS
    return THERE if after in (decay.HOLDS, decay.POSITIVE, decay.DECAYED, decay.PRESENT) else OPEN


def page(studies: List[Study], results: Dict[str, Dict[str, Any]]) -> str:
    """All shelves; within a shelf the shortest holding times come first."""
    from paperlab.report import number, percent, with_t

    rows: Dict[str, List[tuple]] = {name: [] for name in SHELVES}
    for study in studies:
        found = results.get(study.slug)
        if found is None or found["sealed"]:
            continue
        note, main = study.design.get("summary", {}), study.effects[study.main]
        windows = found["effects"][study.main]["windows"]
        traded = found["effects"][study.traded]["windows"].get("after_sample") or {}
        kept = found["effects"][study.main].get("decay", {}).get("kept")
        fade = (found["effects"].get("fade", {}).get("windows", {}).get("after_sample") or {}).get("estimate")
        fades = note.get("fades") or (f"{percent(kept)} left" if kept is not None else f"{number(fade)}% a year" if fade is not None else "")
        after_costs = with_t(traded.get("net"))
        if after_costs and study.traded != study.main:  # another version, often with another unit
            after_costs += f" ({study.effects[study.traded]['unit']})"
        horizon = note.get("horizon", "")
        rows[shelf(found["verdict"])].append((_length(horizon), study.slug, "| " + " | ".join([
            f"[{study.design['paper'].get('short', study.slug)}](../papers/{study.slug}/README.md)", note.get("kind", ""), horizon,
            f"{number(main['published'])} ({main['unit']})", with_t(windows.get("after_sample")),
            after_costs, fades, note.get("who_pays", ""), note.get("why", "")]) + " |"))
    count = sum(len(own) for own in rows.values())
    parts = [f"**{count} strategies and laws**: " + ", ".join(f"{SHELVES[name][0].lower()} {len(own)}" for name, own in rows.items() if own) + ".", ""]
    for name, own in rows.items():
        if own:
            title, text = SHELVES[name]
            parts += [f"## {title}", "", text, "", HEAD, "| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |", *(row for *_, row in sorted(own)), ""]
    return "\n".join(parts).rstrip()


def _length(horizon: str) -> float:
    """Seconds of 'milliseconds', 'seconds', '10 minutes', 'hours to days'...: the first unit counts."""
    units = {"millisecond": 1e-3, "second": 1.0, "minute": 60.0, "hour": 3600.0, "day": 86400.0, "week": 604800.0, "month": 2.6e6, "year": 3.2e7}
    for word in horizon.lower().replace("-", " ").split():
        for unit, seconds in units.items():
            if word.startswith(unit):
                return seconds
    return 1e9


def missing(studies: List[Study]) -> List[str]:
    """Finished studies whose summary cannot fill their line."""
    out = []
    for study in studies:
        wanted = [k for k in ("note", "who_pays", "kind", "horizon", "why") if not study.design.get("summary", {}).get(k)]
        if not study.sealed and wanted:
            out.append(f"{study.slug}: study.toml, [summary]: {', '.join(wanted)} missing for the library of strategies")
    return out


def write(folder: Path, studies: List[Study], results: Dict[str, Dict[str, Any]]) -> List[str]:
    """Refresh README.md in ``folder``; its name if it changed."""
    readme = folder / "README.md"
    if not readme.exists():
        return []
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    new = f"{head}{START}\n{page(studies, results)}\n{END}{rest.split(END, 1)[1]}"
    if new == text:
        return []
    readme.write_text(new, encoding="utf-8")
    return [f"{folder.name}/README.md"]
