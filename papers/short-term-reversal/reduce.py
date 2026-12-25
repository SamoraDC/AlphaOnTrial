"""Keep the ten reversal portfolios out of a file of 250 MB with the daily portfolios of every signal."""

import pandas as pd

from paperlab.library import OPENAP
from paperlab.sources import fetch

DAILY = "DailyPortfolios/Predictor.parquet"


def daily_tenths() -> pd.DataFrame:
    """Daily returns; stocks are bought in equal parts at the end of a month and left alone until the end of the next."""
    rows = pd.read_parquet(fetch(OPENAP.format(path=DAILY)), filters=[("signalname", "==", "STreversal")])
    table = rows[rows["port"] != "LS"].pivot(index="date", columns="port", values="ret") / 100.0
    return table.set_axis(pd.to_datetime(table.index), axis=0)
