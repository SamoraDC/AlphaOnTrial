"""
He, Manela, Ross and von Wachter: a perpetual that costs more than its coin is sold and the coin bought until the prices meet, and the reverse.

The first five effects are the paper's own five coins, prices, hours and fees. The last is what is left for a client who takes the price in
both markets five minutes after the signal, never sells a coin that he does not have, and trades the 30 contracts that were traded most.
"""

from functools import lru_cache
from itertools import islice
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import board, candles, fees, funding, ledger, library, stats
from paperlab.stats import Test
from paperlab.study import Effect, Study, mean_effect

basis = Study(Path(__file__).parent).module("basis")
YEAR = 8760  # hours
SPOT, PERPETUAL = "spot", "futures/um"
Mask = np.ndarray


class Coin(NamedTuple):
    pair: "basis.Pair"
    bill: np.ndarray  # rate per eight hours, known at each full hour
    rho: np.ndarray  # distance from the fair price, yearly rate
    taker: np.ndarray  # one trade in both markets by a regular client, as a share
    best: np.ndarray  # the same for the best public client
    pushed: Optional[pd.DataFrame]  # intervals of eight hours, for the coins of the paper


def symbols(study) -> Dict[str, str]:
    return {f"{coin}USDT": coin for coin in study.design["coins"]}


@lru_cache(maxsize=2)
def bills(study, limits: Tuple) -> pd.Series:
    """Yearly days of the file spread over the payments of a year; known on the day itself, a month after the last value it stays."""
    daily = study.visible(library.french("F-F_Research_Data_Factors_daily"))["RF"]
    return daily * study.design["rule"]["bill_days"] / basis.PER_YEAR


@lru_cache(maxsize=2)
def lists(study, limits: Tuple) -> pd.DataFrame:
    """For each day of a new list that has come, whether a contract is on it: the most traded of the 30 days before whose coin has a market too."""
    wide, traded = study.design["wide"], board.board(study, "1D", fields=("value",))
    average = traded.value.fillna(0.0).rolling(30, min_periods=30).mean().where(board.universe(traded, traded.value.shape[1]))
    rows = {}
    for day in average.index.intersection(pd.DatetimeIndex(wide["days"])):
        ranked = average.loc[day].dropna().sort_values(ascending=False, kind="stable").index
        rows[day] = {symbol: True for symbol in islice((s for s in ranked if has_spot(study, s, day)), wide["count"])}
    return pd.DataFrame.from_dict(rows, orient="index").notna().sort_index(axis=1)


def spot_market(symbol: str, first: str, last: str) -> Optional[Tuple[pd.DataFrame, float]]:
    """Candles of the coin from month to month, and coins per contract: 1000PEPE is a thousand PEPE, but some coins are themselves called 1000."""
    for name in dict.fromkeys((symbol.removeprefix("1000"), symbol)):
        try:
            return candles.read(name, first, last, SPOT), 1.0 if name == symbol else 1000.0
        except ValueError:  # the archive has no month of it
            continue
    return None


def has_spot(study, symbol: str, day: pd.Timestamp) -> bool:
    """Whether both markets traded on the day before, at prices of the same coin."""
    before = day - pd.Timedelta(days=1)
    month = before.strftime("%Y-%m")
    coins = spot_market(symbol, month, month)
    if coins is None:
        return False
    perpetual, spot = (frame[(frame.index >= before) & (frame.index < day)] for frame in map(study.visible, (candles.read(symbol, month, month), coins[0])))
    return len(basis.pair(perpetual, spot, pd.Series(dtype=float, index=pd.DatetimeIndex([])), coins[1]).hours) > 0


def lists_of(study, name: str) -> pd.DataFrame:
    """The lists that count in a window; the last one of the sample also begins the later days."""
    chosen = lists(study, study.limits)
    old = chosen.index <= study.sample[1]
    chosen = chosen[old] if name == "in sample" else chosen[chosen.index >= chosen.index[old][-1]]
    return chosen.loc[:, chosen.any()]


@lru_cache(maxsize=2)
def last_day(study, limits: Tuple) -> pd.Timestamp:
    """The last day that the study may see now."""
    return board.board(study, "1D", fields=("value",)).value.index[-1]


def one_way(client: str, days: pd.DatetimeIndex, steps: pd.Series, extra: float) -> pd.Series:
    """Fee, price step and ``extra`` of an order at the market on both markets, as a share, day by day."""
    fee = [sum(fees.fee("binance", market, client, day).taker for market in (SPOT, PERPETUAL)) for day in days]
    return (pd.Series(fee, index=days) + 2.0 * extra) / 1e4 + steps


