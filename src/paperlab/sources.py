"""
Downloads, kept once in data/raw/ (outside git) with the hash of what was received.

``used`` lists every file a study read, so that its results can be tied to exact data. ``only``
limits the shared readers to the days that a sealed study may see.
"""

import ast
import functools
import hashlib
import json
import os
import re
import tempfile
import time
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PurePath
from types import FunctionType, ModuleType
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Tuple
from urllib.parse import unquote, urlsplit

import numpy as np
import pandas as pd
import requests

CACHE = Path(__file__).resolve().parents[2] / "data" / "raw"
AGENT = "Mozilla/5.0 (compatible; paperlab-research/1.0)"
# FRED turns away names that look like a browser.
AGENTS = {"fred.stlouisfed.org": requests.utils.default_user_agent()}
_used: Dict[str, Dict[str, object]] = {}
_limits: Tuple[Optional[pd.Timestamp], Optional[pd.Timestamp]] = (None, None)


# ------------------------------------------------ what a sealed study may see


@contextmanager
def only(first: Optional[pd.Timestamp], last: Optional[pd.Timestamp]) -> Iterator[None]:
    """Inside this block the shared readers give nothing before ``first`` or after ``last``; None is no limit."""
    global _limits
    outside, _limits = _limits, (first, last)
    try:
        yield
    finally:
        _limits = outside


def cut(table: Any) -> Any:
    """The rows inside the limits, by the index or by a column ``date``; what has no dates passes."""
    if _limits == (None, None):
        return table
    if isinstance(table, list):  # (title, frame) pairs of a file with several tables
        return [(title, cut(frame)) for title, frame in table]
    if isinstance(table.index, pd.PeriodIndex):
        days = table.index.end_time
    elif isinstance(table.index, pd.DatetimeIndex):
        days = table.index
    elif isinstance(table, pd.DataFrame) and "date" in table:
        days = pd.DatetimeIndex(pd.to_datetime(table["date"]))
    else:
        return table
    first, last = _limits
    keep = np.ones(len(table), bool)
    keep &= True if first is None else np.asarray(days >= first)
    keep &= True if last is None else np.asarray(days <= last)
    return table[keep]


def limited(reader: Callable) -> Callable:
    """Marks a shared reader: a mean or a quantile taken before ``study.visible`` cannot see later data either."""

    @functools.wraps(reader)
    def inside(*arguments: Any, **named: Any) -> Any:
        return cut(reader(*arguments, **named))

    return inside


def check_day(day: str) -> None:
    """Stop when a sealed study asks for the file of a day that it may not see."""
    first, last = _limits
    stamp = pd.Timestamp(day)
    if (first is not None and stamp < first.normalize()) or (last is not None and stamp > last):
        raise RuntimeError(f"the study is sealed and may not read {day}")


# ------------------------------------------------------------------- the files


