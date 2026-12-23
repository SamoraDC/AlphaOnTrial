"""
Build the research panels from public sources and record where they came from.

    python -m src.research.build --download   # fetch missing raw files, then build
    python -m src.research.build --refresh    # fetch everything again, then build
    python -m src.research.build              # rebuild from files already fetched

Raw files and panels stay out of git (the providers' licences do not allow
redistribution). ``data/research/manifest.json`` is committed: it stores the URL,
size and SHA-256 of every raw file and of every panel, so a result can be tied to
the exact data that produced it.
"""

import argparse
import hashlib
import io
import json
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

import pandas as pd

from src.research import sources

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "research"
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}_CSV.zip"
YAHOO_URL = (
    "https://query2.finance.yahoo.com/v8/finance/chart/{ticker}"
    "?period1=0&period2={end}&interval=1d&events=div%2Csplits"
)
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3"
# Yahoo rejects the default client name; the other sources require it.
YAHOO_HEADERS = {"User-Agent": "Mozilla/5.0 (research data download)"}

# output column -> (file, weighting, column in the file)
MONTHLY_SERIES: Dict[str, tuple] = {
    "mkt_rf": ("F-F_Research_Data_Factors", "value", "Mkt-RF"),
    "smb": ("F-F_Research_Data_Factors", "value", "SMB"),
    "hml": ("F-F_Research_Data_Factors", "value", "HML"),
    "rf": ("F-F_Research_Data_Factors", "value", "RF"),
    "rmw": ("F-F_Research_Data_5_Factors_2x3", "value", "RMW"),
    "cma": ("F-F_Research_Data_5_Factors_2x3", "value", "CMA"),
    "mom": ("F-F_Momentum_Factor", "value", "Mom"),
    "low_idio_vol_vw": ("Portfolios_Formed_on_RESVAR", "value", "Lo 20"),
    "high_idio_vol_vw": ("Portfolios_Formed_on_RESVAR", "value", "Hi 20"),
}
for _name, _file, _column in (
    ("winners", "10_Portfolios_Prior_12_2", "Hi PRIOR"),
    ("losers", "10_Portfolios_Prior_12_2", "Lo PRIOR"),
    ("last_month_winners", "10_Portfolios_Prior_1_0", "Hi PRIOR"),
    ("last_month_losers", "10_Portfolios_Prior_1_0", "Lo PRIOR"),
    ("long_term_winners", "10_Portfolios_Prior_60_13", "Hi PRIOR"),
    ("long_term_losers", "10_Portfolios_Prior_60_13", "Lo PRIOR"),
    ("high_ep", "Portfolios_Formed_on_E-P", "Hi 20"),
    ("low_ep", "Portfolios_Formed_on_E-P", "Lo 20"),
):
    MONTHLY_SERIES[f"{_name}_ew"] = (_file, "equal", _column)
    MONTHLY_SERIES[f"{_name}_vw"] = (_file, "value", _column)
INDUSTRY_FILE = "17_Industry_Portfolios"
DAILY_FACTORS = "F-F_Research_Data_Factors_daily"

ETFS: Dict[str, List[str]] = {
    "equity": ["SPY", "IWM", "EFA", "EEM", "VNQ"],
    "bonds": ["IEF", "TLT", "LQD", "TIP", "HYG"],
    "commodities": ["GLD", "SLV", "USO", "DBC", "DBA", "DBB", "UNG"],
    "currencies": ["FXE", "FXB", "FXY", "FXA", "FXC", "FXF"],
    "sectors": ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"],
    "countries": [
        "EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL",
        "EWM", "EWN", "EWO", "EWP", "EWQ", "EWS", "EWU", "EWW",
    ],
    "styles": ["IWD", "IWF", "IWB", "PRF"],
}


def french_files() -> List[str]:
    names = {spec[0] for spec in MONTHLY_SERIES.values()}
    return sorted(names | {INDUSTRY_FILE, DAILY_FACTORS})


def raw_urls(end: pd.Timestamp) -> Dict[str, str]:
    """Raw file name -> URL."""
    stamp = int((end + pd.Timedelta(days=1)).timestamp())
    urls = {f"{name}.zip": FRENCH_URL.format(name=name) for name in french_files()}
    urls.update({f"{t}.json": YAHOO_URL.format(ticker=t, end=stamp) for group in ETFS.values() for t in group})
    urls["DTB3.csv"] = FRED_URL
    return urls


def _fetch(name: str, url: str, folder: Path) -> None:
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers=YAHOO_HEADERS if "yahoo" in url else {})
            with urllib.request.urlopen(request, timeout=60) as response:
                body = response.read()
            partial = folder / f"{name}.part"
            partial.write_bytes(body)
            partial.replace(folder / name)  # a killed run never leaves a truncated file
            return
        except OSError as error:
            if attempt == 3:
                raise RuntimeError(f"Could not download {name}: {error}") from error
            time.sleep(2.0 * 2**attempt)