@lru_cache(maxsize=12)
def coin(study, limits: Tuple, symbol: str, filled: bool = False) -> Coin:
    """``filled`` gives the hourly prices of the paper, old ones included; otherwise only candles count in which both markets traded."""
    row = candles.contracts().set_index("symbol").loc[symbol]
    coins, multiple = spot_market(symbol, row["first"], row["last"])
    perpetual = study.visible(candles.read(symbol))
    spot = study.visible(coins)
    rate = study.visible(funding.read(symbol))
    first = pd.Timestamp(study.design["coins"].get(symbols(study).get(symbol, ""), study.design["wide"]["days"][0]))
    p = (basis.printed if filled else basis.pair)(perpetual[perpetual.index >= first], spot[spot.index >= first], rate[rate.index >= first], multiple)
    steps = sum(board.steps(own, rate, "1D", ())["tick"] for own in (perpetual, spot)).ffill()
    today = (p.hours - pd.Timedelta(minutes=1)).floor("D")  # what is known in the last hour of a day belongs to that day
    days = today.unique()
    steps = steps.reindex(days, method="ffill")
    cost = {client: one_way(client, days, steps, study.design["costs"]["extra_bp"]).reindex(today).to_numpy() for client in ("regular", "best")}
    bill = bills(study, limits).reindex(today, method="ffill").to_numpy()
    at = basis.carried_out(p, 0)
    rho = basis.deviation(at.perpetual, at.spot, bill, study.design["rule"]["clamp"], study.design["rule"]["interest"])
    return Coin(p, bill, rho, cost["regular"], cost["best"], basis.pushed(perpetual, p) if symbol in symbols(study) and not filled else None)


def paper_cost(study) -> float:
    return (study.design["paper_costs"]["spot"] + study.design["paper_costs"]["futures"]) / 1e4


@lru_cache(maxsize=60)
def papers_rule(study, limits: Tuple, symbol: str, cost: float, minutes: int = 0, target: float = 0.0, filled: bool = False) -> pd.DataFrame:
    """The rule of the paper for one coin when a trade in both markets costs ``cost``; it opens beyond the cost of a round trip."""
    c = coin(study, limits, symbol, filled)
    everywhere = np.ones(len(c.rho), bool)
    position = basis.rule(c.rho - target, np.full(len(c.rho), 2.0 * cost * basis.PER_YEAR), everywhere)
    return study.visible(basis.earn(c.pair, position, minutes, c.bill, np.full(len(c.rho), cost)))  # midnight belongs to the next day


class Contract(NamedTuple):
    """What is kept of each of the 30 contracts of a list."""

    taken: Dict[Tuple[int, str], pd.DataFrame]  # by minutes waited and client: the hours with a position of the version that can be traded
    days: pd.DataFrame  # ``gap``, ``cost`` of a round trip and ``net`` of the paper's rule at the paper's fees, by day


@lru_cache(maxsize=200)
def contract(study, limits: Tuple, symbol: str) -> Contract:
    """
    The paper's rule with the costs of a client who takes the price; only the side that buys the coin, opened only while on the list.
    """
    c, chosen = coin(study, limits, symbol), lists(study, limits)
    allowed = chosen[symbol].astype(float).reindex(c.pair.hours, method="ffill").fillna(0.0).to_numpy() > 0
    wanted = [(minutes, "regular") for minutes in study.design["rule"]["minutes"]] + [(study.design["costs"]["minutes"], "best")]
    taken = {}
    for minutes, client in wanted:
        cost = c.taker if client == "regular" else c.best
        position = basis.rule(c.rho, 2.0 * cost * basis.PER_YEAR, allowed, both_sides=False)
        if c.pair.hours[-1] < last_day(study, limits) - pd.Timedelta(days=1):
            position[-6:] = 0.0  # delisted: leave six hours before the last price, which nobody could count on
        result = study.visible(basis.earn(c.pair, position, minutes, c.bill, np.nan_to_num(cost)))
        taken[minutes, client] = result[result["position"] != 0]
    hours = pd.DataFrame({"gap": np.abs(c.rho), "cost": 2.0 * c.taker}, index=c.pair.hours - pd.Timedelta(minutes=1))
    days = hours.groupby(hours.index.floor("D")).mean()
    days["net"] = by_day(papers_rule(study, limits, symbol, paper_cost(study)), ["net"])["net"]
    return Contract(taken, days)


