"""
The market maker of Cartea, Donnelly and Jaimungal on one contract and day: count, solve, trade.

Time runs in steps of 0.1 s. ``counts`` reduces a day to what the model needs, ``solve`` finds the best quotes (equation 12 of
the paper, step by step backwards), ``trade`` runs them through a later day in 48 sessions of half an hour that end without
a position. Profits are in basis points of the price at the start of the session, for orders of one unit.
"""

from typing import Any, Dict, List, Mapping, NamedTuple, Sequence
from zlib import crc32

import numpy as np
import pandas as pd

from paperlab import arena, books, sources

SESSION = 18_000  # steps in half an hour
SESSIONS = 48
SPREADS = 2  # one step of the price, or more
FINE = 5  # imbalance states that are counted
QUIET, BOUGHT, SOLD, BOTH = range(4)  # which market orders came in a step
CAP = 500.0  # bp for closing 400,000 dollars when the 200 best levels do not hold so much
RULES = arena.FILLS
SETTLED = 1e-7  # price steps
KNOWN_SESSION = 0.5  # share of a session in which the book must be good


def price_step(m: arena.Market) -> float:
    """The price step in basis points of the first price of the day."""
    good = np.flatnonzero(m.good)
    return arena.tick(m) / m.mid[good[0]] * 1e4 if len(good) else np.nan


def imbalance_state(m: arena.Market, states: int) -> np.ndarray:
    """0 (nearly all size waits on the ask) to ``states`` - 1 (on the bid): equal parts of the range from -1 to 1."""
    rho = np.nan_to_num(arena.imbalance(m))
    return np.clip(np.floor((rho + 1.0) / 2.0 * states), 0, states - 1).astype(int)


def imbalance_signal(m: arena.Market) -> np.ndarray:
    """The measure of the paper, equation (1), for the yardstick."""
    return arena.imbalance(m)


def spread_state(m: arena.Market) -> np.ndarray:
    return np.where(np.round((m.ask - m.bid) / arena.tick(m)) <= 1, 0, 1)


# ------------------------------------------------------------------------- the model


def counts(m: arena.Market, orders: pd.DataFrame) -> pd.DataFrame:
    """
    One row per number of imbalance states, state, kind of step and next state: ``n`` steps, ``dy`` sum of their mid-price changes in price steps.

    ``orders`` are the market orders of the day. ``hits`` and ``emptied`` (on the rows with kind -1) count, by imbalance state, those that met
    the best ask or bid and those as large as everything that waited there: the least chance of a fill, equation (17).
    """
    step = arena.tick(m)
    buys, sells = (m.table[f"{side}_orders"].to_numpy() > 0 for side in ("buy", "sell"))
    kind = np.where(buys & sells, BOTH, np.where(buys, BOUGHT, np.where(sells, SOLD, QUIET)))[1:]
    dy, used = np.diff(m.mid) / step, m.good[:-1] & m.good[1:]
    parts = []
    for states in (1, 3, FINE):
        state = imbalance_state(m, states) + states * spread_state(m)
        size = states * SPREADS
        cell = np.ravel_multi_index((kind[used], state[:-1][used], state[1:][used]), (4, size, size))
        n, total = np.bincount(cell, minlength=4 * size**2), np.bincount(cell, dy[used], minlength=4 * size**2)
        there = np.flatnonzero(n)
        k, now, after = np.unravel_index(there, (4, size, size))
        parts.append(pd.DataFrame({"state": now, "kind": k, "next": after, "n": n[there], "dy": total[there], "states": states}))
    rho = (orders["bid_size"] - orders["ask_size"]) / (orders["bid_size"] + orders["ask_size"])
    known = rho.notna()
    z = np.clip(np.floor((rho[known] + 1.0) / 2.0 * FINE), 0, FINE - 1).astype(int)
    side, size = orders["side"][known], orders["size"][known]
    whole = size >= np.where(side > 0, orders["ask_size"][known], orders["bid_size"][known])
    own = np.where(side > 0, z, FINE - 1 - z)  # seen from the ask; a sell order in state z is the mirror image
    hit = pd.DataFrame({"state": own, "emptied": whole.astype(float)}).groupby("state")["emptied"].agg(hits="size", emptied="sum")
    parts.append(hit.reset_index().assign(states=FINE, kind=-1, next=0))
    return pd.concat(parts, ignore_index=True).fillna(0.0)


