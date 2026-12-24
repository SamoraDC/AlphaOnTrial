"""
Sidecar files recording how a saved price file was produced.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Union


def _sidecar(data_path: Union[str, Path]) -> Path:
    path = Path(data_path)
    return path.with_name(path.name + ".meta.json")


def write_price_metadata(
    data_path: Union[str, Path], adjustment: str, **extra: Any
) -> Path:
    """
    Record the corporate-action adjustment of a saved price file.

    Back-adjusted ("all") prices give correct returns, but their historical
    levels change after every later split or dividend, so the retrieval time is
    recorded as well.
    """
    record = {
        "adjustment": adjustment,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        **{key: str(value) for key, value in extra.items()},
    }
    target = _sidecar(data_path)
    target.write_text(json.dumps(record, indent=2))
    return target


def read_price_metadata(data_path: Union[str, Path]) -> Optional[Dict[str, Any]]:
    """Return the record for a price file, or None if it has none."""
    target = _sidecar(data_path)
    return json.loads(target.read_text()) if target.exists() else None