def by_day(result: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    return result.groupby(result.index.floor("D"))[columns].sum()


def average(parts: Dict[str, pd.Series]) -> pd.Series:
    """Average over the coins that exist on a day."""
    return pd.DataFrame(parts).mean(axis=1)


def group(study, minutes: int, client: str = "regular") -> pd.DataFrame:
    """The version that can be traded: every contract on the list has the same share of the money, used or not."""
    limits, count = study.limits, study.design["wide"]["count"]
    parts = [by_day(contract(study, limits, symbol).taken[minutes, client], PARTS) for symbol in lists(study, limits).columns]
    days = pd.date_range(study.design["wide"]["days"][0], contract(study, limits, "BTCUSDT").days.index[-1])
    return sum(part.reindex(days, fill_value=0.0) for part in parts) / count


PARTS = ["price", "funding", "interest", "gross", "cost", "net"]


# ---------------------------------------------------------------- effects


def sharpe_effect(id: str, result: pd.Series) -> Effect:
    """
    Yearly Sharpe ratio of hourly results, hours without a position included as zero.

    The paper takes only the hours with a position and multiplies by the root of their number in a year. That is the same number up to
    the square of an hourly Sharpe ratio, and this version keeps the hours in their order for the error.
    """
    values = result.to_numpy()

    def estimate(mask: Mask) -> Optional[Test]:
        own = values[mask]
        return stats.sharpe_test(own, YEAR) if (own != 0).sum() > 100 else None

    return Effect(id, pd.DatetimeIndex(result.index), estimate)


def effects(study) -> List[Effect]:
    limits, cost, names = study.limits, paper_cost(study), symbols(study)
    high = {s: papers_rule(study, limits, s, cost, filled=True) for s in names}
    free = papers_rule(study, limits, "BTCUSDT", 0.0, filled=True)
    five = average({s: by_day(own, ["net"])["net"] for s, own in high.items()})
    gap = average({s: distance(study, limits, s) for s in names})
    orders = pd.concat([coin(study, limits, s).pushed.assign(coin=s) for s in names]).sort_index(kind="stable")
    moments = pd.DatetimeIndex(orders.index.unique())

    def slope(mask: Mask) -> Optional[Test]:
        own = orders[orders.index.isin(moments[mask])]
        if len(own) < 500:
            return None
        top, bottom, _ = basis.panel_sums(*(own[name].to_numpy() for name in ("change", "orders", "start", "coin")), own.index.to_numpy())
        return stats.ratio_test(top, bottom)

    taker = group(study, study.design["costs"]["minutes"])
    return [sharpe_effect("high", high["BTCUSDT"]["net"]), sharpe_effect("free", free["gross"]),
            mean_effect("five", five, scale=36500.0), mean_effect("gap", gap, scale=100.0), Effect("pushed", moments, slope),
            mean_effect("taker", taker["gross"], taker["net"], scale=36500.0)]


def distance(study, limits: Tuple, symbol: str) -> pd.Series:
    """Average size of the distance from the fair price on each day."""
    c = coin(study, limits, symbol, filled=True)
    own = pd.Series(np.abs(c.rho), index=c.pair.hours - pd.Timedelta(minutes=1))
    return own.groupby(own.index.floor("D")).mean()


# ----------------------------------------------------------------- tables


def tables(study) -> Dict[str, pd.DataFrame]:
    found = {"paper": paper_table(study), "horizon": horizon_table(study), "delay": delay_table(study), "calendar": calendar_table(study),
             "contracts": contract_table(study), "clients": client_table(study), "margin": margin_table(study), "sides": side_table(study),
             "pushed": pushed_table(study), "target": target_table(study), "each": each_table(study)}
    ledger.shorten()
    return found


def windows(study, index: pd.DatetimeIndex) -> Dict[str, Mask]:
    late = np.asarray(index > study.sample[1])
    return {"in sample": ~late, **({"later": late} if late.any() else {})}


def cut(study, table: pd.DataFrame, name: str) -> pd.DataFrame:
    return table[(table.index <= study.sample[1]) == (name == "in sample")]


def yearly(x: pd.Series) -> float:
    return 100.0 * YEAR * x.mean() if len(x) else np.nan


def ratio(x: pd.Series) -> float:
    return stats.sharpe(x, YEAR) if len(x) > 1 and x.std() > 0 else np.nan


def paper_table(study) -> pd.DataFrame:
    """
    The paper's own sample, coin by coin. Three variants show what the numbers hang on.

    "Closing free" leaves out the cost of the second half of each round trip. "Both markets open" compares only prices of candles in
    which both markets traded. "Daily" adds up the hours of a day before the Sharpe ratio is taken.
    """
    rows, printed, cost = [], study.design["published"], paper_cost(study)
    for symbol, name in symbols(study).items():
        def own(c: float, filled: bool = True) -> pd.DataFrame:
            found = papers_rule(study, study.limits, symbol, c, filled=filled)
            return found[found.index <= study.sample[1]]

        free, high, both = own(0.0), own(cost), own(cost, filled=False)
        gap = distance(study, study.limits, symbol)
        half = high["net"] + cost * (high["cost"] > 0) * (~high["opened"] | (high["cost"] > 1.5 * cost))
        rows.append({"Coin": name, "Gap (paper)": printed["gap"][name], "Gap": 100.0 * gap[gap.index <= study.sample[1]].mean(),
                     "Without costs (paper)": printed["free_return"][name], "Without costs": yearly(free["gross"]),
                     "After fees (paper)": printed["high_return"][name], "After fees": yearly(high["net"]), "… if closing were free": yearly(half),
                     "Sharpe (paper)": printed["high"][name], "Sharpe": ratio(high["net"]), "… both markets open": ratio(both["net"]),
                     "… of daily results": stats.sharpe(high["net"].groupby(high.index.floor("D")).sum(), 365),
                     "Sharpe without costs (paper)": printed["free"][name], "Sharpe without costs": ratio(free["gross"]),
                     "Hours open (paper)": printed["hours"][name], "Hours open": (high["position"] != 0).sum() / high["opened"].sum()})
    return pd.DataFrame(rows)


def horizon_table(study) -> pd.DataFrame:
    """Every opening of the rule at the fees of the paper, all five coins, kept for a fixed time; basis points before costs."""
    cost, rows = paper_cost(study), []
    for hours in study.design["rule"]["hold_hours"]:
        parts = {}
        for minutes in (0, 5):
            found = []
            for symbol in symbols(study):
                c = coin(study, study.limits, symbol)
                position = basis.rule(c.rho, np.full(len(c.rho), 2.0 * cost * basis.PER_YEAR), np.ones(len(c.rho), bool))
                found.append(basis.held_for(c.pair, position, hours, minutes))
            parts[minutes] = pd.concat(found) * 1e4
        for name, own in windows(study, parts[0].index).items():
            late = parts[5][windows(study, parts[5].index)[name]]
            now = parts[0][own]
            rows.append({"Days": name, "Hours held": hours, "Openings": len(now), "Price bp": now["price"].mean(), "Funding bp": now["funding"].mean(),
                         "Together bp": now.sum(axis=1).mean(), "Together five minutes late bp": late.sum(axis=1).mean()})
    return pd.DataFrame(rows).sort_values("Days", kind="stable")


def delay_table(study) -> pd.DataFrame:
    """What waiting between the signal and the trade costs."""
    rows, cost = [], paper_cost(study)
    for minutes in study.design["rule"]["minutes"]:
        free, high = ({s: papers_rule(study, study.limits, s, c, minutes) for s in symbols(study)} for c in (0.0, cost))
        taker = group(study, minutes)
        for name in windows(study, taker.index):
            rows.append({"Days": name, "Minutes waited": minutes,
                         "Without costs %": np.mean([yearly(cut(study, own, name)["gross"]) for own in free.values()]),
                         "Maker fees %": np.mean([yearly(cut(study, own, name)["net"]) for own in high.values()]),
                         "Sharpe of Bitcoin": ratio(cut(study, high["BTCUSDT"], name)["net"]),
                         "At market prices before costs %": 36500.0 * cut(study, taker, name)["gross"].mean(),
                         "At market prices after costs %": 36500.0 * cut(study, taker, name)["net"].mean()})
    return pd.DataFrame(rows).sort_values("Days", kind="stable")


def calendar_table(study) -> pd.DataFrame:
    limits, names, cost = study.limits, symbols(study), paper_cost(study)
    free, high = ({s: papers_rule(study, limits, s, c) for s in names} for c in (0.0, cost))
    gaps = average({s: distance(study, limits, s) for s in names})
    taker, printed = group(study, study.design["costs"]["minutes"]), study.design["published"]["years"]
    rows = []
    for year in sorted(set(free["BTCUSDT"].index.year)):
        def within(x):
            return x[x.index.year == year]

        bitcoin, late = within(free["BTCUSDT"]), within(high["BTCUSDT"])
        rows.append({"Year": year, "Gap": 100.0 * within(gaps).mean(), "Bitcoin without costs (paper)": printed.get(str(year)),
                     "Bitcoin without costs": yearly(bitcoin["gross"]), "… from funding": yearly(bitcoin["funding"]),
                     "Bitcoin with maker fees": yearly(late["net"]), "Sharpe of Bitcoin with maker fees": ratio(late["net"]),
                     "Five coins with maker fees": np.mean([yearly(within(own["net"])) for own in high.values()]),
                     "At market prices before costs": 36500.0 * within(taker["gross"]).mean(), "At market prices after costs": 36500.0 * within(taker["net"]).mean()})
    return pd.DataFrame(rows)


def contract_table(study) -> pd.DataFrame:
    """From the most to the least traded, by the place on the last list that has the contract; averages over all days of all contracts."""
    limits, minutes, rows = study.limits, study.design["costs"]["minutes"], []
    value = board.board(study, "1D", fields=("value",)).value.rolling(30, min_periods=30).mean()
    for name in windows(study, contract(study, limits, "BTCUSDT").days.index):
        chosen = lists_of(study, name)
        place = value.reindex(chosen.index)[chosen.columns].where(chosen).rank(axis=1, ascending=False).ffill().iloc[-1]
        top = place.index.isin(["BTCUSDT", "ETHUSDT"])
        groups = {"Bitcoin and Ether": top, "other places up to 10": (place <= 10) & ~top, "places 11 to 20": (place > 10) & (place <= 20), "places 21 to 30": place > 20}
        for label, members in groups.items():
            own = [contract(study, limits, symbol) for symbol in place.index[members]]
            days, taken = ([part for x in own if len(part := cut(study, get(x), name))] for get in (lambda x: x.days, lambda x: x.taken[minutes, "regular"]))
            opened, every = sum(x["opened"].sum() for x in taken), pd.concat(days)
            rows.append({"Days": name, "Contracts": label, "Number": len(days), "Gap": 100.0 * every["gap"].mean(),
                         "Maker fees %": 36500.0 * every["net"].mean(),
                         "Round trip at market prices bp": 1e4 * every["cost"].mean(), "Trades": opened,
                         **{f"{title} bp per trade": 1e4 * sum(x[key].sum() for x in taken) / opened if opened else np.nan
                            for title, key in (("Before costs", "gross"), ("After costs", "net"))}})
    return pd.DataFrame(rows)


def each_table(study) -> pd.DataFrame:
    """Every contract of the lists alone, in shares of a position; ``best hour`` is the largest gain of one hour at market prices."""
    rows, minutes = [], study.design["costs"]["minutes"]
    for name in windows(study, contract(study, study.limits, "BTCUSDT").days.index):
        for symbol in lists_of(study, name).columns:
            found = contract(study, study.limits, symbol)
            days, taken = cut(study, found.days, name), cut(study, found.taken[minutes, "regular"], name)
            if len(days):
                rows.append({"Days": name, "Contract": symbol, "Number of days": len(days), "Gap": 100.0 * days["gap"].mean(),
                             "Maker fees %": 36500.0 * days["net"].mean(), "Round trip at market prices bp": 1e4 * days["cost"].mean(),
                             "Trades": taken["opened"].sum(), "Net % of a position": 100.0 * taken["net"].sum(),
                             "From funding %": 100.0 * taken["funding"].sum(), "Best hour %": 100.0 * max(taken["net"].max(), 0.0) if len(taken) else 0.0})
    return pd.DataFrame(rows)


def client_table(study) -> pd.DataFrame:
    """Who can earn it: the fees of the paper, or orders at the market of the best public and of a regular client."""
    rows, minutes, limits, wide = [], study.design["costs"]["minutes"], study.limits, study.design["wide"]
    members, five = list(lists(study, limits).columns), list(symbols(study))
    kinds = {"maker, fees of the paper, every order filled": (lambda s: papers_rule(study, limits, s, paper_cost(study)), five, len(five)),
             "at the market, best public client": (lambda s: contract(study, limits, s).taken[minutes, "best"], members, wide["count"]),
             "at the market, regular client": (lambda s: contract(study, limits, s).taken[minutes, "regular"], members, wide["count"])}
    days = contract(study, limits, "BTCUSDT").days.index
    for label, (get, names, share) in kinds.items():
        for name, mask in windows(study, days).items():
            begin = days[mask][0] if share == len(five) else max(days[mask][0], pd.Timestamp(wide["days"][0]))
            years = (days[mask][-1] - begin + pd.Timedelta(days=1)) / pd.Timedelta(days=365)
            own = pd.concat([cut(study, get(symbol), name) for symbol in names])
            done = own["opened"].sum()
            rows.append({"Days": name, "Client": label, "Trades per year": done / years,
                         **{title: 1e4 * own[key].sum() / done if done else np.nan for title, key in
                            (("Price bp", "price"), ("Funding bp", "funding"), ("Interest bp", "interest"), ("Cost bp", "cost"), ("Net bp per trade", "net"))},
                         "Net % per year": 100.0 * own["net"].sum() / share / years})
    return pd.DataFrame(rows).sort_values("Days", kind="stable")


def margin_table(study) -> pd.DataFrame:
    """What an open position went through before the prices met, at the fees of the paper."""
    rows = []
    for symbol, name in symbols(study).items():
        c, result = coin(study, study.limits, symbol), papers_rule(study, study.limits, symbol, paper_cost(study))
        for days, mask in windows(study, result.index).items():
            own = basis.trades(c.pair, result[mask])
            rows.append({"Days": days, "Coin": name, "Trades": len(own), "Median hours": own["hours"].median(), "Longest in days": own["hours"].max() / 24.0,
                         "Loss-making trades %": 100.0 * (own["net"] < 0).mean(), "Worst loss while open %": -100.0 * own["worst"].min(),
                         "Worst move of the price against the perpetual %": 100.0 * own["against"].max(),
                         "Trades with a move beyond 20% (%)": 100.0 * (own["against"] > 0.2).mean()})
    return pd.DataFrame(rows).sort_values("Days", kind="stable")


def side_table(study) -> pd.DataFrame:
    """Which side pays: the perpetual dearer or cheaper than fair, at the fees of the paper, average of the five coins."""
    rows, results = [], {s: papers_rule(study, study.limits, s, paper_cost(study)) for s in symbols(study)}
    for days in windows(study, results["BTCUSDT"].index):
        for label, sign in (("perpetual too dear: sold", 1.0), ("perpetual too cheap: bought", -1.0)):
            own = [cut(study, x, days) for x in results.values()]
            rows.append({"Days": days, "Side": label, "Share of the hours %": 100.0 * np.mean([(x["position"] == sign).mean() for x in own]),
                         **{f"{key} % per year".capitalize(): np.mean([yearly(x[key].where(x["position"] == sign, 0.0)) for x in own])
                            for key in ("price", "funding", "interest", "cost", "net")}})
    return pd.DataFrame(rows)


def pushed_table(study) -> pd.DataFrame:
    """Table 12 of the paper, and the same slopes when the gap at the start may explain a part of its own change."""
    own = pd.concat([coin(study, study.limits, s).pushed.assign(coin=s) for s in symbols(study)])
    rows = []
    for days, mask in windows(study, own.index).items():
        part = own[mask]
        values = [part[name].to_numpy() for name in ("change", "orders", "start", "coin")] + [part.index.to_numpy()]
        slopes, given = (basis.panel_sums(*values, given_start=known)[2] for known in (False, True))
        for k, (label, paper, start) in enumerate((("narrow", 0.031, 2.47), ("middle", 0.022, 5.53), ("wide", 0.094, 12.05))):
            rows.append({"Days": days, "Gap at the start": label, "Distance bp (paper)": start, "Distance bp": slopes["distance"][k],
                         "Slope (paper)": paper, "Slope": slopes["slope"][k], "Slope given the gap": given["slope"][k]})
    return pd.DataFrame(rows)


def target_table(study) -> pd.DataFrame:
    """Figure 6: where the prices meet. The rule without costs for Bitcoin when it trades against the distance from another target."""
    rows = []
    for target in (-54.75, -25.0, 0.0, 25.0, 54.75, 80.0):
        own = papers_rule(study, study.limits, "BTCUSDT", 0.0, 0, target / 100.0)["gross"]
        rows.append({"Target % per year": target, **{f"Sharpe {days}": ratio(own[mask]) for days, mask in windows(study, own.index).items()}})
    return pd.DataFrame(rows)
