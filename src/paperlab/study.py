"""
One paper, one directory: the design (study.toml), the code (replicate.py), the results.

``replicate.py`` defines ``effects(study)``, one ``Effect`` per entry of the design, and may
define ``tables(study)``: extra tables by name, saved next to the results.

A study is sealed until its exact design is in a commit on the remote branch and ``finalize``
has recorded the opening. While sealed, ``visible`` cuts every table at the end of the paper's
sample, only that window is estimated, and an effect that reaches further stops the run. Any
change of the design or of the code seals the study again.
"""

import hashlib
import importlib.util
import json
import math
import re
import subprocess
import tomllib
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import cached_property
from pathlib import Path
from types import ModuleType
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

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
OUTSIDE = {"results", "paper", "__pycache__"}
EFFECT_KEYS = {"id", "label", "unit", "published", "published_t", "where", "main", "tradable", "null"}
ENGINE = ("stats", "decay", "panel", "sorts", "study", "sources", "library", "crypto")
DAY = re.compile(r"\b((?:1[89]|20)\d\d-(?:0[1-9]|1[0-2])(?:-\d\d)?)\b")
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
    def sealed(self) -> bool:
        """False only for exactly the design and the code of the last recorded opening."""
        own = [o for o in self.openings if not o.get("inherited")]
        return not own or own[-1]["design_sha256"] != self.design_sha256

    @property
    def cutoff(self) -> Optional[pd.Timestamp]:
        """Last instant the code may see, None once the study is open."""
        return (self.sample or self.development)[1] if self.sealed else None

    def visible(self, data: Any) -> Any:
        """The rows of a table indexed by date that the study may use now."""
        if self.cutoff is None:
            return data
        rows = data.index <= self.cutoff
        return data[rows if self.sample else rows & (data.index >= self.development[0])]

    @cached_property
    def design_sha256(self) -> str:
        """Hash of the design and of every file of code or data; prose, proofs and results do not count."""
        fixed = {k: v for k, v in self.design.items() if k not in NOT_DESIGN}
        digest = hashlib.sha256(json.dumps(fixed, sort_keys=True).encode())
        for file in self.code_files():
            digest.update(str(file.relative_to(self.path)).encode() + file.read_bytes())
        return digest.hexdigest()

    def code_files(self) -> List[Path]:
        """All files of the study except study.toml, prose, proofs, articles and results."""
        return sorted(f for f in self.path.rglob("*") if f.is_file() and f.suffix not in PROSE
                      and f != self.path / "study.toml" and not OUTSIDE & set(f.relative_to(self.path).parts[:-1]))

    def finalize(self) -> Dict[str, Any]:
        """
        Open the later data, record it and estimate every window.

        The sample is estimated once more while everything is still sealed. If its numbers
        move when the later data come in, the results say so: that is how look-ahead shows.
        """
        if self.sealed:
            commit = _published_commit([self.path / "study.toml", *self.code_files()])
            before = self.run()
            record = {"design_commit": commit, "design_sha256": self.design_sha256, "engine_sha256": engine_sha256(),
                      "opened": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
            _write_json(self.path / "results" / "openings.json", [*self.openings, record])
            after = self.run()
            after["moved_when_opened"] = _moved(before, after)
            _write_json(self.path / "results" / "results.json", after)
            return after
        file = self.path / "results" / "results.json"
        moved = json.loads(file.read_text()).get("moved_when_opened", []) if file.exists() else []
        after = {**self.run(), "moved_when_opened": moved}
        _write_json(file, after)
        return after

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
        """Another Python file of this study, for example the one that reduces large files."""
        spec = importlib.util.spec_from_file_location(f"{self.slug}_{name}".replace("-", "_"), self.path / f"{name}.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def run(self) -> Dict[str, Any]:
        """Estimate the windows allowed now and write results/results.json."""
        sources.forget_used()
        (self.path / "results").mkdir(exist_ok=True)
        code = self.module("replicate")
        effects = code.effects(self)
        if [e.id for e in effects] != list(self.effects):
            raise ValueError(f"the code gives {[e.id for e in effects]}, the design lists {list(self.effects)}")
        tables = code.tables(self) if hasattr(code, "tables") else {}
        self._check_seal(effects, tables)
        found = {e.id: self._evaluate(e) for e in effects}
        verdict = dict(found[self.main]["verdict"])
        if not self.sealed:
            verdict["tradable"] = found[self.traded].pop("tradable")
        for effect in found.values():
            effect.pop("tradable", None)
        for old in (self.path / "results").glob("*.csv"):  # a table of an earlier run may show other windows
            old.unlink()
        for name, table in tables.items():
            table.to_csv(self.path / "results" / f"{name}.csv", index=False, float_format="%.6g")
        results = {
            "slug": self.slug, "sealed": self.sealed, "design_sha256": self.design_sha256, "engine_sha256": engine_sha256(),
            "openings": self.openings, "verdict": verdict, "effects": found, "sources": sources.used(),
        }
        _write_json(self.path / "results" / "results.json", results)
        self.last_effects = effects
        return results

    def _check_seal(self, effects: List[Effect], tables: Dict[str, pd.DataFrame]) -> None:
        """Stop when a sealed study reaches past the date it may see."""
        if self.cutoff is None:
            return
        late = [e.id for e in effects if len(e.dates) and e.dates.max() > self.cutoff]
        for name, table in tables.items():
            days = (day for column in table.columns if not pd.api.types.is_numeric_dtype(table[column])
                    for text in table[column].dropna().astype(str) for day in DAY.findall(text))
            if any(period(day)[0] > self.cutoff for day in days):
                late.append(f"the table {name}")
        if late:
            raise RuntimeError(f"{', '.join(late)}: uses data after {self.cutoff.date()} although the study is sealed; "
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
        if self.sealed:
            return out
        after = tests.get("after_sample")
        if after is None:
            out["verdict"]["after_sample"] = decay.TOO_FEW
        elif before is None:
            out["verdict"]["after_sample"] = decay.judge_elsewhere(published, after)
            out["over_published"] = after.estimate / published if published else None
        else:
            later = effect.dates[masks["after_sample"]]
            start, end = (decay.years_between(self.sample[1], day) for day in (later[0], later[-1]))
            out["decay"] = decay.compare(before, after, start, end)
            out["verdict"]["after_sample"] = decay.judge_after(before, after)
            out["break"] = self._break(effect)
        if effect.net is None:
            out["tradable"] = decay.NOT_A_STRATEGY
        else:
            net = nets.get("after_sample")
            out["tradable"] = decay.NOT_TESTED if net is None else decay.judge_tradable(net)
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
        if effect.get("main") and "published" not in effect:
            problems.append("the main effect needs the published number")
        if "published" in effect and "where" not in effect:
            problems.append(f"{effect['id']}: say where in the paper the number is")
    if problems:
        raise ValueError("; ".join(problems))


def engine_sha256() -> str:
    """Hash of the shared code that produces numbers."""
    digest = hashlib.sha256()
    for name in ENGINE:
        digest.update((Path(__file__).parent / f"{name}.py").read_bytes())
    return digest.hexdigest()


def _moved(before: Dict[str, Any], after: Dict[str, Any]) -> List[str]:
    """Numbers of the sample that changed when the later data were opened."""
    out = []
    for name, effect in before["effects"].items():
        for window, old in effect["windows"].items():
            new = after["effects"][name]["windows"].get(window)
            for key in ("n", "estimate", "std_error"):
                if new is None or not math.isclose(old[key], new[key], rel_tol=1e-6, abs_tol=1e-12):
                    out.append(f"{name}, {window}, {key}: {old[key]} while sealed, {new and new[key]} when open")
                    break
    return out


def _published_commit(files: List[Path]) -> str:
    names = [str(f) for f in files]
    if _git("status", "--porcelain", "--untracked-files=all", "--ignored", "--", *names):
        raise RuntimeError("commit the design and all of its code before opening the later data")
    commit = _git("log", "-1", "--format=%H", "--", *names)
    if not _git("branch", "-r", "--contains", commit):
        raise RuntimeError("push the design before opening the later data")
    return commit


def _git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def _years(dates: pd.DatetimeIndex) -> float:
    return (dates[-1] - dates[0]).days / 365.25 + 1.0 / 12.0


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
    file.write_text(json.dumps(_tidy(content), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
