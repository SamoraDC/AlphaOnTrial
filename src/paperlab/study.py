"""
One paper, one directory: the design (study.toml), the code (replicate.py), the results.

``replicate.py`` defines ``effects(study)``, one ``Effect`` per entry of the design, and may
define ``tables(study)``: extra tables by name, saved next to the results.

A study is sealed until its exact design is in a commit on the remote branch and ``finalize``
has recorded the opening. While sealed, ``visible`` and the shared readers cut every table at
the end of the paper's sample, only that window is estimated, and an effect that reaches
further stops the run. Any change of the design or of the code seals the study again.
"""

import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from paperlab import decay, sources, stats
from paperlab.stats import Test

ROOT = Path(__file__).resolve().parents[2]
PAPERS = ROOT / "papers"
MINIMUM_YEARS = {"before_sample": 5.0, "until_publication": 1.0, "after_publication": 1.0}
MINIMUM_OBSERVATIONS = 12  # fewer give a t-statistic with one or two degrees of freedom, which can be anything
COVERAGE = 0.9  # share of the observations for which the version after costs must exist
NOT_DESIGN = ("summary", "proof")  # tables of study.toml written after the results
PROSE = {".md", ".lean", ".pyc"}
OUTSIDE = {"results", "paper"}  # folders of a study that the program or the publisher fills
EFFECT_KEYS = {"id", "label", "unit", "published", "published_t", "where", "main", "tradable", "null"}
CORE = ("decay", "sources", "stats", "study")  # shared code behind every number; the rest counts where it is used
ENGINE_FOLDER = Path(__file__).resolve().parent
DAY = re.compile(r"\b((?:1[89]|20)\d\d-(?:0[1-9]|1[0-2])(?:-\d\d)?)\b")
YEAR = re.compile(r"(?<!\d)(?:1[89]|20)\d\d(?!\d)")
TIMED = re.compile(r"(?:year|quarter|month|week|day|date|period|from|to)s?\b", re.IGNORECASE)  # names of columns
Mask = np.ndarray


@dataclass(frozen=True)
class Effect:
    """A number of the paper as a function of the observations used."""

    id: str
    dates: pd.DatetimeIndex
    estimate: Callable[[Mask], Optional[Test]]  # in the unit of the design, positive = as published
    net: Optional[Callable[[Mask], Optional[Test]]] = None  # the same strategy after trading costs
    details: Optional[Callable[[Mask], Dict[str, float]]] = None
    series: Optional[np.ndarray] = None  # one value per date, for the search of a break


def mean_effect(id: str, returns: pd.Series, net: Optional[pd.Series] = None, scale: float = 100.0) -> Effect:
    """
    The mean of a return series, in percent, and the mean of the same strategy after costs.

    ``net`` must be the same positions with their costs. Another version of the strategy,
    for example with other weights, is an effect of its own.
    """
    returns = returns.dropna()
    held = None if net is None else net.reindex(returns.index)

    def after_costs(mask: Mask) -> Optional[Test]:
        known = held[mask].dropna()
        return stats.mean_test(known.to_numpy() * scale) if len(known) >= COVERAGE * mask.sum() else None

    values = returns.to_numpy() * scale
    return Effect(id, pd.DatetimeIndex(returns.index), lambda mask: stats.mean_test(values[mask]),
                  None if held is None else after_costs, series=values)


def period(text: str) -> Tuple[pd.Timestamp, pd.Timestamp]:
    """First and last instant of '1993', '1993-03' or '1993-03-31'."""
    span = pd.Period(text)
    return span.start_time, span.end_time


