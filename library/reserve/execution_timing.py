"""
The final test of papers/execution-timing, on days that no study of this library has read.

DESIGN, public before the first of these days was read.

Why. The study found the first "yes" of the library: a client who has to trade 10,000 dollars within a minute, with market orders only, saves 0.31
basis points if the two best queues choose the moment (t = 11.5, 86 days). It is the only "yes" of about a dozen studies of order books, and the best of many
can be luck. So the same program runs once on the reserved calendar: every 15th day from 2023-01-26 to 2026-12-21, seven days after the shared one
(arena.RESERVE). These days lie between the days already seen. They test whether the result hangs on the chosen days, not whether it lasts.

What. Nothing is fitted or chosen again: rule, contracts, hours, delay, size of the order, book and fees are those of the study, and its own functions
compute them (timing.py, replicate.py). The rule learns on the first six hours of each day. The table of the sampled day before is left out.

Questions, each answered by the mean over days (a day counts with at least half of the contracts) and a two-sided 95% interval of stats.mean_test:

  main     the client saves money 0.1 second late, after the book for 10,000 dollars and the fees              first result +0.31 bp
  best     … at the best price, before the book                                                                              +0.90 bp
  spread   the saving without delay, contracts with a coarse price step                                                      +72% of the spread
  waiting  a limit order at the end of the queue, then a market order: saves money after fees                                +4.1 bp
  added    the rule added to this waiting: loses money                                                                       -1.5 bp
  fade     the saving falls from year to year                                                                                -17.7% a year
  large    new, no first result: an order of 400,000 dollars in Bitcoin and in Ether, 0.1 second late, after the book and the fees.
           Expected: less per dollar than with 10,000. A day counts if the book holds the whole order in 99% of the minutes.
           Known: on the six shared days of --check it saved 0.10 bp on average in Bitcoin and nothing in Ether.

A contract without files on a day is left out of that day. Fewer than 180 minutes with a book leave it out as well, as in the study.

Words. "Confirmed": the interval lies on the side of the first result. "Not confirmed": it includes zero. "Contradicted": it lies on the other side.
Only the first question decides; the others describe. Whatever comes out is published. No second test on these days for this result.

    python library/reserve/execution_timing.py --check     the same program on six shared days and all contracts must repeat the study's own rows
    python library/reserve/execution_timing.py             the test itself; refuses while this file is not public
"""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from paperlab import arena, books, crew, sources, stats, yardstick  # noqa: E402
from paperlab.study import Study  # noqa: E402

SLUG, PROCESSES = "execution-timing", 3
LARGE, LARGE_IN, KNOWN = "400k", ("BTCUSDT", "ETHUSDT"), 0.99
STUDY = Study(SLUG)
timing, replicate, METHOD = STUDY.module("timing"), STUDY.module("replicate"), STUDY.design["method"]
KEPT = ["contract", "day", "windows", "step_bp", "spread_bp", "best_0.0", "best_0.1", "book_0.1", "net_0.1", "share_best_0.0",
        "after_wait_back", "after_both_back", "beyond_back", "large", "large_known"]


def market(symbol: str, stamp: str) -> arena.Market:
    """What ``arena.market`` gives for a shared day. That one refuses the reserved days, so its few lines stand here again."""
    table = books.read("tenths", symbol, stamp)
    bid, ask, bid_size, ask_size = (table[name].to_numpy(float) for name in ("bid", "ask", "bid_size", "ask_size"))
    return arena.Market(symbol, pd.Timestamp(stamp), "linear", bid, ask, bid_size, ask_size, (bid + ask) / 2.0,
                        arena.usable(bid, ask, table["updates"].to_numpy()), table)


def rule(m: arena.Market) -> dict:
    """The table of the rule for each delay, learned on the first hours of the day as in the study."""
    states = timing.bucket(timing.share(m)[timing.split(m, METHOD["hours"], METHOD["gap"])[0]])
    return timing.regions({key: timing.transitions(states, arena.steps(key or timing.STEP)) for key in timing.LATE})