def fetch(url: str, refresh: bool = False, headers: Optional[Dict[str, str]] = None, timeout: float = 120.0) -> Path:
    """Path of the local copy of ``url``, downloaded the first time."""
    file = _file(url)
    note = file.with_name(file.name + ".json")
    if refresh or not (file.exists() and note.exists()):
        file.parent.mkdir(parents=True, exist_ok=True)
        note.unlink(missing_ok=True)  # a run killed in between must not leave the hash of an older file
        digest, size = _download(url, file, headers or {}, timeout)
        record = {"url": url, "sha256": digest, "bytes": size,
                  "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
        _replace(note, json.dumps(record).encode())
    _used[url] = json.loads(note.read_text())
    return file


def cached(name: str, make: Callable[[], pd.DataFrame], keep_raw: bool = True) -> pd.DataFrame:
    """
    A reduced table kept in data/reduced/, so that large files are read once.

    The files that ``make`` reads stay on record as sources. ``keep_raw=False`` deletes them
    afterwards. The table is made again when a value that ``make`` holds changes, or the code of
    the file that defines it, or that of a shared module that the file uses.
    Helpers must be in the same file, and a loop variable at module level is not noticed.

    ``make`` sees whole files, also in a sealed study, because the table is kept for later. It
    may only reduce them row by row or day by day: a mean over all days would look ahead.
    """
    file = _reduced(name, make)
    note = file.with_suffix(".json")
    if not (file.exists() and note.exists()):
        file.parent.mkdir(parents=True, exist_ok=True)
        outside = dict(_used)
        _used.clear()
        try:
            with only(None, None):
                frame, records = make(), used()
        finally:
            _used.clear()
            _used.update(outside)
        partial = file.with_name(f"{file.name}.{os.getpid()}")
        frame.to_parquet(partial, compression="zstd", compression_level=3)
        os.replace(partial, file)
        _replace(note, json.dumps(records).encode())
        if not keep_raw:
            for record in records:
                _file(record["url"]).unlink(missing_ok=True)
    for record in json.loads(note.read_text()):
        _used[record["url"]] = record
    return cut(pd.read_parquet(file))


def kept(name: str, make: Callable[[], pd.DataFrame]) -> bool:
    """Whether ``cached`` can answer without making the table."""
    file = _reduced(name, make)
    return file.exists() and file.with_suffix(".json").exists()


def origin(name: str, make: Callable[[], pd.DataFrame]) -> List[Dict[str, object]]:
    """Address and hash of the files from which a kept table was made."""
    return json.loads(_reduced(name, make).with_suffix(".json").read_text())


def _reduced(name: str, make: Callable[[], pd.DataFrame]) -> Path:
    return CACHE.parent / "reduced" / f"{name}-{_fingerprint(make)}.parquet"


def _fingerprint(make: Callable[[], pd.DataFrame]) -> str:
    """Changes with the code of ``make`` and with everything it holds."""
    maker = make if isinstance(make, FunctionType) else make.__func__
    held = [c.cell_contents for c in maker.__closure__ or ()]
    held += [maker.__defaults__, maker.__kwdefaults__, getattr(make, "__self__", None)]
    file = Path(maker.__code__.co_filename)
    digest = hashlib.sha256("|".join([str(file.parent.name), maker.__qualname__, *map(_plain, held)]).encode())
    digest.update(meaning(file) if file.exists() else maker.__code__.co_code)
    for name in ("library", "crypto"):
        if any(getattr(v, "__name__", "") == f"paperlab.{name}" if isinstance(v, ModuleType)
               else getattr(v, "__module__", "") == f"paperlab.{name}" for v in maker.__globals__.values()):
            digest.update(meaning(Path(__file__).with_name(f"{name}.py")))
    if file.exists():
        for name in [name for name in reached([file]) if name not in ("library", "crypto", "sources", "study", "decay")]:
            digest.update(meaning(Path(__file__).with_name(f"{name}.py")))
    return digest.hexdigest()[:12]


def reached(files: Iterable[Path], folder: Path = Path(__file__).resolve().parent) -> List[str]:
    """Names of the shared modules that these Python files use, directly or through another shared module, sorted."""
    names: List[str] = []
    waiting = list(files)
    while waiting:
        for name in _imported(waiting.pop()):
            if name not in names and (folder / f"{name}.py").exists():
                names.append(name)
                waiting.append(folder / f"{name}.py")
    return sorted(names)


def _once_per_version(read: Callable[[Path], Any]) -> Callable[[Path], Any]:
    """Remembers what was read from a file until it changes: a study asks for the same few files thousands of times."""
    known = functools.lru_cache(maxsize=512)(lambda file, changed, size: read(file))

    @functools.wraps(read)
    def remembered(file: Path) -> Any:
        state = file.stat()
        return known(file, state.st_mtime_ns, state.st_size)

    return remembered


@_once_per_version
def _imported(file: Path) -> Tuple[str, ...]:
    names: List[str] = []
    for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module == "paperlab":
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and (node.module or "").startswith("paperlab."):
            names.append(node.module.split(".")[1])
        elif isinstance(node, ast.Import):
            names += [alias.name.split(".")[1] for alias in node.names if alias.name.startswith("paperlab.")]
    return tuple(names)


def _plain(value: object) -> str:
    """Text that is the same in every run and differs whenever the value does."""
    if hasattr(value, "slug"):  # a study: its design without the texts written after the results
        return value.slug + _plain({k: v for k, v in value.design.items() if k not in ("summary", "proof")})
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(map(_plain, value)) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{_plain(k)}:{_plain(v)}" for k, v in value.items()) + "}"
    if isinstance(value, (str, int, float, type(None), date, timedelta, pd.Period, np.generic, PurePath, range)):
        return repr(value)
    if isinstance(value, pd.Index):
        return _plain(value.to_frame())
    if isinstance(value, (pd.DataFrame, pd.Series)):
        return value.to_csv()
    if isinstance(value, np.ndarray):
        return f"{value.dtype}{value.shape}{hashlib.sha256(value.tobytes()).hexdigest()}"
    if isinstance(value, FunctionType):
        return _fingerprint(value)
    raise TypeError(f"cached cannot tell two values of type {type(value).__name__} apart; pass a number, a text or a date")


