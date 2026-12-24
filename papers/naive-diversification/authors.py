"""
The authors' own MATLAB program, run in Octave by ``portfolios.m``, and the data files it comes with.

The archive is fetched when needed and never kept with the study. Every portfolio of the study is made here.
"""

import hashlib
import io
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from typing import Dict, NamedTuple

import pandas as pd

from paperlab import sources

FOLDER = Path(__file__).resolve().parent


class DataSet(NamedTuple):
    program: str  # its name in the authors' program
    file: str  # the file that the program reads


DATA_SETS = {  # in the order of Table 3
    "S&P sectors": DataSet("SPSectors", "SPSectors.txt"),
    "Industry": DataSet("INDUSTRY", "Industry.txt"),
    "International": DataSet("INTERNATIONAL", "international.txt"),
    "MKT/SMB/HML": DataSet("PASTOR", "F-F_Research_Data_Factors.txt"),
    "FF-1-factor": DataSet("WANG_1FACTOR", "25_Portfolios_5x5_1Factor.txt"),
    "FF-4-factor": DataSet("WANG_4FACTOR", "25_Portfolios_5x5_MOM.txt"),
}

# What the program needs to run in Octave and to stop at the benchmark case: 120 months, risk aversion 1, one month held.
PATCHES = [
    (r'if (windowType|dataset)=="(\w+)"', r"if strcmp(\1, '\2')"),
    (r"gamma_values = \[[^]]*\];", "gamma_values = 1;"),
    (r"WindowLengthMonthly = \[60, 120\];", "WindowLengthMonthly = 120;"),
    (r"find\(a\(:,1\)==19630728\)", "1"),  # the files written here begin with the first month to be used
    (r"if nSimul==0(\s+holdPeriod= 12;)", r"if false\1"),
]


def archive(study) -> zipfile.ZipFile:
    """The authors' code and data; another file than the one that was read is not run."""
    known = study.design["authors_code"]
    content = sources.fetch(known["url"]).read_bytes()
    if hashlib.sha256(content).hexdigest() != known["sha256"]:
        raise ValueError("the authors' archive has changed: read the new one before running it")
    return zipfile.ZipFile(io.BytesIO(content))


def patched(code: str, file: str) -> str:
    if file == "dgu_static.m":
        for old, new in PATCHES:
            code, times = re.subn(old, new, code)
            if not times:
                raise ValueError(f"nothing to replace in {file}: {old}")
    return code


def run_program(study, tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Every rule in every data set, one row per month after the first 120; columns 'data set|kind|rule'."""
    files, window = archive(study), study.design["method"]["window_months"]
    with tempfile.TemporaryDirectory() as folder:
        place = Path(folder)
        for name in files.namelist():
            if re.fullmatch(r"DGU_Replication_Code_and_Data/\w+\.m", name):
                code = patched(files.read(name).decode("latin-1"), Path(name).name)
                (place / Path(name).name).write_text(code, encoding="latin-1")
        (place / "Data").mkdir()
        for name, table in tables.items():
            dated = table.set_axis(table.index.strftime("%Y%m28"))
            dated.to_csv(place / "Data" / DATA_SETS[name].file, sep="\t", index_label="%Date", float_format="%.17g")
        run = subprocess.run(["octave-cli", "--norc", "--quiet", str(FOLDER / "portfolios.m"),
                              *(DATA_SETS[name].program for name in tables)], cwd=place, capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(f"the authors' program failed: {run.stderr[-2000:]}")
        found = {name: pd.read_csv(place / f"{DATA_SETS[name].program}.csv").set_index(table.index[window:])
                 for name, table in tables.items()}
    return pd.concat([frame.add_prefix(f"{name}|") for name, frame in found.items()], axis=1).sort_index().rename_axis("month")


def portfolios(study, tables: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """The result of the program, kept in data/reduced/ under a name that changes with its data and its code."""
    parts = [(FOLDER / "portfolios.m").read_bytes(), study.design["authors_code"]["sha256"].encode(), repr(PATCHES).encode()]
    parts += [name.encode() + table.to_csv().encode() for name, table in tables.items()]
    key = hashlib.sha256(b"".join(parts)).hexdigest()[:16]
    return sources.cached(f"naive-diversification-{key}", lambda: run_program(study, tables))
