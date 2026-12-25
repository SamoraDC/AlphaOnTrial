import zipfile

import numpy as np
import pandas as pd

from paperlab import funding


def test_payments_belong_to_the_step_that_ends_with_them(tmp_path):
    t = [int(pd.Timestamp(x).timestamp() * 1000) for x in ("2021-01-01 00:00", "2021-01-01 08:00:00.004", "2021-01-01 16:00", "2021-01-02 00:00")]
    for name, rows, head in (("a.zip", [0, 1], False), ("b.zip", [2, 3], True)):
        with zipfile.ZipFile(tmp_path / name, "w") as archive:
            text = "calc_time,funding_interval_hours,last_funding_rate\n" if head else ""
            archive.writestr("x.csv", text + "\n".join(f"{t[i]},8,{0.0001 * 2 ** i}" for i in rows) + "\n")
    rate = funding.reduce([tmp_path / "a.zip", tmp_path / "b.zip"])["rate"]
    assert list(rate.index.hour) == [0, 8, 16, 0] and np.allclose(rate, [1e-4, 2e-4, 4e-4, 8e-4])
    days = funding.by_step(rate, pd.date_range("2021-01-01", periods=3, freq="D"))
    assert np.allclose(days, [0.0, 14e-4, 0.0])  # the payment at the very start belongs to the day before
    hours = funding.by_step(rate, pd.date_range("2021-01-01 07:00", periods=3, freq="h"))
    assert np.allclose(hours, [0.0, 2e-4, 0.0])


def test_no_payment_at_all():
    empty = funding.reduce([])["rate"]
    assert len(empty) == 0 and funding.by_step(empty, pd.date_range("2021-01-01", periods=3, freq="D")).sum() == 0