class Study:
    def __init__(self, path: Union[str, Path]):
        path = Path(path)
        self.path = path if path.exists() else PAPERS / path
        self.slug = self.path.name
        self.design = tomllib.loads((self.path / "study.toml").read_text(encoding="utf-8"))
        validate(self.design)
        windows = self.design["windows"]
        self.sample = tuple(period(windows["in_sample"][i])[i] for i in (0, 1)) if "in_sample" in windows else None
        self.development = tuple(period(windows["development"][i])[i] for i in (0, 1)) if "development" in windows else None
        self.publication = period(self.design["paper"]["published"])[1]
        self.effects = {e["id"]: e for e in self.design["effect"]}
        self.main = next(e["id"] for e in self.design["effect"] if e.get("main"))
        self.traded = next((e["id"] for e in self.design["effect"] if e.get("tradable")), self.main)

    # ---------------------------------------------------------------- the seal

    @property
    def openings(self) -> List[Dict[str, Any]]:
        """Every time later data were used; ``inherited`` ones happened before this design existed."""
        file = self.path / "results" / "openings.json"
        return json.loads(file.read_text()) if file.exists() else []

    @property
    def opening(self) -> Optional[Dict[str, Any]]:
        """The record of the last opening of this study, without the inherited ones."""
        return next((o for o in reversed(self.openings) if not o.get("inherited")), None)

    @property
    def sealed(self) -> bool:
        """False only for exactly the design and the code of the last recorded opening."""
        return self.opening is None or self.opening["design_sha256"] != self.design_sha256

    @property
    def limits(self) -> Tuple[Optional[pd.Timestamp], Optional[pd.Timestamp]]:
        """First and last instant the code may see; None is no limit."""
        if not self.sealed:
            return None, None
        return (None, self.sample[1]) if self.sample else self.development

    def visible(self, data: Any) -> Any:
        """The rows of a table indexed by date that the study may use now."""
        first, last = self.limits
        if last is None:
            return data
        return data[data.index <= last] if first is None else data[(data.index >= first) & (data.index <= last)]

    @property
    def design_sha256(self) -> str:
        """Hash of the design and of every file of code or data on disk; prose, proofs and results do not count."""
        design = tomllib.loads((self.path / "study.toml").read_text(encoding="utf-8"))
        fixed = {k: v for k, v in design.items() if k not in NOT_DESIGN}
        digest = hashlib.sha256(json.dumps(fixed, sort_keys=True).encode())
        for file in self.code_files():
            digest.update(str(file.relative_to(self.path)).encode() + file.read_bytes())
        return digest.hexdigest()

    def code_files(self) -> List[Path]:
        """All files of the study except study.toml, prose, proofs, articles and results."""
        found = [f for f in self.path.rglob("*") if not {f.relative_to(self.path).parts[0]} & OUTSIDE and "__pycache__" not in f.parts]
        links = [str(f.relative_to(self.path)) for f in found if f.is_symlink()]
        if links:
            raise ValueError(f"{self.slug}: {', '.join(links)}: git and the seal do not see what is behind a link")
        return sorted(f for f in found if f.is_file() and f.suffix not in PROSE and f != self.path / "study.toml")

    def finalize(self) -> Dict[str, Any]:
        """
        Open the later data, record it and estimate every window.

        The sample is estimated once more while everything is still sealed. Its numbers stay in
        the record and are compared when the later data have come in: a number of the sample that
        moves has looked ahead. One that was wrong before the cut in the same way does not move,
        so an empty list is no proof.
        """
        if not self.sealed:
            return self.run()
        design, commit, engine = self.design_sha256, _published(self.path), _engine_commit(self)
        before = self.run()
        if self.design_sha256 != design:
            raise RuntimeError("the design or the code changed while it ran")
        self._record({"design_commit": commit, "design_sha256": design, "engine_commit": engine,
                      "engine_sha256": engine_sha256(self), "opened": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                      "sealed": _numbers(before)})
        return self.run()

    def _record(self, opening: Dict[str, Any]) -> None:
        """Add an opening, or complete the last one when it is the same."""
        records, file = self.openings, self.path / "results" / "openings.json"
        lost = [o for o in _committed(file) if not any(o.items() <= r.items() for r in records)]
        if lost:
            raise RuntimeError(f"{file.name} lost openings that git remembers; restore it before going on")
        last = self.opening
        if last is not None and last["design_sha256"] == opening["design_sha256"]:
            records[records.index(last)] = opening
        else:
            records.append(opening)
        _write_json(file, records)

    # --------------------------------------------------------------- the windows

    def windows(self, dates: pd.DatetimeIndex) -> Dict[str, Mask]:
        """Masks of the windows that exist and may be used now."""
        if self.sample is None:
            developing = (dates >= self.development[0]) & (dates <= self.development[1])
            masks = {"development": developing, "after_sample": ~developing}
        else:
            first, last = self.sample
            masks = {
                "in_sample": (dates >= first) & (dates <= last),
                "before_sample": dates < first,
                "after_sample": dates > last,
                "until_publication": (dates > last) & (dates <= self.publication),
                "after_publication": (dates > last) & (dates > self.publication),
            }
        out = {}
        for name in (("in_sample", "development") if self.sealed else masks):
            mask = np.asarray(masks.get(name, np.zeros(len(dates), bool)))
            if mask.sum() >= MINIMUM_OBSERVATIONS and _years(dates[mask]) >= MINIMUM_YEARS.get(name, 0.0):
                out[name] = mask
        return out

    # ------------------------------------------------------------------- the run

    def module(self, name: str) -> ModuleType:
        """
        Another Python file of this study, for example the one that reduces large files.

        It is compiled anew each time: Python's own cache overlooks a change of equal length within a second.
        """
        file = self.path / f"{name}.py"
        module = ModuleType(f"{self.slug}_{name}".replace("-", "_"))
        module.__file__ = str(file)
        sys.modules[module.__name__] = module  # dataclasses and pickles look their module up here
        exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), module.__dict__)
        return module

    def run(self) -> Dict[str, Any]:
        """Estimate the windows allowed now and write results/results.json."""
        sources.forget_used()
        folder = self.path / "results"
        folder.mkdir(exist_ok=True)
        design, sealed = self.design_sha256, self.sealed
        with sources.only(*self.limits):
            code = self.module("replicate")
            effects = code.effects(self)
            self._check_effects(effects)
            tables = code.tables(self) if hasattr(code, "tables") else {}
            self._check_seal(effects, tables)
            found = {e.id: self._evaluate(e) for e in effects}
        if self.design_sha256 != design:
            raise RuntimeError("the design or the code changed while it ran")
        if self.sample and "in_sample" not in found[self.main]["windows"]:
            raise ValueError("the main effect has no estimate in the paper's sample; another market needs windows.development")
        verdict = dict(found[self.main]["verdict"])
        if not sealed:
            verdict["tradable"] = found[self.traded].pop("tradable")
            if "sealed" in self.opening and "moved" not in self.opening:
                self._record({**self.opening, "moved": _moved(self.opening["sealed"], _numbers({"effects": found}))})
        for effect in found.values():
            effect.pop("tradable", None)
        for old in folder.glob("*.csv"):  # a table of an earlier run may show other windows
            old.unlink()
        for name, table in tables.items():
            table.to_csv(folder / f"{name}.csv", index=False, float_format="%.6g")
        results = {
            "slug": self.slug, "sealed": sealed, "design_sha256": design, "engine_sha256": engine_sha256(self),
            "openings": [{k: v for k, v in o.items() if k != "sealed"} for o in self.openings],
            "verdict": verdict, "effects": found, "sources": sources.used(),
        }
        _write_json(folder / "results.json", results)
        self.last_effects = effects
        return results

    def _check_effects(self, effects: List[Effect]) -> None:
        """Stop on effects that the rules would judge wrongly without a word."""
        if [e.id for e in effects] != list(self.effects):
            raise ValueError(f"the code gives {[e.id for e in effects]}, the design lists {list(self.effects)}")
        for effect in effects:
            if effect.dates.hasnans or not effect.dates.is_monotonic_increasing:
                raise ValueError(f"{effect.id}: its dates must be known and in order")
        decides = next(e for e in effects if e.id == self.traded)
        if decides.net is None and (self.effects[self.traded].get("tradable") or any(e.net for e in effects)):
            raise ValueError(f"{decides.id} decides whether the paper can be traded but has no net; "
                             "mark the effect that has one with tradable = true")

    def _check_seal(self, effects: List[Effect], tables: Dict[str, pd.DataFrame]) -> None:
        """Stop when a sealed study reaches past the dates it may see."""
        first, last = self.limits
        if last is None:
            return

        def outside(days: Iterable[pd.Timestamp]) -> bool:
            return any(day > last or (first is not None and day < first.normalize()) for day in days)

        reached = [e.id for e in effects if len(e.dates) and outside((e.dates[0], e.dates[-1]))]
        reached += [f"the table {name}" for name, table in tables.items() if outside(_days(table))]
        if reached:
            where = f"after {last.date()}" if first is None else f"outside {first.date()} to {last.date()}"
            raise RuntimeError(f"{', '.join(reached)}: uses data {where} although the study is sealed; "
                               "pass everything that is read through study.visible")

    def _evaluate(self, effect: Effect) -> Dict[str, Any]:
        design, null = self.effects[effect.id], self.effects[effect.id].get("null", 0.0)
        masks = self.windows(effect.dates)
        tests: Dict[str, Test] = {}  # measured from the value that means no effect
        nets: Dict[str, Optional[Test]] = {}
        windows = {}
        for name, mask in masks.items():
            estimate = effect.estimate(mask)
            if estimate is None:  # the window says nothing about this effect
                continue
            tests[name] = estimate.shifted(-null)
            net = effect.net(mask) if effect.net else None
            nets[name] = None if net is None else net.shifted(-null)
            windows[name] = {
                "from": str(effect.dates[mask][0].date()), "to": str(effect.dates[mask][-1].date()),
                **_as_dict(tests[name], null), "net": None if net is None else _as_dict(nets[name], null),
                "details": effect.details(mask) if effect.details else {},
            }
        out: Dict[str, Any] = {"windows": windows, "verdict": {}}
        published, before = design.get("published"), tests.get("in_sample")
        published = None if published is None else published - null
        if published is not None:
            out["verdict"]["reproduction"] = decay.judge_reproduction(published, design.get("published_t"), before)
            out["ours_over_published"] = before.estimate / published if before else None
        elif effect.id == self.main:  # a catalogue of strategies without results
            out["verdict"]["reproduction"] = decay.NOT_TESTABLE
        if self.sealed:
            return out
        after = tests.get("after_sample")
        if after is not None and before is None:
            out["verdict"]["after_sample"] = decay.judge_elsewhere(published, after)
            if published:
                out["over_published"] = after.estimate / published
                out["over_published_interval"] = [v / published for v in after.interval()]
        elif after is not None:
            later = effect.dates[masks["after_sample"]]
            spacing = np.median(np.diff(later.to_numpy())) / np.timedelta64(1, "D") / 365.25  # a date ends the time it covers
            start, end = (decay.years_between(self.sample[1], day) for day in (later[0], later[-1]))
            out["decay"] = decay.compare(before, after, max(start - spacing, 0.0), end)
            out["verdict"]["after_sample"] = decay.judge_after(before, after)
            out["break"] = self._break(effect)
        few = after is None or masks["after_sample"].sum() < decay.MINIMUM_OBSERVATIONS  # dates, also for a panel
        if few:
            out["verdict"]["after_sample"] = decay.TOO_FEW
        net = nets.get("after_sample")
        out["tradable"] = (decay.NOT_A_STRATEGY if effect.net is None else decay.TOO_FEW if few else
                           decay.NOT_TESTED if net is None else decay.judge_tradable(net))
        return out

    def _break(self, effect: Effect) -> Optional[Dict[str, Any]]:
        """The single most likely change of the mean since the start of the sample."""
        if effect.series is None:
            return None
        used = np.asarray(effect.dates >= self.sample[0])
        found = stats.break_test(effect.series[used])
        if found is None:
            return None
        dates = effect.dates[used]
        return {"date": str(dates[found.position].date()), "before": found.before, "after": found.after,
                "statistic": found.statistic, "p": found.p, "searched": [str(dates[k].date()) for k in found.searched]}


