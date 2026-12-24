"""
One paper, one directory: the design (study.toml), the code (replicate.py), the results.

``replicate.py`` defines ``effects(study)``, one ``Effect`` per entry of the design, and may
define ``tables(study)``: extra tables by name, saved next to the results.

A study starts sealed: ``visible`` cuts every table at the end of the paper's sample and
only that window is estimated. ``finalize`` opens the later data, and only after the
design is in a commit on the remote branch. Every opening is recorded.
"""

import hashlib
import importlib.util
import json
import math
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
NOT_DESIGN = ("summary", "proof")  # tables of study.toml written after the results
Mask = np.ndarray


@dataclass(frozen=True)
class Effect:
    """A number of the paper as a function of the observations used."""

    id: str
    dates: pd.DatetimeIndex
    estimate: Callable[[Mask], Optional[Test]]  # in the unit of the design, positive = as published
    net: Optional[Callable[[Mask], Test]] = None  # the same after trading costs
    details: Optional[Callable[[Mask], Dict[str, float]]] = None
    series: Optional[np.ndarray] = None  # one value per date, for the search of a break


def mean_effect(id: str, returns: pd.Series, net: Optional[pd.Series] = None, scale: float = 100.0) -> Effect:
    """The mean of a return series, in percent, and the mean of its version after costs."""
    returns = returns.dropna()
    held = None if net is None else net.reindex(returns.index)

    def after_costs(mask: Mask) -> Test:
        return stats.mean_test(held[mask].dropna().to_numpy() * scale)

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

    # ---------------------------------------------------------------- the seal

    @property
    def openings(self) -> List[Dict[str, str]]:
        file = self.path / "results" / "openings.json"
        return json.loads(file.read_text()) if file.exists() else []

    @property
    def sealed(self) -> bool:
        return not self.openings

    @property
    def cutoff(self) -> Optional[pd.Timestamp]:
        """Last instant the code may see, None once the study is open."""
        return (self.sample or self.development)[1] if self.sealed else None

    def visible(self, data: Any) -> Any:
        """The rows of a table indexed by date that the study may use now."""
        return data if self.cutoff is None else data[data.index <= self.cutoff]

    @cached_property
    def design_sha256(self) -> str:
        """Hash of the design and of the code; prose, proofs and results do not count."""
        fixed = {k: v for k, v in self.design.items() if k not in NOT_DESIGN}
        digest = hashlib.sha256(json.dumps(fixed, sort_keys=True).encode())
        for file in self.code_files():
            digest.update(file.name.encode() + file.read_bytes())
        return digest.hexdigest()

    def code_files(self) -> List[Path]:
        skipped = {".md", ".lean", ".toml", ".pdf", ".pyc"}
        return sorted(f for f in self.path.iterdir() if f.is_file() and f.suffix not in skipped)

    def finalize(self) -> Dict[str, Any]:
        """Open the later data, record it and estimate every window."""
        openings = self.openings
        if not openings or openings[-1]["design_sha256"] != self.design_sha256:
            commit = _published_commit([self.path / "study.toml", *self.code_files()])
            openings.append({"design_commit": commit, "design_sha256": self.design_sha256,
                             "opened": datetime.now(timezone.utc).strftime("%Y-%m-%d")})
            _write_json(self.path / "results" / "openings.json", openings)
        return self.run()

    # --------------------------------------------------------------- the windows

    def windows(self, dates: pd.DatetimeIndex) -> Dict[str, Mask]:
        """Masks of the windows that exist and may be used now."""
        if self.sample is None:
            open_masks = {"development": (dates >= self.development[0]) & (dates <= self.development[1])}
            later = dates > self.development[1]
            open_masks["after_sample"] = np.asarray(later) & np.asarray(~open_masks["development"])
        else:
            first, last = self.sample
            open_masks = {
                "in_sample": (dates >= first) & (dates <= last),
                "before_sample": dates < first,
                "after_sample": dates > last,
                "until_publication": (dates > last) & (dates <= self.publication),
                "after_publication": (dates > last) & (dates > self.publication),
            }
        names = ["in_sample", "development"] if self.sealed else list(open_masks)
        out = {}
        for name in names:
            mask = np.asarray(open_masks.get(name, np.zeros(len(dates), bool)))
            if mask.any() and _years(dates[mask]) >= MINIMUM_YEARS.get(name, 0.0):
                out[name] = mask
        return out

    # ------------------------------------------------------------------- the run

    def load_code(self) -> ModuleType:
        spec = importlib.util.spec_from_file_location(f"replicate_{self.slug}", self.path / "replicate.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def run(self) -> Dict[str, Any]:
        """Estimate the windows allowed now and write results/results.json."""
        sources.forget_used()
        (self.path / "results").mkdir(exist_ok=True)
        code = self.load_code()
        effects = code.effects(self)
        if [e.id for e in effects] != list(self.effects):
            raise ValueError(f"the code gives {[e.id for e in effects]}, the design lists {list(self.effects)}")
        results = {
            "slug": self.slug, "sealed": self.sealed, "design_sha256": self.design_sha256, "openings": self.openings,
            "effects": {e.id: self._evaluate(e) for e in effects},
        }
        for name, table in (code.tables(self) if hasattr(code, "tables") else {}).items():
            table.to_csv(self.path / "results" / f"{name}.csv", index=False, float_format="%.6g")
        results["sources"] = sources.used()
        main = results["effects"][self.main]
        results["verdict"] = main["verdict"]
        _write_json(self.path / "results" / "results.json", results)
        self.last_effects = effects
        return results

    def _evaluate(self, effect: Effect) -> Dict[str, Any]:
        design = self.effects[effect.id]
        tests, windows = {}, {}
        for name, mask in self.windows(effect.dates).items():
            estimate = effect.estimate(mask)
            if estimate is None:  # the window says nothing about this effect
                continue
            tests[name] = estimate
            net = effect.net(mask) if effect.net else None
            windows[name] = {
                "from": str(effect.dates[mask][0].date()), "to": str(effect.dates[mask][-1].date()),
                **_as_dict(tests[name]), "net": None if net is None else _as_dict(net),
                "details": effect.details(mask) if effect.details else {},
            }
            tests[name + "_net"] = net
        out = {"windows": windows, "verdict": {}}
        published, in_sample = design.get("published"), tests.get("in_sample")
        if published is not None:
            out["verdict"]["reproduction"] = decay.judge_reproduction(published, design.get("published_t"), in_sample)
            out["ours_over_published"] = in_sample.estimate / published if in_sample else None
        after = tests.get("after_sample")
        before = in_sample or _published_test(design)
        if after is not None and before is not None:
            start = self.sample[1] if self.sample else self.publication
            years = decay.years_between(start, effect.dates[self.windows(effect.dates)["after_sample"]][-1])
            out["decay"] = decay.compare(before, after, years)
            out["verdict"]["after_sample"] = decay.judge_after(before, after)
            out["verdict"]["tradable"] = decay.judge_tradable(tests["after_sample_net"])
            out["break"] = self._break(effect)
        return out

    def _break(self, effect: Effect) -> Optional[Dict[str, Any]]:
        """The single most likely change of the mean since the start of the sample."""
        if effect.series is None or self.sample is None:
            return None
        used = np.asarray(effect.dates >= self.sample[0])
        if used.sum() < 60:
            return None
        found = stats.break_test(effect.series[used])
        return {"date": str(effect.dates[used][found.position].date()), "before": found.before, "after": found.after,
                "statistic": found.statistic, "p": found.p}


def validate(design: Dict[str, Any]) -> None:
    """Fail early on a design that the rest of the code cannot use."""
    paper, windows, effects = design["paper"], design["windows"], design["effect"]
    missing = [k for k in ("title", "authors", "year", "journal", "doi", "published", "topic") if k not in paper]
    problems = [f"paper.{k} is missing" for k in missing]
    if ("in_sample" in windows) == ("development" in windows):
        problems.append("windows needs in_sample, or development when the paper's data are not public")
    if sum(bool(e.get("main")) for e in effects) != 1:
        problems.append("exactly one effect must be the main one")
    if len({e["id"] for e in effects}) != len(effects):
        problems.append("effect ids must differ")
    for effect in effects:
        problems += [f"effect.{k} is missing" for k in ("id", "label", "unit") if k not in effect]
        if effect.get("published", 1) <= 0:
            problems.append(f"{effect['id']}: state the effect so that the published number is positive")
        if effect.get("main") and "published" not in effect:
            problems.append("the main effect needs the published number")
        if "published" in effect and "where" not in effect:
            problems.append(f"{effect['id']}: say where in the paper the number is")
    if problems:
        raise ValueError("; ".join(problems))


def _published_test(design: Dict[str, Any]) -> Optional[Test]:
    """The published number as a benchmark when the paper's own data cannot be had."""
    value, t = design.get("published"), design.get("published_t")
    return None if value is None else stats.make_test(value, value / t if t else 0.0, 0)


def _published_commit(files: List[Path]) -> str:
    names = [str(f) for f in files]
    if _git("status", "--porcelain", "--", *names):
        raise RuntimeError("commit the design before opening the later data")
    commit = _git("log", "-1", "--format=%H", "--", *names)
    if not _git("branch", "-r", "--contains", commit):
        raise RuntimeError("push the design before opening the later data")
    return commit


def _git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def _years(dates: pd.DatetimeIndex) -> float:
    return (dates[-1] - dates[0]).days / 365.25 + 1.0 / 12.0


def _as_dict(test: Test) -> Dict[str, Any]:
    return {**test._asdict(), "interval": list(test.interval())}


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
