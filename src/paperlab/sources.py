"""
Downloads, kept once in data/raw/ (outside git) with the hash of what was received.

``used`` lists every file a study read, so that its results can be tied to exact data.
"""

import hashlib
import json
import os
import re
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional
from urllib.parse import unquote, urlsplit

import pandas as pd
import requests

CACHE = Path(__file__).resolve().parents[2] / "data" / "raw"
AGENT = "Mozilla/5.0 (compatible; paperlab-research/1.0)"
# FRED turns away names that look like a browser.
AGENTS = {"fred.stlouisfed.org": requests.utils.default_user_agent()}
_used: Dict[str, Dict[str, object]] = {}


def fetch(url: str, refresh: bool = False, headers: Optional[Dict[str, str]] = None, timeout: float = 120.0) -> Path:
    """Path of the local copy of ``url``, downloaded the first time."""
    file = _file(url)
    note = file.with_name(file.name + ".json")
    if refresh or not (file.exists() and note.exists()):
        file.parent.mkdir(parents=True, exist_ok=True)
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
    afterwards. The table is made again when the file that defines ``make``, or a value that
    ``make`` holds, changes. Reduce whole files here and cut them with ``study.visible`` afterwards:
    a table that was cut inside ``make`` would still be cut when the study is open.
    """
    file = CACHE.parent / "reduced" / f"{name}-{_fingerprint(make)}.parquet"
    note = file.with_suffix(".json")
    if not (file.exists() and note.exists()):
        file.parent.mkdir(parents=True, exist_ok=True)
        outside = dict(_used)
        _used.clear()
        frame, records = make(), used()
        _used.clear()
        _used.update(outside)
        partial = file.with_name(f"{file.name}.{os.getpid()}")
        frame.to_parquet(partial)
        os.replace(partial, file)
        _replace(note, json.dumps(records).encode())
        if not keep_raw:
            for record in records:
                _file(record["url"]).unlink(missing_ok=True)
    for record in json.loads(note.read_text()):
        _used[record["url"]] = record
    return pd.read_parquet(file)


def _fingerprint(make: Callable[[], pd.DataFrame]) -> str:
    """Changes with the module that defines ``make`` and with the plain values it holds."""
    held = [_plain(c.cell_contents) for c in make.__closure__ or ()] + [_plain(v) for v in make.__defaults__ or ()]
    code = Path(make.__code__.co_filename)
    digest = hashlib.sha256("|".join([str(code.parent.name), *held]).encode())
    digest.update(code.read_bytes() if code.exists() else make.__code__.co_code)
    return digest.hexdigest()[:12]


def _plain(value: object) -> str:
    """Text that is the same in every run; objects count by their type."""
    if isinstance(value, (str, int, float, bool, tuple, list, dict, type(None), pd.Timestamp, pd.Period)):
        return repr(value)
    return str(getattr(value, "slug", type(value).__name__))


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