def large_order(m: arena.Market, tables: dict) -> dict:
    """Saving of an order of 400,000 dollars, 0.1 second late, and the share of the minutes in which the book holds it at both moments."""
    starts = timing.split(m, METHOD["hours"], METHOD["gap"])[1]
    size, length, x = len(m.good), arena.steps(timing.WINDOW), timing.share(m)
    ready = np.minimum.accumulate(np.where(m.good, np.arange(size), size)[::-1])[::-1]
    starts = starts[m.good[starts] & (ready[starts + length] - starts - length <= timing.WAIT)]
    if not len(starts):
        return {"large_sell": np.nan, "large_buy": np.nan, "large_known": 0.0}
    base, end, out, known = m.mid[starts], ready[starts + length], {}, []
    for side, sign, share in (("sell", 1.0, x), ("buy", -1.0, 1.0 - x)):
        beyond = m.table[f"{'bid' if side == 'sell' else 'ask'}_{LARGE}"].to_numpy(float) / 1e4
        price = m.bid * (1.0 - beyond) if side == "sell" else m.ask * (1.0 + beyond)
        at = np.minimum(ready[starts + timing.chosen(timing.bucket(share), starts, tables[0.0], 0.1)], end)
        saved = sign * (price[at] - price[end]) / base * 1e4
        known.append(np.isfinite(saved).mean())
        out[f"large_{side}"] = float(np.nanmean(saved)) if known[-1] else np.nan
    return out | {"large_known": float(np.mean(known))}


def tried(symbol: str, stamp: str) -> pd.Series:
    """All numbers of the study for one contract and day, and the large order."""
    def make() -> pd.DataFrame:
        try:
            m = market(symbol, stamp)
        except requests.HTTPError as error:
            if error.response is not None and error.response.status_code == 404:
                return pd.DataFrame([{"windows": 0.0}])
            raise
        tables = rule(m)
        found = timing.evaluate(m, tables, None, METHOD["hours"], METHOD["gap"])
        return pd.DataFrame([found | (large_order(m, tables) if symbol in LARGE_IN and len(found) > 1 else {})])

    try:
        found = sources.cached(f"reserve-{SLUG}-{symbol}-{stamp}", make).iloc[0]
    finally:
        if pd.Timestamp(stamp) in arena.RESERVE:  # 26 MB for each contract and day would not fit on the disk
            for file in (sources.CACHE.parent / "reduced").glob(f"l2-linear-{symbol}-{stamp}-*"):
                file.unlink(missing_ok=True)
    return found


def rows(days: list) -> pd.DataFrame:
    pairs = [(symbol, stamp) for stamp in days for symbol in arena.LINEAR]  # day by day, so that an interrupted run loses little
    frame = pd.DataFrame(crew.each(lambda pair: tried(*pair), pairs, PROCESSES)).reset_index(drop=True)
    frame.insert(0, "day", [pd.Timestamp(stamp) for _, stamp in pairs])
    frame.insert(0, "contract", [symbol for symbol, _ in pairs])
    frame = replicate.completed(frame, timing, STUDY.design["costs"]["client"])
    fee = np.array([replicate.fees.fee("bybit", "linear", STUDY.design["costs"]["client"], day).taker for day in frame["day"]]) / 1e4
    frame["large"] = (frame["large_sell"] * (1.0 - fee) + frame["large_buy"] * (1.0 + fee)) / 2.0
    frame.loc[frame["large_known"].fillna(0.0) < KNOWN, "large"] = np.nan
    return frame.sort_values(["day", "contract"]).reset_index(drop=True)