class Model(NamedTuple):
    """Per state: chance of each kind of step, expected price change in it and chances of the next state."""

    chance: np.ndarray  # (4, states)
    move: np.ndarray  # (4, states)
    after: np.ndarray  # (4, states, states)


def model(days: Sequence[pd.DataFrame], states: int) -> Model:
    """Equations (14a) to (14f): the counts of earlier days, where buying in a state is the mirror image of selling in the opposite one."""
    size = states * SPREADS
    n, dy = np.zeros((4, size, size)), np.zeros((4, size))
    for day in days:
        own = day[(day["states"] == states) & (day["kind"] >= 0)]
        np.add.at(n, (own["kind"].astype(int), own["state"].astype(int), own["next"].astype(int)), own["n"])
        np.add.at(dy, (own["kind"].astype(int), own["state"].astype(int)), own["dy"])
    mirror = np.array([states - 1 - k % states + states * (k // states) for k in range(size)])
    swap = [QUIET, SOLD, BOUGHT, BOTH]
    n = n + n[swap][:, mirror][:, :, mirror]
    dy = dy - dy[swap][:, mirror]
    seen = n.sum(axis=2)
    after = np.where(seen[:, :, None] > 0, n / np.maximum(seen, 1)[:, :, None], np.eye(size))
    total = seen.sum(axis=0)
    chance = np.where(total > 0, seen / np.maximum(total, 1), np.array([1.0, 0, 0, 0])[:, None])  # a state never seen: nothing happens
    return Model(chance, dy / np.maximum(seen, 1), after)


def least_fill(days: Sequence[pd.DataFrame]) -> np.ndarray:
    """Equation (17): by imbalance state, the part of the buy orders that took the whole first queue of the ask."""
    rows = pd.concat([day[day["kind"] == -1] for day in days]).groupby("state")[["hits", "emptied"]].sum().reindex(range(FINE), fill_value=0)
    return (rows["emptied"] / rows["hits"].clip(lower=1)).to_numpy()


def solve(known: Model, penalty: float, limit: int, length: int = SESSION, keep: int = 10) -> np.ndarray:
    """
    Quotes of the best rule: ``out[k, side, q + limit, state]`` for the steps from k * ``keep`` on; side 0 is the bid, 1 the ask.

    ``penalty`` is in price steps per second for one unit held, times the square of the units. The value h of equation (12) is
    found backwards from the end, where units left are sold at the best price: h = -|q| times half of the spread. An order
    counts as filled whenever a market order of the other side comes in the step.
    """
    size = known.chance.shape[1]
    q = np.arange(-limit, limit + 1)[:, None]
    half = np.repeat([0.5, 1.0], size // SPREADS)
    chance, drift = known.chance, known.chance * known.move
    onward = [(known.after[c] * chance[c][:, None]).T for c in range(4)]
    h = -np.abs(q) * half
    fixed = -penalty / arena.SECOND * q**2 + q * drift.sum(axis=0)
    out = np.zeros((-(-length // keep), 2, len(q), size), dtype=bool)
    nothing = np.full((1, size), -np.inf)

    def less(x: np.ndarray) -> np.ndarray:  # value after selling one unit
        return np.concatenate([nothing, x[:-1]])

    def more(x: np.ndarray) -> np.ndarray:
        return np.concatenate([x[1:], nothing])

    for k in range(length - 1, -1, -1):
        quiet, bought, sold, both = (h @ onward[c] for c in range(4))
        ask = chance[BOUGHT] * half - drift[BOUGHT] + less(bought)
        bid = chance[SOLD] * half + drift[SOLD] + more(sold)
        none = bought + sold + both
        only_ask = ask + sold + chance[BOTH] * half - drift[BOTH] + less(both)
        only_bid = bid + bought + chance[BOTH] * half + drift[BOTH] + more(both)
        two = ask + bid + 2.0 * chance[BOTH] * half + both
        best = np.maximum(np.maximum(none, only_ask), np.maximum(only_bid, two))
        if k % keep == 0:
            some = best > none + 1e-12  # a quote that adds nothing is not sent
            out[k // keep, 0] = some & ((only_bid >= best) | (two >= best))
            out[k // keep, 1] = some & ((only_ask >= best) | (two >= best)) & ~((only_bid >= best) & (two < best))
        new = fixed + quiet + best
        if k % keep == 0:
            change = new - h
            spread = change.max() - change.min()
            if spread < SETTLED:  # from here back every step adds the same to all values, so the quotes stay as they are
                out[:k // keep] = out[k // keep]
                break
        h = new
    return out


def always(limit: int, size: int, length: int = SESSION, keep: int = 10) -> np.ndarray:
    """The naive rule of section 2.1: both quotes, always, as far as the limit allows."""
    out = np.ones((-(-length // keep), 2, 2 * limit + 1, size), dtype=bool)
    out[:, 0, -1] = out[:, 1, 0] = False
    return out


# ------------------------------------------------------------------------- the trading


class Rule(NamedTuple):
    """One trader: when he quotes, and how his orders are filled."""

    name: str
    quotes: np.ndarray  # from ``solve`` or ``always``
    states: int
    fill: str  # 'certain', 'random' (both as in the paper, without delay), or one of arena.FILLS with a delay of 0.1 s


def sessions(values: np.ndarray, length: int = SESSION) -> np.ndarray:
    """One row per step and one column per session."""
    return np.ascontiguousarray(np.asarray(values).reshape(-1, length).T)


def trade(m: arena.Market, rules: List[Rule], least: np.ndarray, seed: int, length: int = SESSION) -> pd.DataFrame:
    """
    One row per rule and session: ``fills``, ``earned`` (half-spreads at the time of the quotes), ``profit`` with units left at the
    mid-price, ``left`` units at the end, ``half`` the cost of closing them at the best price and ``close`` through the book, each unit
    10,000 dollars. ``known`` tells whether the book was good for at least half of the session.

    Paper: a quote decided on the book of row k at its best price is filled by a market order of row k + 1. One unit per step and side.
    With queues: the decision of row k reaches the exchange at row k + 1 with the best price of row k (refused if it would trade at
    once), and the trades of row k + 2 are the first to meet it. It stays until the rule withdraws it or the best price moves; then
    it starts again at the end of the queue. The fill rules are those of ``arena.rest``.
    """
    paper = [r for r in rules if r.fill not in RULES]
    waiting = [r for r in rules if r.fill in RULES]
    parts = [run(m, group, least, seed, length) for run, group in ((_paper, paper), (_queues, waiting)) if group]
    return pd.concat(parts, ignore_index=True)


def _board(m: arena.Market, rules: List[Rule], length: int) -> tuple:
    """Everything that both simulations look up: good books, states by step, rule and session, quotes by rule, and the widest limit."""
    good = sessions(m.good, length)
    wide, by_states = spread_state(m), {}
    for r in rules:
        if r.states not in by_states:
            by_states[r.states] = sessions(imbalance_state(m, r.states) + r.states * wide, length)
    state = np.stack([by_states[r.states] for r in rules], axis=1)
    limit = np.array([(r.quotes.shape[2] - 1) // 2 for r in rules])
    size = max(r.quotes.shape[3] for r in rules)
    quotes = np.zeros((len(rules), rules[0].quotes.shape[0], 2, 2 * limit.max() + 1, size), dtype=bool)
    for i, r in enumerate(rules):
        quotes[i, :, :, limit.max() - limit[i]:limit.max() + limit[i] + 1, :r.quotes.shape[3]] = r.quotes
    return good, state, quotes, limit.max()


def _result(m: arena.Market, rules: List[Rule], length: int, cash: np.ndarray, q: np.ndarray, fills: np.ndarray, earned: np.ndarray) -> pd.DataFrame:
    good, bid, ask, mid = (sessions(x, length) for x in (m.good, m.bid, m.ask, m.mid))
    last = np.where(good, np.arange(length)[:, None], -1).max(axis=0)  # the last good book of the session
    first = np.where(good.any(axis=0), good.argmax(axis=0), 0)
    session, last = np.arange(good.shape[1]), np.maximum(last, 0)
    start, end = mid[first, session], mid[last, session]
    known = good.mean(axis=0) >= KNOWN_SESSION
    beyond = {}
    for side in ("bid", "ask"):
        small, large = (sessions(m.table[f"{side}_{money}"].to_numpy(float), length)[last, session] for money in ("10k", "400k"))
        beyond[side] = np.nan_to_num(small, nan=CAP), np.nan_to_num(large, nan=CAP)
    units = np.abs(q)
    part = np.clip((units - 1) / 39.0, 0.0, 1.0)  # 40 units are 400,000 dollars
    small, large = (np.where(q > 0, beyond["bid"][i], beyond["ask"][i]) for i in (0, 1))
    half = (ask[last, session] - bid[last, session]) / 2.0
    walk = (small + (np.maximum(large, small) - small) * part) / 1e4 * end
    names = np.repeat([r.name for r in rules], good.shape[1])
    ways = np.repeat([r.fill for r in rules], good.shape[1])
    scale = 1e4 / start
    return pd.DataFrame({"rule": names, "fill": ways, "session": np.tile(session, len(rules)), "known": np.tile(known, len(rules)),
                         "fills": fills.ravel(), "earned": (earned * scale).ravel(), "profit": ((cash + q * end) * scale).ravel(),
                         "left": q.ravel(), "half": (units * half * scale).ravel(), "close": (units * (half + walk) * scale).ravel()})


def _paper(m: arena.Market, rules: List[Rule], least: np.ndarray, seed: int, length: int) -> pd.DataFrame:
    good, state, quotes, limit = _board(m, rules, length)
    bid, ask = sessions(m.bid, length), sessions(m.ask, length)
    sells, buys = (sessions(m.table[f"{side}_orders"].to_numpy(), length) for side in ("sell", "buy"))
    fine = sessions(imbalance_state(m, FINE), length)
    shape = (len(rules), good.shape[1])
    q, cash, fills, earned = np.zeros(shape, int), np.zeros(shape), np.zeros(shape, int), np.zeros(shape)
    chosen, session = np.arange(shape[0])[:, None], np.arange(shape[1])
    random = np.array([r.fill == "random" for r in rules])[:, None]
    draws = np.random.default_rng(seed).random((length, 2, shape[1]))  # the same luck for all rules
    for k in range(length - 1):
        sold, bought = sells[k + 1], buys[k + 1]
        ready, luck = good[k], draws[k]
        if not (sold.any() or bought.any()):
            continue
        z = fine[k]
        chance_bid, chance_ask = 1.0 - (1.0 - least[FINE - 1 - z]) ** sold, 1.0 - (1.0 - least[z]) ** bought
        hit_bid = np.where(random, luck[0] < chance_bid, sold > 0) & ready
        hit_ask = np.where(random, luck[1] < chance_ask, bought > 0) & ready
        plan = k // 10
        now = state[k]
        filled_bid = hit_bid & quotes[chosen, plan, 0, q + limit, now]
        filled_ask = hit_ask & quotes[chosen, plan, 1, q + limit, now]
        price_bid, price_ask = bid[k], ask[k]
        half = np.nan_to_num((price_ask - price_bid) / 2.0)
        cash += np.where(filled_ask, price_ask, 0.0) - np.where(filled_bid, price_bid, 0.0)
        number = filled_bid.astype(int) + filled_ask
        q += filled_bid.astype(int) - filled_ask
        fills += number
        earned += number * half
    return _result(m, rules, length, cash, q, fills, earned)


def _queues(m: arena.Market, rules: List[Rule], least: np.ndarray, seed: int, length: int) -> pd.DataFrame:
    good, state, quotes, limit = _board(m, rules, length)
    shape = (len(rules), good.shape[1])
    q, cash, fills, earned = np.zeros(shape, int), np.zeros(shape), np.zeros(shape, int), np.zeros(shape)
    chosen, session = np.arange(shape[0])[:, None], np.arange(shape[1])
    front, middle, through = (np.array([r.fill == name for r in rules])[:, None] for name in ("front", "middle", "through"))
    by_queue = ~front & ~through
    half = sessions(np.nan_to_num((m.ask - m.bid) / 2.0), length)
    sides = []
    # prices of the ask side are turned round, so that for both sides a higher price is a better one
    for sign, own, other, size, extreme, volume in ((1, m.bid, m.ask, m.bid_size, "sell_low", "sell"),
                                                    (-1, m.ask, m.bid, m.ask_size, "buy_high", "buy")):
        reached = np.nan_to_num(sign * m.table[extreme].to_numpy(float), nan=np.inf)
        sides.append({"sign": sign, "own": sessions(sign * own, length), "other": sessions(sign * other, length),
                      "shown": sessions(size, length), "reached": sessions(reached, length),
                      "volume": sessions(m.table[volume].to_numpy(float), length), "price": np.full(shape, np.nan), "ahead": np.zeros(shape),
                      "queue": np.zeros(shape), "half": np.zeros(shape), "wanted": np.zeros(shape, bool)})
    old = np.seterr(invalid="ignore", divide="ignore")  # no order is a price of NaN: every comparison with it is false
    try:
        for k in range(length):
            ready, new_half = good[k], half[k - 1] if k else half[0]
            for s in sides:
                price, ahead, queue = s["price"], s["ahead"], s["queue"]
                best, other, shown, reached = s["own"][k], s["other"][k], s["shown"][k], s["reached"][k]
                gap = best - price
                after = np.where(gap == 0, shown, np.where(gap < 0, 0.0, np.nan))  # nan: a better price hides the queue
                hidden = after != after
                # the trades of this step meet the orders that were there before it
                filled = (reached < price) | (other <= price)
                touch = reached <= price
                if touch.any():
                    volume = np.where(touch, s["volume"][k], 0.0)
                    filled |= touch & (front | (by_queue & (volume > ahead)))
                    ahead, queue = np.maximum(ahead - volume, 0.0), np.maximum(queue - volume, 0.0)
                if filled.any():
                    q += s["sign"] * filled
                    fills += filled
                    cash -= np.where(filled, price, 0.0)
                    earned += np.where(filled, s["half"], 0.0)
                # what waits before the others, as in arena._queue
                stayed = np.minimum(after / np.maximum(queue, 1e-12), 1.0)
                share = np.where(middle & (stayed == stayed) & (ahead < np.inf), stayed, 1.0)
                ahead = np.where(hidden, ahead, np.minimum(ahead * share, after))
                queue = np.where(hidden, queue, after)
                # the decision of the step before arrives
                if k:
                    target, wanted = s["own"][k - 1], s["wanted"] & ~filled
                    keep = wanted & (price == target)
                    new = wanted & ~keep & ready & (other > target)
                    first = np.where(best == target, shown, np.where(best < target, 0.0, np.inf))
                    s["price"] = np.where(new | keep, target, np.nan)
                    ahead, queue = np.where(new, first, ahead), np.where(new, first, queue)
                    s["half"] = np.where(new, new_half, s["half"])
                s["ahead"], s["queue"] = ahead, queue
            now = quotes[chosen, k // 10, :, np.minimum(np.maximum(q + limit, 0), 2 * limit), state[k]] & ready[None, :, None]
            sides[0]["wanted"], sides[1]["wanted"] = now[:, :, 0], now[:, :, 1]
    finally:
        np.seterr(**old)
    return _result(m, rules, length, cash, q, fills, earned)


# --------------------------------------------------------------------- one day in one row


def sharpe(profits: np.ndarray, periods: float) -> float:
    """Annualised ratio of mean and standard deviation; zero for a trader who never trades, NaN with fewer than half of the sessions."""
    if len(profits) < SESSIONS / 2:
        return np.nan
    spread = profits.std(ddof=1)
    return float(profits.mean() / spread * np.sqrt(periods)) if spread > 0 else 0.0


def day(m: arena.Market, earlier: Sequence[pd.DataFrame], penalty: float, limit: int, naive_limit: int, periods: float, seed: int) -> Dict[str, float]:
    """
    All rules on one day, with the model counted on ``earlier`` days: Sharpe ratios and sums over the sessions, named rule_fill_what.

    ``n``, ``x`` and ``xx`` are the number of sessions and the sums of their profits and squared profits, to join days in one ratio.
    """
    least = least_fill(earlier)
    naive, plain, five = always(naive_limit, SPREADS), *(solve(model(earlier, n), penalty, limit) for n in (1, FINE))
    rules = [Rule("naive", naive, 1, "certain"), Rule("one", plain, 1, "certain"), Rule("five", five, FINE, "certain"), Rule("five", five, FINE, "random")]
    rules += [Rule(name, quotes, n, fill) for name, quotes, n in (("naive", naive, 1), ("five", five, FINE)) for fill in RULES]
    done, out = trade(m, rules, least, seed), {}
    for (name, fill), own in done[done["known"]].groupby(["rule", "fill"], sort=False):
        x = (own["profit"] - own["half"]).to_numpy()
        out |= {f"{name}_{fill}_sharpe": sharpe(x, periods), f"{name}_{fill}_n": len(x), f"{name}_{fill}_x": float(x.sum()), f"{name}_{fill}_xx": float(x @ x)}
        out |= {f"{name}_{fill}_{what}": float(own[what].sum()) for what in ("fills", "earned", "profit", "half", "close")}
        out[f"{name}_{fill}_left"] = float(own["left"].abs().sum())
    return out


def waiting(m: arena.Market, life: float, after: float, every: float = 1.1) -> Dict[str, float]:
    """
    Single orders at the best price of both sides, sent all the time, by the state of the book when they are sent: ``arena.rest``.

    ``state`` counts from the side of the order: 0 when its own queue is the short one, 4 when it is the long one. Per state and rule for
    the fill: ``filled`` orders, ``sum`` of their profits in basis points at the mid-price ``after`` seconds after the fill, ``known`` ones.
    """
    rows = np.arange(arena.steps(every) - 1, len(m.mid), arena.steps(every))
    z = imbalance_state(m, FINE)[rows]
    out: Dict[str, float] = {}
    parts = [arena.rest(rows, np.full(len(rows), side), m, life, 0.1, (after,)).assign(state=state) for side, state in ((1, z), (-1, FINE - 1 - z))]
    orders = pd.concat(parts, ignore_index=True)
    orders = orders[orders["known"]]
    for k in range(FINE):
        own = orders[orders["state"] == k]
        out |= {f"wait_{k}_sent": len(own), f"wait_{k}_half": float(own["half"].sum())}
        for name in RULES:
            gain = own[f"{name}_{after}"]
            out |= {f"wait_{k}_{name}_filled": int((own[name] >= 0).sum()), f"wait_{k}_{name}_sum": float(gain.sum()),
                    f"wait_{k}_{name}_known": int(gain.notna().sum())}
    return out


def counted(symbol: str, stamp: str) -> pd.DataFrame:
    """``counts`` of a day, kept, with the price step in dollars and in basis points."""
    def make() -> pd.DataFrame:
        m = arena.market(symbol, stamp)
        return counts(m, books.read("orders", symbol, stamp)).assign(step=arena.tick(m), step_bp=price_step(m))

    return sources.cached(f"imbalance-market-making-counts-{symbol}-{stamp}", make)


def summary(symbol: str, stamp: str, method: Mapping[str, Any]) -> pd.Series:
    """Everything the study needs of a contract and day; the rules only when enough sampled days came before."""
    before = [f"{one:%Y-%m-%d}" for one in arena.earlier(stamp, method["earlier"])]
    enough, life, after = len(before) == method["earlier"], method["life"], method["after"]
    setting = [method[name] for name in ("penalty", "limit", "naive_limit", "sessions_a_year")]

    def make() -> pd.DataFrame:
        m, today = arena.market(symbol, stamp), counted(symbol, stamp)
        out = {"step_bp": today["step_bp"].iloc[0], **waiting(m, life, after)}
        three = today[(today["states"] == 3) & (today["kind"].isin((BOUGHT, SOLD)))]
        z, bought = three["state"] % 3, three["kind"] == BOUGHT
        own, sign = np.where(bought, z, 2 - z), np.where(bought, 1.0, -1.0)
        for k in range(3):  # after a market order, seen from its side
            out[f"move_{k}"] = float((sign * three["dy"])[own == k].sum() / max(three["n"][own == k].sum(), 1))
        least = least_fill([today])
        out |= {"empties_0": least[0], "empties_4": least[FINE - 1]}
        if enough:
            known = [counted(symbol, one) for one in before]
            same = [one for one in known if np.isclose(one["step"].iloc[0], today["step"].iloc[0])]
            out |= day(m, same or known, *setting, crc32(f"{symbol} {stamp}".encode()))
        return pd.DataFrame([out])

    return sources.cached(f"imbalance-market-making-day-{symbol}-{stamp}", make).iloc[0]


def contract(symbol: str, stamps: List[str], method: Mapping[str, Any]) -> pd.DataFrame:
    """``summary`` of all days, kept in one file: a second run opens one file per contract and not two per contract and day."""
    def make() -> pd.DataFrame:
        return pd.DataFrame([summary(symbol, stamp, method) for stamp in stamps]).assign(contract=symbol, day=stamps).reset_index(drop=True)

    return sources.cached(f"imbalance-market-making-days-{symbol}", make)
