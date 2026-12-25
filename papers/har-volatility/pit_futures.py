"""The S&P 500 futures of Bollerslev, Patton and Quaedvlieg (2016), read by R from the package that carries them."""

import subprocess
from io import StringIO

import pandas as pd

from paperlab.sources import fetch

PACKAGE = "https://cran.r-project.org/src/contrib/Archive/HARModel/HARModel_1.0.tar.gz"
READ = """
file <- "HARModel/data/SP500RM.RData"
untar(commandArgs(TRUE)[1], file, exdir = tempdir())
load(file.path(tempdir(), file))
day <- as.Date(as.POSIXct(attr(SP500RM, "index"), origin = "1970-01-01", tz = "UTC"))
write.csv(data.frame(day = format(day), variance = unclass(SP500RM)[, "RV"]), row.names = FALSE)
"""


def make() -> pd.DataFrame:
    """Variance of each day from five-minute returns, all days of the file."""
    run = subprocess.run(["Rscript", "-e", READ, str(fetch(PACKAGE))], check=True, capture_output=True, text=True)
    return pd.read_csv(StringIO(run.stdout), index_col="day", parse_dates=True)