def validate(design: Dict[str, Any]) -> None:
    """Fail early on a design that the rest of the code cannot use."""
    paper, windows, effects = design["paper"], design["windows"], design["effect"]
    missing = [k for k in ("title", "authors", "year", "journal", "doi", "published", "topic") if k not in paper]
    problems = [f"paper.{k} is missing" for k in missing]
    if ("in_sample" in windows) == ("development" in windows):
        problems.append("windows needs in_sample, or development when the paper's data are not public")
    if sum(bool(e.get("main")) for e in effects) != 1:
        problems.append("exactly one effect must be the main one")
    if sum(bool(e.get("tradable")) for e in effects) > 1:
        problems.append("at most one effect can be the tradable one")
    if len({e["id"] for e in effects}) != len(effects):
        problems.append("effect ids must differ")
    for effect in effects:
        problems += [f"effect.{k} is missing" for k in ("id", "label", "unit") if k not in effect]
        problems += [f"{effect.get('id')}: unknown key {k}" for k in sorted(set(effect) - EFFECT_KEYS)]
        if effect.get("published", math.inf) <= effect.get("null", 0.0):
            problems.append(f"{effect['id']}: state the effect so that the published number is above 'no effect'")
        if effect.get("main") and "published" not in effect and "no_result" not in paper:
            problems.append("the main effect needs the published number, or the paper a line no_result that says why there is none")
        if "published" in effect and "where" not in effect:
            problems.append(f"{effect['id']}: say where in the paper the number is")
    if problems:
        raise ValueError("; ".join(problems))