@_once_per_version
def meaning(file: Path) -> bytes:
    """A Python file without docstrings, comment lines and blank lines: the part that can change a number."""
    text = file.read_text(encoding="utf-8")
    lines = text.splitlines()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and ast.get_docstring(node) is not None:
            for k in range(node.body[0].lineno - 1, node.body[0].end_lineno):
                lines[k] = ""
    return "\n".join(line.rstrip() for line in lines if line.strip() and not line.lstrip().startswith("#")).encode()


def used() -> List[Dict[str, object]]:
    return [_used[url] for url in sorted(_used)]


def forget_used() -> None:
    _used.clear()


def forget_file(url: str) -> None:
    """Drop the copy of a file that turned out to be something else, such as an error page."""
    file = _file(url)
    file.unlink(missing_ok=True)
    file.with_name(file.name + ".json").unlink(missing_ok=True)
    _used.pop(url, None)


def _file(url: str) -> Path:
    """Where the copy lives: a readable name, made unique by the hash of the whole address."""
    parts = urlsplit(url)
    readable = re.sub(r"[^A-Za-z0-9._-]+", "_", unquote(parts.path.rsplit("/", 1)[-1] or "index"))[-80:]
    return CACHE / parts.netloc / f"{hashlib.sha256(url.encode()).hexdigest()[:10]}-{readable}"


def _download(url: str, file: Path, headers: Dict[str, str], timeout: float) -> tuple:
    agent = AGENTS.get(urlsplit(url).netloc, AGENT)
    for attempt in range(4):
        try:
            with requests.get(url, headers={"User-Agent": agent, **headers}, timeout=timeout, stream=True) as response:
                if response.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                    raise requests.ConnectionError(f"status {response.status_code}")
                response.raise_for_status()
                digest, size = hashlib.sha256(), 0
                handle, partial = tempfile.mkstemp(dir=file.parent)
                with os.fdopen(handle, "wb") as out:
                    for block in response.iter_content(1 << 20):
                        out.write(block)
                        digest.update(block)
                        size += len(block)
            os.replace(partial, file)  # a killed run never leaves a truncated file
            return digest.hexdigest(), size
        except (requests.ConnectionError, requests.Timeout, requests.exceptions.ChunkedEncodingError):
            if attempt == 3:
                raise
            time.sleep(2.0 * 2**attempt)
    raise AssertionError("unreachable")


def _replace(file: Path, content: bytes) -> None:
    handle, partial = tempfile.mkstemp(dir=file.parent)
    with os.fdopen(handle, "wb") as out:
        out.write(content)
    os.replace(partial, file)
