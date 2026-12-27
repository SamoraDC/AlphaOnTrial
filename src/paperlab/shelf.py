"""
The library of strategies: every finished study on the shelf where its results put it, not where anybody would like it.

The shelf follows from the verdicts of the program. The kind of the strategy, how long it holds a position and one sentence on
why it worked or failed come from the [summary] table of study.toml: ``kind``, ``horizon``, ``who_pays`` and ``why``; ``fades``
only where the share that is left would mislead. A second page says in plain words what is proved about each of them.
"""

from pathlib import Path
from typing import Any, Dict, List

from paperlab import decay, stats
from paperlab.study import Study

START, END = "<!-- shelves: written by `python -m paperlab report`, do not edit -->", "<!-- /shelves -->"
PROVED, PROVED_END = "<!-- proofs: written by `python -m paperlab report`, do not edit -->", "<!-- /proofs -->"
WORKS, THERE, OPEN, LOSES, LAWS = "works", "there", "open", "loses", "laws"
SHELVES = {
    WORKS: ("Works after costs", "The version that can be traded earned something after costs, after the sample."),
    THERE: ("There before costs, no profit shown after them", "The effect is still visible in later data. What is left after costs is too small or too uncertain."),
    OPEN: ("Cannot be told yet", "The later data are too few or too noisy, or there was no clear effect to follow."),
    LOSES: ("Loses after costs", "The version that can be traded lost money after costs: the whole 95% interval of its later result is below zero."),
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


def together(studies: List[Study], results: Dict[str, Dict[str, Any]]) -> str:
    """What is left when all strategies are tested at once: with many of them a few look good by luck (Holm's correction, 5%)."""
    from paperlab.report import name_of

    names, tests = [], []
    for study in studies:
        found = results.get(study.slug)
        net = found and not found["sealed"] and (found["effects"][study.traded]["windows"].get("after_sample") or {}).get("net")
        if net and shelf(found["verdict"]) != LAWS:
            names.append(name_of(study.slug, study.design["paper"]))
            tests.append(stats.make_test(net["estimate"], net["std_error"], net["n"], net.get("freedom") or stats.ALWAYS))
    if not tests:
        return ""
    left = [(name, test.estimate) for name, test, p in zip(names, tests, stats.holm([stats.p_two_sided(test) for test in tests])) if p < 0.05]
    said = [f"{len(own) or 'none'} still {what}{'' if len(own) > 1 else 's'}{more}" + (f" ({'; '.join(own)})" if own else "")
            for what, more, own in (("earn", " something", [n for n, e in left if e > 0]), ("lose", "", [n for n, e in left if e < 0]))]
    return (f"**Counted together.** {len(tests)} of them were traded in a simulation and judged after costs. If none of these earned or lost anything, luck alone would still put "
            f"{0.025 * len(tests):.1f} on the shelf of those that work. After a correction for {len(tests)} tests at once, {' and '.join(said)}.")


def by_kind(studies: List[Study], results: Dict[str, Dict[str, Any]]) -> List[str]:
    """One line per kind of strategy: how many of its studies found something later, and how many of those that trade earned or lost."""
    count: Dict[str, List[int]] = {}
    for study in studies:
        found = results.get(study.slug)
        if found is None or found["sealed"] or shelf(found["verdict"]) == LAWS:
            continue
        main, traded = (found["effects"][id]["windows"].get("after_sample") or {} for id in (study.main, study.traded))
        net = traded.get("net") or {}
        own = count.setdefault(study.design.get("summary", {}).get("kind", "other"), [0, 0, 0, 0])
        for k, yes in enumerate((True, main.get("clear") and main["estimate"] > study.effects[study.main].get("null", 0.0),
                                 net.get("clear") and net["estimate"] > 0, net.get("clear") and net["estimate"] < 0)):
            own[k] += bool(yes)
    head = ["| Kind of strategy | Studies | There later, before costs | Earns after costs | Loses after costs |", "| --- | ---: | ---: | ---: | ---: |"]
    return head + [f"| {kind} | " + " | ".join(map(str, own)) + " |" for kind, own in sorted(count.items(), key=lambda x: (-x[1][0], x[0]))] if count else []


def page(studies: List[Study], results: Dict[str, Dict[str, Any]]) -> str:
    """All shelves; within a shelf the shortest holding times come first."""
    from paperlab.report import name_of, number, unit, with_t

    rows: Dict[str, List[tuple]] = {name: [] for name in SHELVES}
    for study in studies:
        found = results.get(study.slug)
        if found is None or found["sealed"]:
            continue
        note, main = study.design.get("summary", {}), study.effects[study.main]
        windows = found["effects"][study.main]["windows"]
        traded = found["effects"][study.traded]["windows"].get("after_sample") or {}
        after_costs = with_t(traded.get("net"))
        if after_costs and study.traded != study.main:  # another version, often with another unit
            after_costs += f" ({unit(study.slug, study.effects[study.traded])})"
        horizon = note.get("horizon", "")
        rows[shelf(found["verdict"])].append((_length(horizon), study.slug, "| " + " | ".join([
            f"[{name_of(study.slug, study.design['paper'])}](../papers/{study.slug}/README.md)", note.get("kind", ""), horizon,
            f"{number(main.get('published'))} ({unit(study.slug, main)})", with_t(windows.get("after_sample")),
            after_costs, _fades(study, found), note.get("who_pays", ""), note.get("why") or ("*The report is being written.*" if in_work(study) else "")]) + " |"))
    count = sum(len(own) for own in rows.values())
    parts = [f"**{count} strategies and laws**: " + ", ".join(f"{SHELVES[name][0].lower()} {len(own)}" for name, own in rows.items() if own) + ".", ""]
    joint = together(studies, results)
    parts += [joint, "", *by_kind(studies, results), "", "*Counted only where the 95% interval of the study excludes zero.*", ""] if joint else []
    for name, own in rows.items():
        if own:
            title, text = SHELVES[name]
            parts += [f"## {title}", "", text, "", HEAD, "| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |", *(row for *_, row in sorted(own)), ""]
    return "\n".join(parts).rstrip()


def theorems(studies: List[Study]) -> str:
    """What is proved about each study: the argument of its paper, and what decided the outcome."""
    from paperlab.report import name_of

    parts, count = [], 0
    for study in studies:
        proof = study.design.get("proof")
        if not proof:
            continue
        parts += [f"## {name_of(study.slug, study.design['paper'])}", ""]
        for title, own in (("The argument of the paper", proof), ("What decided the outcome", proof.get("outcome"))):
            if own:
                link = f"[`{own['module']}.lean`](../papers/{study.slug}/{own['module']}.lean)"
                parts += [f"**{title}**, {link}, in the words of [the report](../papers/{study.slug}/README.md#what-lean-proves):", "",
                          *(f"- {text} (`{name.rsplit('.', 1)[-1]}`)" for name, text in zip(own["theorems"], own["says"])), ""]
                count += len(own["theorems"])
            elif study.sealed:
                parts += [f"**{title}**: the later data are still sealed.", ""]
    return "\n".join([f"**{count} theorems** about {sum('proof' in s.design for s in studies)} papers.", "", *parts]).rstrip()


def _fades(study: Study, found: Dict[str, Any]) -> str:
    """What is left of an effect: the words of the study, the effect that these words name, or the share that the program measured."""
    from paperlab.report import number, percent

    said, effects = study.design.get("summary", {}).get("fades", ""), found["effects"]
    if said and said not in effects:
        return said
    kept, named = effects[study.main].get("decay", {}).get("kept"), said or "fade"
    if kept is not None and not said:
        return f"{percent(kept)} left"
    fade = (effects.get(named, {}).get("windows", {}).get("after_sample") or {}).get("estimate")
    return "" if fade is None else f"{number(fade)} {study.effects[named]['unit']}"


def _length(horizon: str) -> float:
    """Seconds of 'milliseconds', 'seconds', '10 minutes', 'hours to days'...: the first unit counts."""
    units = {"millisecond": 1e-3, "second": 1.0, "minute": 60.0, "hour": 3600.0, "day": 86400.0, "week": 604800.0, "month": 2.6e6, "year": 3.2e7}
    for word in horizon.lower().replace("-", " ").split():
        for unit, seconds in units.items():
            if word.startswith(unit):
                return seconds
    return 1e9


def in_work(study: Study) -> bool:
    """The later data are open and their numbers public, while the report is still being written: its README says so."""
    file = study.path / "README.md"
    return not study.sealed and file.exists() and "TODO after opening" in file.read_text(encoding="utf-8")


def missing(studies: List[Study]) -> List[str]:
    """Finished studies whose summary cannot fill their line."""
    out = []
    for study in studies:
        if in_work(study):
            continue
        wanted = [k for k in ("note", "who_pays", "kind", "horizon", "why") if not study.design.get("summary", {}).get(k)]
        if not study.sealed and wanted:
            out.append(f"{study.slug}: study.toml, [summary]: {', '.join(wanted)} missing for the library of strategies")
        if not study.sealed and "outcome" not in study.design.get("proof", {}):
            out.append(f"{study.slug}: study.toml, [proof.outcome] missing: why did it work or fail?")
    return out


def write(folder: Path, studies: List[Study], results: Dict[str, Dict[str, Any]], save: bool = True) -> List[str]:
    """Refresh the pages in ``folder``; the names of those that changed. Without ``save`` they stay as they are."""
    changed = []
    for name, start, end, block in (("README.md", START, END, lambda: page(studies, results)),
                                    ("PROOFS.md", PROVED, PROVED_END, lambda: theorems(studies))):
        file = folder / name
        if file.exists():
            text = file.read_text(encoding="utf-8")
            head, rest = text.split(start, 1)
            new = f"{head}{start}\n{block()}\n{end}{rest.split(end, 1)[1]}"
            if new != text:
                changed.append(f"{folder.name}/{name}")
                if save:
                    file.write_text(new, encoding="utf-8")
    return changed