def engine_files(study: Study) -> List[Path]:
    """The shared code behind the numbers of a study: the core, the modules that its code reaches, and what these start."""
    own = [f for f in study.code_files() if f.suffix == ".py"]
    names = sorted({*CORE, *sources.reached(own, ENGINE_FOLDER)})
    return [file for name in names for file in (ENGINE_FOLDER / f"{name}.py", ENGINE_FOLDER / f"{name}.rs") if file.exists()]


def engine_sha256(study: Study) -> str:
    """Hash of the shared code that produces the numbers of a study, without its comments."""
    digest = hashlib.sha256()
    for file in engine_files(study):
        digest.update(sources.meaning(file) if file.suffix == ".py" else file.read_bytes())
    return digest.hexdigest()


def _days(table: pd.DataFrame) -> Iterator[pd.Timestamp]:
    """Dates that a table shows: in its index, as 1995-01 or 1995-01-31 in a text, as a year in a column named for time."""
    if isinstance(table.index, (pd.DatetimeIndex, pd.PeriodIndex)):
        yield from (table.index.to_timestamp() if isinstance(table.index, pd.PeriodIndex) else table.index)
    for column in table.columns:
        timed = TIMED.match(str(column))
        cells = table[column].dropna()
        for text in [str(column), *(cells.astype(str) if timed or not pd.api.types.is_numeric_dtype(cells) else ())]:
            yield from (period(day)[0] for day in DAY.findall(text))
            if timed:
                yield from (period(year)[0] for year in YEAR.findall(text))


