"""
Avellaneda and Stoikov (2008): quotes that lean against the shares a dealer already holds.

``quotes.py`` holds the quotes and the units. Here they meet two markets, the simulated one of the paper and a real one.
"""

from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

from paperlab import stats
from paperlab.sources import cached
from paperlab.study import Effect, Study, mean_effect

quotes = Study(Path(__file__).parent).module("quotes")
DAY, MAIN, BOLD = quotes.DAY, quotes.MAIN, "0.01"  # risk aversions of Tables 1 and 2


# ------------------------------------------------------ the simulated market


def model(arrival: float, move: float, steps: int, sessions: int, rng: np.random.Generator) -> quotes.Market:
    """Section 3.3: the price goes up or down by ``move`` at every step, and orders know nothing about it."""
    moves = np.where(rng.random((steps, sessions)) < 0.5, -move, move)
    price = np.concatenate([np.zeros((1, sessions)), moves.cumsum(axis=0)])

    def reach() -> np.ndarray:  # beyond d with probability arrival * exp(-d), or 1 if that is less
        return np.log(arrival / (1.0 - rng.random((steps, sessions))))

    seen, never = price[:-1], np.full((steps, 1), np.inf)
    return quotes.Market(seen, seen + reach(), seen - reach(), -never, never, price[-1])


