"""
The same work for many contracts and days, on several processors.

The helpers are copies of the running program (fork), so that they know the study and what it may see while it is sealed.
Where the system has no such copies (Windows), or for a few items, the work is done one after the other: the result is the same.
"""

import multiprocessing
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from paperlab import sources

_work: Optional[Callable[[Any], Any]] = None


def each(work: Callable[[Any], Any], items: Sequence[Any], processes: int = 3) -> List[Any]:
    """``work(item)`` for every item, in order. The files that the helpers read stay on record as sources."""
    global _work
    items = list(items)
    if processes < 2 or len(items) < 4 or "fork" not in multiprocessing.get_all_start_methods():
        return [work(item) for item in items]
    outside, _work = _work, work
    try:
        with multiprocessing.get_context("fork").Pool(processes) as pool:
            done = pool.map(_one, items, chunksize=1)
    finally:
        _work = outside
    for _, used in done:
        for record in used:
            sources._used[str(record["url"])] = record
    return [result for result, _ in done]


def _one(item: Any) -> Tuple[Any, List[Dict[str, object]]]:
    sources.forget_used()
    result = _work(item)
    return result, sources.used()
