#!/usr/bin/env python3
"""Fail if a tracked file holds what looks like an Alpaca credential or a private key.

Only the file, line number and kind are printed, never the matched text.
Usage: secret_scan.py [git pathspec ...]   (default: every tracked file)
"""

import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    # Paper (PK), live (AK) and broker (CK) key ids. A digit is required, so that
    # PKXXXXXXXXXXXXXXXXXX and ordinary words do not match.
    "Alpaca key id": re.compile(rb"\b(?:PK|AK|CK)(?=[A-Z0-9]*[0-9])[A-Z0-9]{16,24}\b"),
    # 40 to 44 mixed-case letters and digits assigned to a name that says "secret".
    "Alpaca secret": re.compile(
        rb"(?i:secret[_-]?key|api[_-]?secret(?:[_-]?key)?)[\"']?\s*[:=]\s*[\"']?"
        rb"(?=[A-Za-z0-9/+]*[a-z])(?=[A-Za-z0-9/+]*[A-Z])(?=[A-Za-z0-9/+]*[0-9])"
        rb"[A-Za-z0-9/+]{40,44}(?![A-Za-z0-9/+])"
    ),
    # A header followed by key material, on the next line or after a literal \n.
    # The header alone (in a document or a search pattern) is not a key.
    "private key block": re.compile(
        rb"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----"
        rb"(?:\s|\\[rn]|[A-Za-z-]+: [^\r\n\\]*){0,12}[A-Za-z0-9+/]{32,}"
    ),
}
# Made-up key ids in the documentation and tests count upwards or are filled with X.
PLACEHOLDER = re.compile(rb"ABCDE|12345|XXXX")


def main(pathspecs: list[str]) -> int:
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", *pathspecs], check=True, capture_output=True
    ).stdout
    paths = [Path(name.decode()) for name in listed.split(b"\0") if name]
    found = 0
    for path in paths:
        if path.is_symlink() or not path.is_file():
            continue
        content = path.read_bytes()
        for kind, pattern in PATTERNS.items():
            for match in pattern.finditer(content):
                if kind == "Alpaca key id" and PLACEHOLDER.search(match.group()):
                    continue
                number = content.count(b"\n", 0, match.start()) + 1
                print(f"{path}:{number}: looks like {kind}")
                found += 1
    print(f"scanned {len(paths)} tracked files, {found} finding(s)")
    return 1 if found or not paths else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