def simulate(study, arrival: float, move: float, leans: Dict[str, float]) -> Dict[str, quotes.Outcome]:
    """Every session of the simulated days; all quotes meet the same prices and the same orders."""
    rules = study.design["simulation"]
    rng, steps = np.random.default_rng(rules["seed"]), rules["steps"]
    runs: Dict[str, List[quotes.Outcome]] = {}
    for _ in range(0, rules["days"], 10):
        market = model(arrival, move, steps, 10 * (DAY // steps), rng)
        for gamma, lean in leans.items():
            for kind in ("inventory", "symmetric"):
                found = quotes.replay(market, lean, quotes.base_of(lean, steps * move**2), kind == "inventory")
                runs.setdefault(f"{gamma} {kind}", []).append(found)
    return {name: quotes.Outcome(*map(np.concatenate, zip(*parts))) for name, parts in runs.items()}


def leans_of(study) -> Dict[str, float]:
    """For each risk aversion of the paper: one share held at the start moves the quotes by this many times 1/k."""
    p = study.design["simulation"]
    return {gamma: float(gamma) * p["volatility"] ** 2 * p["k"] for gamma in study.design["published"]}


def paper_market(study) -> Dict[str, float]:
    """Orders per side and step, and the price move per step in units of 1/k."""
    p = study.design["simulation"]
    return {"arrival": p["A"] * p["step"], "move": p["k"] * p["volatility"] * p["step"] ** 0.5}


@lru_cache(maxsize=1)
def paper_sessions(study) -> Dict[str, quotes.Outcome]:
    return simulate(study, **paper_market(study), leans=leans_of(study))


def simulated_days(study, sessions: Dict[str, quotes.Outcome], move: float) -> pd.DataFrame:
    rules, table = study.design["simulation"], {}
    for name, outcome in sessions.items():
        lean = leans_of(study)[name.split()[0]]
        half = quotes.base_of(lean, rules["steps"] * move**2) + lean / 4.0
        table |= quotes.by_day(name, outcome, half, rules["days"]) | {f"{name.split()[0]} half_bp": np.nan}  # no fees here
    dates = pd.date_range("2006-04-24", "2007-04-03", periods=rules["days"])  # article received, and in final form
    return pd.DataFrame(table, index=dates)


# ----------------------------------------------------------- the real market


def months_of(study) -> pd.PeriodIndex:
    rules = study.design["market"]
    return pd.period_range(rules["first"], rules["last"], freq="M")[:: rules["every"]]


def real_days(study, symbol: str, months: pd.PeriodIndex) -> pd.DataFrame:
    """The archive month by month, for the risk aversions of Tables 1 and 2; only the daily numbers are kept."""
    costs, steps = study.design["costs"], study.design["simulation"]["steps"]
    leans = {gamma: leans_of(study)[gamma] for gamma in (MAIN, BOLD)}
    fee_levels = {"any": costs["maker"], "best": costs["best_maker"]}
    table = pd.concat([cached(f"market-making-{symbol}-{month}", quotes.month_of(symbol, month, leans, steps, fee_levels),
                              keep_raw=False) for month in months])
    return study.visible(table[table["active"] > study.design["market"]["least_active"]])


@lru_cache(maxsize=1)
def load(study) -> pd.DataFrame:
    """Simulated days, dated inside the sample, and once the study is open the real ones."""
    simulated = study.visible(simulated_days(study, paper_sessions(study), paper_market(study)["move"]))
    if study.sealed:
        return simulated
    return pd.concat([simulated, real_days(study, study.design["market"]["symbol"], months_of(study))])


# -------------------------------------------------------------- the effects


def fall(days: pd.DataFrame, gamma: str, what: str) -> pd.Series:
    """By how much a standard deviation is lower with inventory quotes than with symmetric ones, in percent."""
    return 100.0 * (1.0 - days[f"{gamma} inventory {what}"] / days[f"{gamma} symmetric {what}"])


def kept(days: pd.DataFrame, gamma: str) -> pd.Series:
    """What symmetric quotes keep of the half-spread on an average trade, in percent."""
    return 100.0 * days[f"{gamma} symmetric profit"] / days[f"{gamma} symmetric trades"]


def fees(days: pd.DataFrame, name: str, maker: float, taker: float) -> pd.Series:
    """Fees of an average session in half-spreads, with the shares left at the end sold at once."""
    trades, crossed, held = (days[f"{name} {what}"] for what in ("trades", "crossed", "held"))
    return (maker * (trades - crossed) + taker * (crossed + held)) * 1e4 / days[f"{name.split()[0]} half_bp"]


def effects(study):
    days, costs = load(study), study.design["costs"]
    profit, plain = days[f"{MAIN} inventory profit"], days[f"{MAIN} symmetric profit"]
    paid, plain_paid = (fees(days, f"{MAIN} {kind}", costs["maker"], costs["taker"]) for kind in ("inventory", "symmetric"))

    def effect(name: str, series: pd.Series, net: Optional[pd.Series] = None) -> Effect:
        # no search for a break: the step from the simulation to the market would be found
        return replace(mean_effect(name, series, net, scale=1.0), series=None)

    return [
        effect("less_risk", fall(days, MAIN, "profit_sd")),
        effect("less_inventory", fall(days, MAIN, "held_sd")),
        effect("profit", profit, profit - paid),  # the simulation has no fees, so no net there
        effect("given_up", plain - profit),
        effect("kept", kept(days, MAIN), 100.0 * (plain - plain_paid) / days[f"{MAIN} symmetric trades"]),
        effect("less_risk_bold", fall(days, BOLD, "profit_sd")),
    ]


# --------------------------------------------------------------- the tables


def mean_and_spread(x: np.ndarray, sessions: int) -> np.ndarray:
    """Mean and standard deviation, and below them their standard errors in a run of ``sessions``."""
    variance, fourth = x.var(), np.mean((x - x.mean()) ** 4)
    return np.array([[x.mean(), variance**0.5],
                     [(variance / sessions) ** 0.5, ((fourth - variance**2) / (4.0 * variance * sessions)) ** 0.5]])


def paper_tables(study) -> pd.DataFrame:
    """Tables 1 to 3 of the paper next to ours; the largest gap in standard errors of its 1000 sessions."""
    rows = []
    for gamma, printed in study.design["published"].items():
        for kind, (_, profit, risk, held, held_sd) in printed.items():
            ours = paper_sessions(study)[f"{gamma} {kind}"]
            dollars = ours.profit / study.design["simulation"]["k"]
            money, shares = mean_and_spread(dollars, 1000), mean_and_spread(ours.held, 1000)
            gaps = np.r_[(money[0] - [profit, risk]) / money[1], (shares[0] - [held, held_sd]) / shares[1]]
            rows.append({"Risk aversion": f"γ = {gamma}", "Quotes": kind,
                         "Profit (paper)": profit, "Profit (ours)": money[0, 0],
                         "Its std (paper)": risk, "Its std (ours)": money[0, 1],
                         "Std of final inventory (paper)": held_sd, "Std of final inventory (ours)": shares[0, 1],
                         "Largest gap": np.abs(gaps).max()})
    return pd.DataFrame(rows)


def overview(days: pd.DataFrame, gamma: str = MAIN) -> Dict[str, float]:
    """The main numbers of a set of days, with t-values."""
    out: Dict[str, float] = {"Days": len(days)}
    for name, t, series in (("Less risk %", "t (risk)", fall(days, gamma, "profit_sd")),
                            ("Kept per trade %", "t (kept)", kept(days, gamma)),
                            ("Profit per session", "t (profit)", days[f"{gamma} inventory profit"])):
        test = stats.mean_test(series.dropna())
        out |= {name: test.estimate, t: test.t}
    return out


def fee_table(days: pd.DataFrame, costs: Dict[str, float]) -> pd.DataFrame:
    """One trade with inventory quotes in hundredths of a percent (bp) of its value, before and after fees."""
    rows = []
    for customer, maker, taker in (("any", costs["maker"], costs["taker"]),
                                   ("best", costs["best_maker"], costs["best_taker"])):
        for name, text in ((MAIN, "as in the paper"), (f"fee-{customer}", "moved out by the fee")):
            size, trades = days[f"{name} half_bp"], days[f"{name} inventory trades"].mean()
            gross = days[f"{name} inventory profit"] * size
            net = stats.mean_test((gross - fees(days, f"{name} inventory", maker, taker) * size).to_numpy())
            rows.append({"Fee %": 100.0 * maker, "Quotes": text, "Half-spread (bp)": size.mean(),
                         "Trades per session": trades,
                         "Before fees (bp per trade)": gross.mean() / trades if trades else None,
                         "After fees (bp per trade)": net.estimate / trades if trades else None, "t": net.t})
    return pd.DataFrame(rows)


def assumption_table(study, days: pd.DataFrame) -> pd.DataFrame:
    """The paper's market, the same market with the numbers of the real one, and the real one."""
    real = {name: float(days[name].mean()) for name in ("arrival", "move")}
    fitted = simulated_days(study, simulate(study, **real, leans={MAIN: leans_of(study)[MAIN]}), real["move"])
    paper = simulated_days(study, paper_sessions(study), paper_market(study)["move"])
    rows = []
    for name, table, about in (("The market of the paper", paper, paper_market(study)),
                               ("The same with the numbers of bitcoin", fitted, real), ("Bitcoin", days, real)):
        found = overview(table)
        rows.append({"Market": name, "Orders per side and second": about["arrival"],
                     "Price move per second": about["move"],
                     **{k: found[k] for k in ("Less risk %", "Kept per trade %", "Profit per session")}})
    return pd.DataFrame(rows)


def tables(study):
    out = {"paper_tables": paper_tables(study)}
    if study.sealed:
        return out
    days, recent = load(study)[study.sample[1]:], months_of(study)[-8:]
    other, free = real_days(study, study.design["market"]["other"], recent), study.design["costs"]["free"]
    out["checks"] = pd.DataFrame([{"Market": name, **overview(*what)} for name, what in {
        "Bitcoin, every day used": (days,), "The same, quotes arrive a second late": (days, "late"),
        "Bitcoin while trading was free of fees": (days[free[0]:free[1]],),
        f"Bitcoin since {recent[0]}": (days[recent[0].start_time:],), f"Ether since {recent[0]}": (other,),
    }.items() if len(what[0])])
    out["by_year"] = pd.DataFrame([
        {"Year": year, "Half-spread (bp)": own[f"{MAIN} half_bp"].mean(),
         "Trades per session": own[f"{MAIN} symmetric trades"].mean(), **overview(own)}
        for year, own in days.groupby(days.index.year)])

    valued = {"at the end of the same second": days["after 0"], "5 seconds later": days["after 5"],
              "a minute later": days["after 60"], "at the end of the session": kept(days, MAIN) / 100.0}
    tests = {text: stats.mean_test(100.0 * series.dropna()) for text, series in valued.items()}
    out["after_the_trade"] = pd.DataFrame([{"Trade valued": text, "Kept per trade %": test.estimate, "t": test.t}
                                           for text, test in tests.items()])
    out["fees"] = fee_table(days, study.design["costs"])
    out["assumption"] = assumption_table(study, days)

    worst = days.nsmallest(6, f"{MAIN} symmetric profit")
    sessions = DAY // study.design["simulation"]["steps"]
    order = worst[f"{MAIN} half_bp"] * sessions / 100.0  # from half-spreads per session to a day in percent of one order
    out["worst_days"] = pd.DataFrame({"Day": worst.index.strftime("%Y-%m-%d"), "Bitcoin %": 100.0 * worst["change"],
                                      "Symmetric quotes %": worst[f"{MAIN} symmetric profit"] * order,
                                      "Inventory quotes %": worst[f"{MAIN} inventory profit"] * order})
    return out
