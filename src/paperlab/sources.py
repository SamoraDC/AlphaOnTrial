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
from typing import Dict, List, Optional
from urllib.parse import unquote, urlsplit

import requests

CACHE = Path(__file__).resolve().parents[2] / "data" / "raw"
AGENT = "Mozilla/5.0 (compatible; paperlab-research/1.0)"
# FRED only answers its command-line clients.
AGENTS = {"fred.stlouisfed.org": "curl/8.5.0"}
_used: Dict[str, Dict[str, object]] = {}


def fetch(url: str, refresh: bool = False, headers: Optional[Dict[str, str]] = None, timeout: float = 120.0) -> Path:
    """Path of the local copy of ``url``, downloaded the first time."""
    file = CACHE / urlsplit(url).netloc / _file_name(url)
    note = file.with_name(file.name + ".json")
    if refresh or not (file.exists() and note.exists()):
        file.parent.mkdir(parents=True, exist_ok=True)
        digest, size = _download(url, file, headers or {}, timeout)
        record = {"url": url, "sha256": digest, "bytes": size,
                  "retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
        _replace(note, json.dumps(record).encode())
    _used[url] = json.loads(note.read_text())
    return file


def used() -> List[Dict[str, object]]:
    return [_used[url] for url in sorted(_used)]


def forget_used() -> None:
    _used.clear()


def _file_name(url: str) -> str:
    """A readable name, made unique by the hash of the whole address."""
    parts = urlsplit(url)
    readable = re.sub(r"[^A-Za-z0-9._-]+", "_", unquote(parts.path.rsplit("/", 1)[-1] or "index"))[-80:]
    return f"{hashlib.sha256(url.encode()).hexdigest()[:10]}-{readable}"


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