def answers(frame: pd.DataFrame) -> list:
    """The questions of the design, from the published rows alone."""
    daily = {"main": "net_0.1", "best": "best_0.1", "waiting": "after_wait_back", "added": "beyond_back"}
    first = {"main": 0.312943, "best": 0.901908, "spread": 72.0294, "waiting": 4.10963, "added": -1.49, "fade": -17.7}
    units = {"spread": "% of the spread", "fade": "% a year"}
    series = {name: yardstick.by_day(frame, column) for name, column in daily.items()}
    series["spread"] = replicate.coarse(STUDY, frame, "share_best_0.0")
    tests = {name: stats.mean_test(values.to_numpy()) for name, values in series.items()}
    tests["fade"] = yardstick.fade(series["main"].index, series["main"].to_numpy())
    for symbol in LARGE_IN:
        own = frame.loc[(frame["contract"] == symbol) & frame["large"].notna(), "large"]
        if len(own) >= 12:
            tests[f"large, {symbol}"] = stats.mean_test(own.to_numpy())
            tests[f"10,000 dollars, {symbol}"] = stats.mean_test(frame.loc[own.index, "net_0.1"].to_numpy())
    out = []
    for name, test in tests.items():
        if test is None:
            continue
        low, high = (test.estimate + side * stats.quantile(0.975, test.freedom) * test.std_error for side in (-1.0, 1.0))
        known = first.get(name)
        word = "" if known is None else "not confirmed" if low <= 0.0 <= high else "confirmed" if (low > 0.0) == (known > 0.0) else "contradicted"
        out.append({"question": name, "unit": units.get(name, "bp"), "first": known, "estimate": round(test.estimate, 6), "t": round(test.t, 4),
                    "low": round(low, 6), "high": round(high, 6), "days": int(test.n), "answer": word})
    return out


def check() -> None:
    """On shared days the program must give what the study itself found; the reserved days stay closed."""
    days = [f"{day:%Y-%m-%d}" for day in arena.CALENDAR[[1, 20, 40, 60, 80, 95]]]
    ours, study_rows = rows(days), replicate.tried(STUDY)
    theirs = study_rows[study_rows["day"].isin(pd.to_datetime(days))].sort_values(["day", "contract"]).reset_index(drop=True)
    columns = [c for c in theirs.columns if c in ours and c not in ("contract", "day")]
    assert (ours[["contract", "day"]].to_numpy() == theirs[["contract", "day"]].to_numpy()).all()
    apart = np.nanmax(np.abs(ours[columns].to_numpy(float) - theirs[columns].to_numpy(float)))
    assert (ours[columns].isna().to_numpy() == theirs[columns].isna().to_numpy()).all()
    print(f"{len(ours)} contract-days, {len(columns)} numbers each: largest difference {apart:.2e}")
    print(ours.loc[ours["contract"].isin(LARGE_IN), ["contract", "day", "net_0.1", "large", "large_known"]].to_string(index=False))


def public() -> str:
    """The commit that holds this file, if it is pushed and unchanged."""
    def git(*words: str) -> str:
        return subprocess.run(["git", *words], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    file = str(Path(__file__).resolve().relative_to(ROOT))
    if git("status", "--porcelain", "--", file, f"papers/{SLUG}/timing.py", f"papers/{SLUG}/replicate.py", "src/paperlab"):
        raise SystemExit("commit the design first")
    commit = git("log", "-1", "--format=%H", "--", file)
    if not commit or not git("branch", "-r", "--contains", commit):
        raise SystemExit("push the design first")
    return commit


def main() -> None:
    commit = public()
    frame = rows([f"{day:%Y-%m-%d}" for day in arena.RESERVE])
    here = Path(__file__).parent
    kept = frame[KEPT].copy()
    kept["day"] = kept["day"].dt.strftime("%Y-%m-%d")
    kept.to_csv(here / f"{SLUG}.csv", index=False, float_format="%.6g", lineterminator="\n")
    published = pd.read_csv(here / f"{SLUG}.csv", parse_dates=["day"])
    record = {"study": SLUG, "design_commit": commit, "read": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
              "days": int(published["day"].nunique()), "contract_days": int((published["windows"] >= timing.FEWEST).sum()), "answers": answers(published)}
    (here / f"{SLUG}.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    check() if "--check" in sys.argv else main()
