"""
Shared code of all studies.

Programs here run several processes side by side. One thread of linear algebra in each is much faster than several that compete for the same
processors, and the numbers do not depend on how many there are. This must be set before numpy starts.
"""

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
