"""
A study of all futures reads tens of thousands of monthly files. In its results they stand as one line per kind.

The line has the number of files and one hash over the hashes of all of them, so that a single other file changes it. Which
contract differs can be found with catalogue/shared_tables.csv, which has a hash for the candles and the funding of each.
"""

import hashlib
from typing import Dict

from paperlab import sources

FEW = 50  # so many files of a kind may stand one by one


def shorten() -> None:
    """Put the monthly files that were read so far together; call it at the end of ``tables`` of a study."""
    kinds: Dict[str, Dict[str, dict]] = {}
    for url, record in sources._used.items():
        kind = url.split("/")
        if "monthly" in kind and "files" not in record:  # .../data/futures/um/monthly/klines/BTCUSDT/5m/BTCUSDT-5m-2020-01.zip
            kinds.setdefault("/".join(kind[: kind.index("monthly") + 2]) + "/", {})[url] = record
    for address, own in kinds.items():
        if len(own) > FEW:
            digest = hashlib.sha256("".join(f"{url} {own[url]['sha256']}\n" for url in sorted(own)).encode()).hexdigest()
            for url in own:
                del sources._used[url]
            sources._used[address] = {"url": address, "files": len(own), "sha256": digest, "bytes": sum(int(r["bytes"]) for r in own.values()),
                                      "retrieved": max(str(r["retrieved"]) for r in own.values())}