def download(urls: Dict[str, str], folder: Path, refresh: bool = False, workers: int = 4) -> None:
    """Fetch the files that are missing, or all of them with ``refresh``."""
    folder.mkdir(parents=True, exist_ok=True)
    wanted = {n: u for n, u in urls.items() if refresh or not (folder / n).exists()}
    with ThreadPoolExecutor(workers) as pool:
        for future in [pool.submit(_fetch, n, u, folder) for n, u in wanted.items()]:
            future.result()


def _french_text(folder: Path, name: str) -> str:
    with zipfile.ZipFile(io.BytesIO((folder / f"{name}.zip").read_bytes())) as archive:
        return archive.read(archive.namelist()[0]).decode("latin-1")


def build_french(folder: Path) -> Dict[str, pd.DataFrame]:
    cache: Dict[tuple, pd.DataFrame] = {}
    monthly = {}
    for column, (name, weighting, source) in MONTHLY_SERIES.items():
        if (name, weighting) not in cache:
            cache[name, weighting] = sources.french_table(_french_text(folder, name), weighting)
        monthly[column] = cache[name, weighting][source]
    daily = sources.french_table(_french_text(folder, DAILY_FACTORS))
    return {
        "monthly": pd.DataFrame(monthly),
        "industries_monthly": sources.french_table(_french_text(folder, INDUSTRY_FILE)),
        "market_daily": daily.rename(columns={"Mkt-RF": "mkt_rf", "RF": "rf"})[["mkt_rf", "rf"]],
    }


def build_etfs(folder: Path, end: pd.Timestamp) -> tuple:
    """ETF panels on the sessions of SPY up to ``end``, plus a quality report per ticker."""
    parsed = {
        t: sources.parse_yahoo_chart(json.loads((folder / f"{t}.json").read_text()))
        for group in ETFS.values()
        for t in group
    }
    sessions = parsed["SPY"].index
    if end not in sessions:
        raise ValueError(f"{end.date()} is not a session in the data of SPY")
    sessions = sessions[sessions <= end]
    panels = {k: {} for k in ("overnight", "intraday", "volume")}
    quality = {}
    for ticker, frame in parsed.items():
        frame = frame[frame.index <= end]
        if frame.index[-1] != end:
            # Every fund in the protocol still trades, so this file is out of date.
            raise ValueError(f"{ticker} ends on {frame.index[-1].date()}; run with --refresh")
        aligned = sources.align_to_sessions(frame, sessions)
        for key, store in panels.items():
            store[ticker] = aligned[key]
        live = aligned.dropna()
        moves = live[["overnight", "intraday"]].abs()
        quality[ticker] = {
            "first": str(live.index[0].date()),
            "last": str(frame.index[-1].date()),
            "sessions": len(live),
            "missing_sessions": aligned.attrs["missing_sessions"],
            "bad_opens": frame.attrs["bad_opens"],
            "zero_volume": int((live["volume"] == 0).sum()),
            "moves_over_20pct": int((moves > 0.20).any(axis=1).sum()),
        }
    bills = sources.bill_returns(sources.parse_fred((folder / "DTB3.csv").read_text()), sessions)
    out = {f"etf_{key}": pd.DataFrame(store) for key, store in panels.items()}
    out["bills_daily"] = bills.to_frame("rf")
    return out, quality


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(data_dir: Path, end: pd.Timestamp, fetch: bool = False, refresh: bool = False) -> Dict:
    raw, panels_dir = data_dir / "raw", data_dir / "panels"
    urls = raw_urls(end)
    if fetch or refresh:
        download(urls, raw, refresh)
    missing = [name for name in urls if not (raw / name).exists()]
    if missing:
        raise FileNotFoundError(f"Missing raw files {missing[:5]}; run with --download")

    panels = build_french(raw)
    etfs, quality = build_etfs(raw, end)
    panels.update(etfs)
    panels_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "built_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "etf_end": str(end.date()),
        "raw": {
            name: {"url": url.split("?")[0], "bytes": (raw / name).stat().st_size, "sha256": _sha256(raw / name)}
            for name, url in sorted(urls.items())
        },
        "panels": {},
        "etf_quality": quality,
    }
    for name, frame in panels.items():
        path = panels_dir / f"{name}.csv"
        frame.to_csv(path, index_label="date", date_format="%Y-%m-%d", float_format="%.17g")
        manifest["panels"][name] = {
            "rows": len(frame), "columns": frame.shape[1],
            "first": str(frame.index[0].date()), "last": str(frame.index[-1].date()),
            "sha256": _sha256(path),
        }
    (data_dir / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--download", action="store_true", help="fetch missing raw files first")
    parser.add_argument("--refresh", action="store_true", help="fetch every raw file again")
    parser.add_argument("--end", default="2026-11-30", help="last ETF session to keep")
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()
    manifest = build(args.data_dir, pd.Timestamp(args.end), args.download, args.refresh)
    for name, info in manifest["panels"].items():
        print(f"{name:20} {info['rows']:6} rows x {info['columns']:3}  {info['first']} to {info['last']}")


if __name__ == "__main__":
    main()
