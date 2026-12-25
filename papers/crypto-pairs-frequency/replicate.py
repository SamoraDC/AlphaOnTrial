"""
Fil and Kristoufek (2020): pairs trading with coins on Binance, on the paper's own 26 coins and days, then on all later days.

One trading period of three days is one observation. "Per month" is the average of a period times the periods in 30 days, as in the paper.
A period is dated by its last day. The futures at the end are another set of contracts: there both sides of a pair could really be traded.
"""

from functools import lru_cache
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import board, candles, crew, fees, funding, ledger, yardstick
from paperlab.stats import Test
from paperlab.study import Effect, Study, mean_effect

pairs = Study(Path(__file__).parent).module("pairs")
FIVE = pd.Timedelta(minutes=5)
DAY = 288  # candles
QUIET = 2 * DAY  # a coin without a trade for so long counts as gone; the longest stop of the whole market in the sample took 33 hours
Mask = np.ndarray


class Prices(NamedTuple):
    """Five-minute candles by coins. A row is labelled with the end of its candle."""

    close: pd.DataFrame  # last price; stays while nobody trades, missing before the first and after the last trade of a coin
    traded: pd.DataFrame  # average price of the first candle from this one on in which somebody traded


def on_grid(own: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
    """
    The two prices of ``Prices`` for one coin, labelled with the START of the candle.

    After the stop of February 2018 the exchange counted its candles from 9:58:16 for 20 hours; they move to the next full five minutes.
    """
    own = own.set_axis(own.index.ceil(FIVE))
    own = own[~own.index.duplicated()].reindex(pd.date_range(own.index[0].ceil(FIVE), own.index[-1].ceil(FIVE), freq=FIVE))
    busy = own["volume"] > 0
    average = (own["value"] / own["volume"]).where(busy).clip(own["low"], own["high"])  # sizes are rounded to four digits
    return own["close"].ffill().where(busy.rolling(QUIET).sum() != 0), average.bfill(limit=QUIET)


@lru_cache(maxsize=2)
def spot(study, limits: Tuple) -> Prices:
    first, last = study.design["spot"]["months"]
    found = {coin: on_grid(candles.read(f"{coin}BTC", first, last, "spot")) for coin in study.design["spot"]["coins"]}
    tables = (pd.DataFrame({coin: both[k] for coin, both in found.items()}) for k in (0, 1))
    return Prices(*(table.set_axis(table.index + FIVE) for table in tables))


def periods(table: pd.DataFrame, rule: Dict[str, int], later: int = 0) -> List[pd.Timestamp]:
    """Starts of the trading periods whose formation and trading days are all in the table, whose rows are labelled with their end."""
    start = (table.index[0] - (table.index[1] - table.index[0])).ceil("D") + pd.Timedelta(days=rule["formation_days"] + later)
    return list(pd.date_range(start, table.index[-1] - pd.Timedelta(days=rule["trading_days"]), freq=f"{rule['step_days']}D"))


def last_day(start: pd.Timestamp, rule: Dict[str, int]) -> pd.Timestamp:
    """The date of a period: a profit belongs to the day on which it is known."""
    return start + pd.Timedelta(days=rule["trading_days"] - 1)


def simulate(study) -> pd.DataFrame:
    return _simulate(study, study.limits)


@lru_cache(maxsize=2)
def _simulate(study, limits: Tuple) -> pd.DataFrame:
    """One row per trading period of the 26 coins, profits per month in percent, in every version of the rule."""
    table, rule, cost = spot(study, limits), study.design["rule"], study.design["costs"]["pct_per_trade"] / 100.0
    n, m = rule["formation_days"] * DAY, rule["trading_days"] * DAY
    months = rule["trading_days"] / 30.0
    close, traded = table.close.to_numpy(), table.traded.to_numpy()

    def one(start: pd.Timestamp) -> dict:
        k = table.close.index.get_loc(start) + 1
        prices = close[k - n: k + m]
        fresh = np.where(np.isnan(traded[k - n: k + m]), prices, traded[k - n: k + m])
        base, later = (pairs.period(prices, x, x, pairs.Rule(n, m, rule["lag"])) for x in (prices, fresh))
        waited = {lag: pairs.period(prices, prices, prices, pairs.Rule(n, m, lag), number=rule["pairs"]) for lag in rule["lags"]}
        chosen = pairs.nearest(base.distance, rule["pairs"])
        there = ~np.isnan(prices).any(axis=0)
        found = {"nearest": (base, cost, chosen), "any": (base, cost), "free": (base, 0.0, chosen), "next_trade": (later, cost, chosen),
                 "any_next_trade": (later, cost), **{f"lag_{lag}": (x, cost) for lag, x in waited.items()}}
        return {"day": last_day(start, rule), "coins": there.sum(), "unchanged": 100.0 * (np.diff(prices[n:, there], axis=0) == 0).mean(),
                **{name: 100.0 / months * pairs.per_traded_pair(*x) for name, x in found.items()},
                "used": 100.0 * (base.trades[chosen] > 0).mean(), "trades": base.trades[chosen].mean() / months,
                "met": base.met[chosen].mean() / months, "held": base.held[chosen].mean() / DAY / months}

    return pd.DataFrame(crew.each(one, periods(table.close, rule))).set_index("day")


@lru_cache(maxsize=8)
def plain(study, limits: Tuple, name: str, later: int = 0) -> pd.Series:
    """The rule of the paper with other candles ('hourly', 'daily') or begun some days later: profit per month in percent."""
    rule, cost = study.design[name], study.design["costs"]["pct_per_trade"] / 100.0
    close = spot(study, limits).close
    if "bar" in rule:
        close = close.resample(rule["bar"], closed="right", label="right").last()
    bars = round(pd.Timedelta(days=1) / (close.index[1] - close.index[0]))
    n, m = rule["formation_days"] * bars, rule["trading_days"] * bars
    table, starts = close.to_numpy(), periods(close, rule, later)

    def one(start: pd.Timestamp) -> float:
        k = close.index.get_loc(start) + 1
        prices = table[k - n: k + m]
        found = pairs.period(prices, prices, prices, pairs.Rule(n, m, 1), number=study.design["rule"]["pairs"])
        return 3000.0 / rule["trading_days"] * pairs.per_traded_pair(found, cost)

    return pd.Series(crew.each(one, starts), index=pd.DatetimeIndex([last_day(start, rule) for start in starts]), dtype=float)


# --------------------------------------------------------- the same rule with futures


@lru_cache(maxsize=2)
def futures(study, limits: Tuple) -> pd.DataFrame:
    """
    One row per trading period, profit per month in percent of the 20 nearest pairs, for two groups of contracts and two waits.

    The columns are (group, candles waited, price): the group 0 holds the most traded contracts, the group 1 as many that follow. The profit
    is 'gross', then 'held' after funding, then 'net' after funding and the cost of all four trades.
    """
    rule, cost = study.design["rule"], study.design["costs"]
    columns = pd.MultiIndex.from_product([(0, 1), cost["lags"], ("gross", "held", "net")])
    if limits[1] is not None:  # every day of this market comes after the sample
        return pd.DataFrame(columns=columns, index=pd.DatetimeIndex([]), dtype=float)
    n, m, size = rule["formation_days"] * DAY, rule["trading_days"] * DAY, len(study.design["spot"]["coins"])
    b = board.board(study, "1D", fields=("value",))
    group = 2 - sum(board.universe(b, top=k * size, days=30, age=30).astype(int) for k in (1, 2))  # 0, 1, or 2 for all others
    group = group.loc[:, [symbol.removesuffix("USDT") not in cost["pegged"] for symbol in group.columns]]
    length = pd.Timedelta(days=rule["trading_days"])
    starts = [day for day in group.index[60:: rule["step_days"]] if day + length <= b.value.index[-1] and (group.loc[day] == 0).sum() >= 10]
    wanted = {symbol: np.flatnonzero(group.loc[starts, symbol] < 2) for symbol in group.columns}

    def cut(symbol: str) -> List[Tuple[int, np.ndarray, np.ndarray, np.ndarray]]:
        """For each period: the last price of every candle, and in the trading days the price of the next trade and the funding."""
        close, average = (price.set_axis(price.index + FIVE) for price in on_grid(candles.read(symbol)))
        paid, out = funding.by_step(funding.read(symbol), close.index), []
        for k in wanted[symbol]:
            grid = pd.date_range(starts[k] - pd.Timedelta(days=rule["formation_days"]) + FIVE, starts[k] + length, freq=FIVE)
            seen = close.reindex(grid)
            fresh, owed = average.reindex(grid).fillna(seen), paid.reindex(grid, fill_value=0.0)
            out.append((k, seen.to_numpy(np.float32), fresh.to_numpy(np.float32)[n:], owed.to_numpy(np.float32)[n:]))
        return out

    parts: List[Dict[str, tuple]] = [{} for _ in starts]
    symbols = [symbol for symbol in wanted if len(wanted[symbol])]
    for symbol, found in zip(symbols, crew.each(cut, symbols)):
        for k, *own in found:
            parts[k][symbol] = own

    def one(k: int) -> Dict[tuple, float]:
        day, out = starts[k], {}
        fee = fees.fee("binance", "futures/um", cost["client"], day).taker + cost["extra_bp"]
        for g in (0, 1):
            names = [symbol for symbol in parts[k] if group.loc[day, symbol] == g]
            if len(names) < 10:
                continue
            seen, fresh, paid = (np.column_stack([parts[k][symbol][i] for symbol in names]).astype(float) for i in (0, 1, 2))
            tick = b.tick.loc[day, names]
            half = fee / 1e4 + tick.fillna(tick.max()).to_numpy()  # a contract of its first month has no known price step yet
            prices = {"gross": (fresh, fresh, None), "held": (fresh, fresh, paid), "net": (fresh * (1.0 + half), fresh * (1.0 - half), paid)}
            for lag in cost["lags"]:
                for name, (buy, sell, owed) in prices.items():
                    done = pairs.period(seen, buy, sell, pairs.Rule(n, m, lag), owed, rule["pairs"])
                    out[g, lag, name] = 3000.0 / rule["trading_days"] * pairs.per_traded_pair(done)
        return out

    days = pd.DatetimeIndex([last_day(day, rule) for day in starts])
    return pd.DataFrame(crew.each(one, range(len(starts))), index=days).reindex(columns=columns)


# ---------------------------------------------------------------- effects and tables


def effects(study) -> List[Effect]:
    r, traded = simulate(study), futures(study, study.limits)

    def fade(mask: Mask) -> Optional[Test]:
        return yardstick.fade(pd.DatetimeIndex(r.index[mask]), r["nearest"].to_numpy()[mask])

    def mean(id: str, profit: pd.Series, net: Optional[pd.Series] = None) -> Effect:
        return mean_effect(id, profit, net, scale=1.0)

    return [mean("five_minutes", r["nearest"]), mean("beyond_random", r["nearest"] - r["any"]), mean("next_trade", r["next_trade"]),
            mean("hourly", plain(study, study.limits, "hourly")), mean("futures", traded[0, 1, "gross"], traded[0, 1, "net"]),
            Effect("fade", pd.DatetimeIndex(r.index), fade)]


def tables(study) -> Dict[str, pd.DataFrame]:
    r, traded, last = simulate(study), futures(study, study.limits), study.sample[1]
    hourly, daily = (plain(study, study.limits, name) for name in ("hourly", "daily"))
    begun = {days: plain(study, study.limits, "rule", days) for days in range(study.design["rule"]["step_days"])}
    printed = study.design["published"]

    def averages(values: pd.Series) -> Dict[str, float]:
        parts = {"In sample": values.index <= last, "In 2018": values.index.year == 2018, "Later": values.index > last}
        return {name: values[own].mean() if own.any() else np.nan for name, own in parts.items()}

    lines = [("Every five minutes", "five_minutes", r["nearest"]), ("… random pairs", "random", r["any"]),
             ("… without the wait of one candle", "no_lag", r["lag_0"]),
             ("… without costs", "no_cost", r["free"]), ("… at the next price at which somebody traded", None, r["next_trade"]),
             ("… random pairs at that price", None, r["any_next_trade"]), ("Every hour", "hourly", hourly), ("Every day", "daily", daily)]
    versions = pd.DataFrame([{"Rule": label, "Paper": printed.get(key), **averages(own)} for label, key, own in lines])
    waits = pd.DataFrame([{"Minutes waited": 5 * lag, **averages(r[f"lag_{lag}"])} for lag in study.design["rule"]["lags"]])
    starts = pd.DataFrame([{"Days begun later": days, **averages(own)} for days, own in begun.items()])
    count = averages(r["trades"])
    behaviour = pd.DataFrame([{"Of the 20 pairs": label, "Paper": printed[key], **found} for label, key, found in (
        ("Trades per pair and month", "trades", count),
        ("Pairs traded at all, %", "used", averages(r["used"])),
        ("Trades that ended because the prices met, %", "met", {part: 100.0 * own / count[part] for part, own in averages(r["met"]).items()}),
        ("Days a position was open", "days", {part: own / count[part] for part, own in averages(r["held"]).items()}))])
    price = {"Before costs %": "gross", "After funding %": "held", "After all costs %": "net"}
    years = pd.DataFrame([{"Year": year, "Coins": own["coins"].mean(), "Candles without a change %": own["unchanged"].mean(),
                           "As published %": own["nearest"].mean(), "At the next trade %": own["next_trade"].mean(),
                           **{f"Futures, {title.lower()}": traded.loc[traded.index.year == year, (0, 1, key)].mean() for title, key in price.items()}}
                          for year, own in r.groupby(r.index.year)])
    contracts = pd.DataFrame([{"Contracts": name, "Minutes waited": 5 * lag, **{title: traded[g, lag, key].mean() for title, key in price.items()}}
                              for g, name in enumerate(("the 26 most traded", "the next 26")) for lag in study.design["costs"]["lags"]])
    ledger.shorten()
    return {"versions": versions, "waits": waits, "starts": starts, "behaviour": behaviour, "years": years, "contracts": contracts}
