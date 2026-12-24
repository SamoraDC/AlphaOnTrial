"""
Keep pytest out of this folder.

Several ``test_*.py`` files here are manual scripts that contact the broker, so
they must never be collected by a bare ``pytest`` run. Set RUN_EXTERNAL_TESTS=1
to collect them on purpose.
"""

import os

if os.environ.get("RUN_EXTERNAL_TESTS") != "1":
    collect_ignore_glob = ["*", "load_testing/*"]
