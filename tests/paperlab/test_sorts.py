import numpy as np
import pandas as pd
import pytest

from paperlab.sorts import sides


def test_the_two_sides_add_up_to_the_spread():
    table = pd.DataFrame({"Low": [0.01, 0.02, np.nan], "Middle": [0.02, 0.02, 0.0], "High": [0.06, 0.05, 0.1]})
    found = sides(table, "High", "Low")
    assert list(found.spread) == pytest.approx([0.05, 0.03]) and len(found.spread) == 2
    assert list(found.long_side) == pytest.approx([0.03, 0.02])
    assert list(found.long_side + found.short_side) == pytest.approx(list(found.spread))
