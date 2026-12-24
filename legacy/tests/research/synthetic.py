"""
A complete project folder with invented returns.

The final commands can be tested here from end to end, verdicts included, without
touching or revealing a real out-of-sample result. Some effects are built into the
returns, so that both outcomes of every verdict occur.
"""

import hashlib
import json
import shutil
import subprocess
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd

from src.research import build
from src.research.strategies import scheduled_sessions

ROOT = Path(__file__).resolve().parents[2]
FIRST_SESSION = "2003-01-02"
LAST_SESSION = "2026-11-30"  # etf_end in the protocol
LAST_MONTH = "2026-10-31"  # french_end in the protocol
LATE = {"HYG": 900, "FXE": 1200, "UNG": 1500}  # sessions before the first return


def protocol() -> dict:
    return tomllib.loads((ROOT / "config" / "research" / "protocol.toml").read_text())


def monthly_returns(rng: np.random.Generator) -> pd.DataFrame:
    months = pd.date_range("1926-07-31", LAST_MONTH, freq="ME")
    columns = list(build.MONTHLY_SERIES)
    values = rng.normal(0.006, 0.045, (len(months), len(columns)))
    frame = pd.DataFrame(values, months, columns)
    frame["rf"] = 0.003 + 0.002 * np.sin(np.arange(len(months)) / 60)
    # Long legs that keep working, long legs that never did, factors of both kinds.
    for name, drift in {"winners": 0.006, "last_month_losers": 0.008, "high_ep": 0.004}.items():
        frame[[f"{name}_ew", f"{name}_vw"]] += drift
    frame["hml"] = rng.normal(0.004, 0.03, len(months))
    frame["rmw"] = rng.normal(0.004, 0.015, len(months))
    frame["smb"] = rng.normal(0.0, 0.03, len(months))
    frame.loc[:"1963-06", ["rmw", "cma", "low_idio_vol_vw", "high_idio_vol_vw"]] = np.nan
    frame.loc[:"1951-06", [c for c in columns if "_ep_" in c]] = np.nan
    return frame


def industry_returns(rng: np.random.Generator, months: pd.DatetimeIndex) -> pd.DataFrame:
    # Slowly changing leaders: past winners tend to keep winning.
    leaders = 0.012 * np.sin(np.arange(len(months))[:, None] / 40 + np.arange(17) * 2.0)
    returns = 0.008 + leaders + rng.normal(0, 0.05, (len(months), 17))
    return pd.DataFrame(returns, months, [f"industry_{k}" for k in range(17)])


def daily_market(rng: np.random.Generator) -> pd.DataFrame:
    days = pd.bdate_range("1926-07-01", LAST_MONTH)
    calm = np.exp(0.6 * np.sin(np.arange(len(days)) / 200))
    values = {"mkt_rf": 0.0003 + 0.009 * calm * rng.standard_t(5, len(days)) / 1.3, "rf": 0.0001}
    return pd.DataFrame(values, days)


def etf_panels(rng: np.random.Generator) -> dict:
    sessions = scheduled_sessions(pd.Timestamp(FIRST_SESSION), pd.Timestamp(LAST_SESSION))
    symbols = [symbol for group in build.ETFS.values() for symbol in group]
    shape = (len(sessions), len(symbols))
    common = rng.normal(0, 0.006, (len(sessions), 1))
    overnight = common / 2 + rng.normal(0, 0.004, shape)
    intraday = 0.0002 + common / 2 + rng.normal(0, 0.008, shape)
    column = symbols.index
    for k, symbol in enumerate(build.ETFS["sectors"]):
        # Trends of about two years, strong enough for momentum to be approved.
        intraday[:, column(symbol)] += 0.0011 * np.sin(np.arange(len(sessions)) / 150 + 2.1 * k)
    intraday[:, column("PRF")] = intraday[:, column("IWB")] + rng.normal(0.00012, 0.0006, len(sessions))
    overnight[:, column("PRF")] = overnight[:, column("IWB")]
    volume = np.where(rng.random(shape) < 0.002, 0.0, 1e6)
    for symbol, sessions_before in LATE.items():
        for panel in (overnight, intraday, volume):
            panel[:sessions_before, column(symbol)] = np.nan
    days = np.r_[np.nan, np.diff(sessions.to_numpy()).astype("timedelta64[D]").astype(float)]
    panels = {"etf_overnight": overnight, "etf_intraday": intraday, "etf_volume": volume}
    frames = {name: pd.DataFrame(values, sessions, symbols) for name, values in panels.items()}
    frames["bills_daily"] = pd.DataFrame({"rf": 0.00006 * days}, sessions)
    return frames


def git(root: Path, *arguments: str) -> str:
    identity = ["-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false"]
    run = subprocess.run(["git", "-C", str(root), *identity, *arguments], check=True, capture_output=True, text=True)
    return run.stdout


def commit(root: Path) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "state")


def create(root: Path, seed: int = 5) -> Path:
    """Write protocol, crate sources, panels and manifest, and commit them."""
    rng = np.random.default_rng(seed)
    monthly = monthly_returns(rng)
    frames = {
        "monthly": monthly,
        "industries_monthly": industry_returns(rng, monthly.index),
        "market_daily": daily_market(rng),
        **etf_panels(rng),
    }
    panels = root / "data" / "research" / "panels"
    panels.mkdir(parents=True)
    hashes = {}
    for name, frame in frames.items():
        path = panels / f"{name}.csv"
        frame.to_csv(path, index_label="date", date_format="%Y-%m-%d", float_format="%.17g")
        hashes[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (panels.parent / "manifest.json").write_text(json.dumps({"panels": hashes}))
    (panels.parent / "ledger.jsonl").touch()
    shutil.copytree(ROOT / "config" / "research", root / "config" / "research")
    shutil.copytree(ROOT / "rust" / "backtest", root / "rust" / "backtest")
    for name in ("Cargo.toml", "Cargo.lock"):
        shutil.copy(ROOT / "rust" / name, root / "rust" / name)
    git(root, "init", "-q")
    commit(root)
    return root