def _numbers(results: Dict[str, Any]) -> Dict[str, Any]:
    """What must not move when the later data are opened: every number of the sample or the development window."""
    kept = ("n", "estimate", "std_error", "net", "details")
    return _tidy({effect: {name: {k: window[k] for k in kept} for name, window in found["windows"].items()
                           if name in ("in_sample", "development")} for effect, found in results["effects"].items()})


def _moved(before: Any, after: Any, place: str = "") -> List[str]:
    """Numbers that changed, each with its place."""
    if isinstance(before, dict) or isinstance(after, dict):
        before, after = before or {}, after or {}
        return [line for key in [*before, *(k for k in after if k not in before)]
                for line in _moved(before.get(key), after.get(key), f"{place} {key}".strip())]
    if before == after or (isinstance(before, float) and isinstance(after, (int, float)) and math.isclose(before, after, rel_tol=1e-5)):
        return []
    return [f"{place}: {before} while sealed, {after} when open"]


def _committed(file: Path) -> List[Dict[str, Any]]:
    """The openings of this study in the last version of the file that git has."""
    name = str(file.relative_to(ROOT))
    commit = _git("log", "-1", "--format=%H", "--diff-filter=AM", "--", name)
    return [o for o in json.loads(_git("show", f"{commit}:{name}")) if not o.get("inherited")] if commit else []


def _published(folder: Path) -> str:
    """The last commit that touched the design or the code of a study; an error unless all of it is on the remote."""
    top = str(folder.relative_to(ROOT))
    names = [top, *(f":(exclude){top}/{name}" for name in sorted(OUTSIDE)), f":(exclude,glob){top}/**/__pycache__/**",
             *(f":(exclude,glob){top}/**/*{suffix}" for suffix in sorted(PROSE))]
    if _git("status", "--porcelain", "--untracked-files=all", "--ignored", "--", *names):
        raise RuntimeError("commit the design and all of its code before opening the later data")
    return _pushed(names)


def _engine_commit(study: Study) -> str:
    """The last commit of the shared code that the study uses; an error unless all of it is on the remote."""
    files = [str(file.relative_to(ROOT)) for file in engine_files(study)]
    if _git("status", "--porcelain", "--", *files):
        raise RuntimeError("commit the shared code in src/paperlab before opening the later data")
    return _pushed(files)


def _pushed(names: List[str]) -> str:
    commit = _git("log", "-1", "--format=%H", "--", *names)
    if not commit or not _git("branch", "-r", "--contains", commit):
        raise RuntimeError("push the design and the shared code before opening the later data")
    return commit


def _git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def _years(dates: pd.DatetimeIndex) -> float:
    """Calendar months from the first to the last date, both included, in years."""
    first, last = dates[0], dates[-1]
    return ((last.year - first.year) * 12 + last.month - first.month + 1) / 12.0


def _as_dict(test: Test, null: float) -> Dict[str, Any]:
    """The estimate in its own unit; t, and whether the interval excludes it, against 'no effect'."""
    low, high = test.interval()
    return {"estimate": test.estimate + null, "std_error": test.std_error, "t": test.t, "n": test.n,
            "freedom": test.freedom, "interval": [low + null, high + null], "clear": bool(low > 0 or high < 0)}


def _tidy(value: Any) -> Any:
    """Plain JSON values; floats to six significant digits so that reruns compare equal."""
    if isinstance(value, dict):
        return {k: _tidy(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_tidy(v) for v in value]
    if isinstance(value, (float, np.floating)):
        if math.isnan(value):
            return None
        return ("infinite" if value > 0 else "-infinite") if math.isinf(value) else float(f"{value:.6g}")
    return value.item() if isinstance(value, np.generic) else value


def _write_json(file: Path, content: Any) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    partial = file.with_name(f"{file.name}.{os.getpid()}")
    partial.write_text(json.dumps(_tidy(content), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(partial, file)
