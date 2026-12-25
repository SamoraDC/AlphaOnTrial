"""The model, the best rule and the simulated queues against slow versions, on made-up markets, and the paper's own parameters."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from paperlab import arena
from paperlab.study import Study

quoting, replicate = (Study("imbalance-market-making").module(name) for name in ("quoting", "replicate"))
STEP, LENGTH = 0.1, 100


def random_market(seed: int, size: int = 300) -> arena.Market:
    """Three short sessions with holes, crossed books, two spreads and many market orders."""
    rng = np.random.default_rng(seed)
    bid = (100.0 + STEP * np.cumsum(rng.choice([-1, 0, 0, 0, 0, 0, 1], size))).round(1)
    ask = (bid + rng.choice([0.1, 0.2, 0.3], size, p=[0.85, 0.1, 0.05])).round(1)
    updates = (rng.random(size) < 0.7).astype(float)
    updates[:5] = updates[120:190] = 0
    sold, bought = rng.random(size) < 0.4, rng.random(size) < 0.4
    table = pd.DataFrame({
        "updates": updates, "bid_10k": rng.random(size), "ask_10k": rng.random(size), "bid_400k": 1 + rng.random(size), "ask_400k": 1 + rng.random(size),
        "sell": np.where(sold, rng.integers(1, 9, size), 0), "sell_low": np.where(sold, (bid - rng.choice([0, 0.1], size, p=[0.8, 0.2])).round(1), np.nan),
        "buy": np.where(bought, rng.integers(1, 9, size), 0), "buy_high": np.where(bought, (ask + rng.choice([0, 0.1], size, p=[0.8, 0.2])).round(1), np.nan),
        "sell_orders": np.where(sold, rng.integers(1, 4, size), 0), "buy_orders": np.where(bought, rng.integers(1, 4, size), 0)})
    bid_size, ask_size = rng.integers(1, 9, size).astype(float), rng.integers(1, 9, size).astype(float)
    return arena.Market("X", pd.Timestamp("2023-02-03"), "linear", bid, ask, bid_size, ask_size, (bid + ask) / 2,
                        arena.usable(bid, ask, updates), table)


def random_quotes(seed: int, limit: int, states: int) -> np.ndarray:
    out = np.random.default_rng(seed).random((LENGTH // 10, 2, 2 * limit + 1, 2 * states)) < 0.7
    out[:, 0, -1] = out[:, 1, 0] = False
    return out


def state_of(m: arena.Market, k: int, states: int) -> int:
    rho = (m.bid_size[k] - m.ask_size[k]) / (m.bid_size[k] + m.ask_size[k])
    z = next(i for i in range(states) if i == states - 1 or rho < -1 + 2 * (i + 1) / states - 1e-12)
    return z + states * (round((m.ask[k] - m.bid[k]) / STEP) > 1)


def slowly(m: arena.Market, rule, session: int, sent: dict) -> tuple:
    """Fills, cash and units of one session, order by order; ``arena.rest`` says when an order with its own life is filled."""
    start, limit, q, cash, fills, earned = session * LENGTH, (rule.quotes.shape[2] - 1) // 2, 0, 0.0, 0, 0.0
    orders, wanted = {0: None, 1: None}, {0: None, 1: None}
    for j in range(LENGTH):
        k, filled = start + j, {}
        for side, sign in ((0, 1), (1, -1)):
            order = orders[side]
            filled[side] = order is not None and order["fill"] == k
            if filled[side]:
                q, cash, fills, earned = q + sign, cash - sign * order["price"], fills + 1, earned + order["half"]
                orders[side] = None
        for side, sign in ((0, 1), (1, -1)):
            wish, wanted[side] = wanted[side], None
            order = orders[side]
            if filled[side]:
                continue
            if order is not None and wish is not None and wish == order["price"]:
                continue
            orders[side] = None
            if wish is not None:
                if (k, sign) not in sent:  # the same for all rules
                    sent[k, sign] = arena.rest(np.array([k - 1]), np.array([sign]), m, (start + LENGTH - 1 - k) / 10, 0.1, (0.1,)).iloc[0]
                if m.good[k] and not sent[k, sign]["refused"]:
                    orders[side] = {"price": wish, "fill": sent[k, sign][rule.fill], "half": (m.ask[k - 1] - m.bid[k - 1]) / 2}
        if m.good[k]:
            z = state_of(m, k, rule.states)
            for side, best in ((0, m.bid[k]), (1, m.ask[k])):
                if rule.quotes[j // 10, side, min(max(q + limit, 0), 2 * limit), z]:
                    wanted[side] = best
    return fills, cash, q, earned


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_queues_against_single_orders(seed):
    m = random_market(seed, 301)  # one more step, so that an order can live to the end of the last session
    cut = m._replace(**{name: getattr(m, name)[:300] for name in ("bid", "ask", "bid_size", "ask_size", "mid", "good")}, table=m.table[:300])
    rules = [quoting.Rule(f"r{i}", random_quotes(seed + i, 4, states), states, fill)
             for i, (states, fill) in enumerate([(1, "front"), (5, "front"), (5, "middle"), (5, "back"), (1, "through")])]
    got, sent = quoting.trade(cut, rules, np.zeros(5), 0, LENGTH), {}
    for rule in rules:
        for session in range(3):
            row = got[(got["rule"] == rule.name) & (got["session"] == session)].iloc[0]
            fills, cash, q, earned = slowly(m, rule, session, sent)
            own = np.flatnonzero(m.good[session * LENGTH:(session + 1) * LENGTH]) + session * LENGTH
            scale = 1e4 / m.mid[own[0]]
            assert (row["fills"], row["left"]) == (fills, q)
            assert np.allclose([row["profit"], row["earned"]], [(cash + q * m.mid[own[-1]]) * scale, earned * scale])
            half = abs(q) * (m.ask[own[-1]] - m.bid[own[-1]]) / 2 * scale
            assert np.isclose(row["half"], half) and row["close"] >= half
    assert got["fills"].sum() > 30


def test_every_market_order_fills_the_quote_of_the_paper():
    m = random_market(5)
    rule = quoting.Rule("r", random_quotes(9, 3, 5), 5, "certain")
    got = quoting.trade(m, [rule], np.zeros(5), 0, LENGTH)
    for session in range(3):
        q, cash, fills, start = 0, 0.0, 0, session * LENGTH
        for j in range(LENGTH - 1):
            k = start + j
            if m.good[k]:
                bid, ask = (rule.quotes[j // 10, side, q + 3, state_of(m, k, 5)] and m.table[name][k + 1] > 0 for side, name in ((0, "sell_orders"), (1, "buy_orders")))
                q, cash, fills = q + bid - ask, cash - bid * m.bid[k] + ask * m.ask[k], fills + bid + ask
        own = np.flatnonzero(m.good[start:start + LENGTH]) + start
        assert (got["fills"][session], got["left"][session]) == (fills, q)
        assert np.isclose(got["profit"][session], (cash + q * m.mid[own[-1]]) / m.mid[own[0]] * 1e4)


def test_chance_fills_as_often_as_it_should():
    m = random_market(6)
    m.table.loc[:, ["sell_orders", "buy_orders"]] = np.minimum(m.table[["sell_orders", "buy_orders"]], 1)
    all_of_them, some = (quoting.Rule("r", quoting.always(500, 2, LENGTH), 1, fill) for fill in ("certain", "random"))
    wanted = quoting.trade(m, [all_of_them], np.full(5, 0.3), 0, LENGTH)["fills"].sum() * 0.3
    found = np.mean([quoting.trade(m, [some], np.full(5, 0.3), seed, LENGTH)["fills"].sum() for seed in range(40)])
    assert abs(found - wanted) < 4 * np.sqrt(wanted * 0.7 / 40)


def test_counts_and_model():
    m = random_market(7)
    orders = pd.DataFrame({"side": [1, 1, -1, -1], "size": [5.0, 2.0, 1.0, 9.0], "bid_size": [9.0, 9.0, 1.0, np.nan], "ask_size": [1.0, 3.0, 9.0, 1.0]})
    got = quoting.counts(m, orders)
    least = quoting.least_fill([got])  # both rows with 1 to 9 against it are mirror images in state 4: 5 >= 1 and 1 >= 1; 2 < 3 in state 3
    assert least.tolist() == [0, 0, 0, 0, 1] and got.loc[got["kind"] == -1, "hits"].sum() == 3
    known = quoting.model([got], 5)
    size, n, dy = 10, np.zeros((4, 10, 10)), np.zeros((4, 10))
    for k in range(299):
        if m.good[k] and m.good[k + 1]:
            bought, sold = m.table["buy_orders"][k + 1] > 0, m.table["sell_orders"][k + 1] > 0
            kind, a, b = {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}[bought, sold], state_of(m, k, 5), state_of(m, k + 1, 5)
            other = [0, 2, 1, 3][kind]
            flip = lambda s: 4 - s % 5 + 5 * (s // 5)  # noqa: E731
            move = (m.mid[k + 1] - m.mid[k]) / STEP
            n[kind, a, b] += 1
            n[other, flip(a), flip(b)] += 1
            dy[kind, a] += move
            dy[other, flip(a)] -= move
    seen = n.sum(axis=2)
    assert np.allclose(known.chance, seen / seen.sum(axis=0))
    assert np.allclose(known.move, dy / np.maximum(seen, 1))
    assert np.allclose(known.after.sum(axis=2), 1) and np.allclose(known.after[seen > 0], n[seen > 0] / seen[seen > 0][:, None])


def value_of(quotes, known, penalty, limit, length) -> np.ndarray:
    """What given quotes earn on average, outcome by outcome; ``quotes`` None takes the best of all four choices."""
    size = known.chance.shape[1]
    half = [0.5 if s < size // 2 else 1.0 for s in range(size)]
    h = {(q, s): -abs(q) * half[s] for q in range(-limit, limit + 1) for s in range(size)}
    for k in range(length - 1, -1, -1):
        new = {}
        for q in range(-limit, limit + 1):
            for s in range(size):
                best = -np.inf
                for bid in (0, 1):
                    for ask in (0, 1):
                        if (bid and q == limit) or (ask and q == -limit) or (quotes is not None and (bid, ask) != tuple(quotes[k, :, q + limit, s].astype(int))):
                            continue
                        total = -penalty / 10 * q * q
                        for kind in range(4):
                            b, a = bid * (kind in (2, 3)), ask * (kind in (1, 3))
                            left = q + b - a
                            total += known.chance[kind, s] * ((a + b) * half[s] + left * known.move[kind, s]
                                                              + sum(known.after[kind, s, t] * h[left, t] for t in range(size)))
                        best = max(best, total)
                new[q, s] = best
        h = new
    return np.array([[h[q, s] for s in range(size)] for q in range(-limit, limit + 1)])


def test_no_choice_is_better_than_the_solution():
    known = quoting.model([quoting.counts(random_market(8), pd.DataFrame({name: [1.0] for name in ("side", "size", "bid_size", "ask_size")}))], 3)
    quotes = quoting.solve(known, 0.5, 2, 12, 1)
    assert np.allclose(value_of(quotes, known, 0.5, 2, 12), value_of(None, known, 0.5, 2, 12))
    assert 0 < quotes.mean() < 0.8  # it does choose


def test_parameters_printed_in_the_paper_give_its_figure():
    """Appendix C.1 with section 3.4: with a spread of one step the maker sells at zero inventory in a sell-heavy book and not in a buy-heavy one."""
    order, buy = np.array([1.257, 0.538, 1.257, 85.187, 23.132, 85.187]), np.array([0.038, 0.121, 0.600, 1.711, 1.188, 3.042])
    move_order, move_buy = np.array([-0.137, 0, 0.137, -0.160, 0, 0.160]), np.array([0.240, 0.306, 0.713, -0.111, 0.152, 0.469])
    after_order = np.array([[0, .73, 0, .05, .21, .01], [.5, 0, .5, 0, 0, 0], [0, .73, 0, .01, .21, .05], [.04, .01, .33, 0, .61, .01],
                            [.06, 0, .06, .44, 0, .44], [.33, .01, .04, .01, .61, 0]])
    after_buy = np.array([[.40, .36, .24, 0, 0, 0], [.01, .61, .34, 0, .02, .01], [.02, .40, .53, 0, .03, .03], [0, .33, .22, .33, .11, 0],
                          [.02, .26, .04, 0, .67, 0], [0, .69, .25, 0, 0, .06]])
    flip, dt = [2, 1, 0, 5, 4, 3], 0.002
    rows = lambda x: x / x.sum(axis=1, keepdims=True)  # noqa: E731
    sell = buy[flip]
    chance = np.array([1 - dt * (buy + sell), dt * buy, dt * sell, 0 * buy])
    stay = np.eye(6) * (chance[0] - dt * order)[:, None] + rows(after_order) * (dt * order)[:, None]
    known = quoting.Model(chance, np.array([dt * order * move_order / chance[0], move_buy, -move_buy[flip], 0 * buy]),
                          np.array([stay / chance[0][:, None], rows(after_buy), rows(after_buy)[flip][:, flip], np.eye(6)]))
    quotes = quoting.solve(known, 0.001 * dt * 10, 50, int(60 / dt), 500)[0]
    sells = [np.flatnonzero(quotes[1][:, z]).min() - 50 for z in range(3)]  # fewest units at which the ask is quoted
    assert sells[0] < 0 < sells[2] and sells[0] < sells[1] < sells[2]
    assert np.array_equal(quotes[1], quotes[0][::-1][:, flip])  # buying is the mirror image of selling


def test_sharpe_ratio():
    x = np.random.default_rng(1).normal(0.1, 1.0, 48)
    assert np.isclose(quoting.sharpe(x, 2772), x.mean() / x.std(ddof=1) * 2772**0.5)
    assert quoting.sharpe(np.zeros(48), 2772) == 0.0 and np.isnan(quoting.sharpe(x[:20], 2772))


def test_all_sessions_of_a_contract_in_one_ratio():
    x = np.random.default_rng(2).normal(0.1, 1.0, (3, 48))
    frame = pd.DataFrame({"contract": ["A", "A", "B"], "wide": True, "k_sharpe": 1.0, "k_n": 48, "k_x": x.sum(axis=1), "k_xx": (x**2).sum(axis=1)})
    study = SimpleNamespace(design={"method": {"sessions_a_year": 2772}})
    assert np.isclose(replicate.together(study, frame, "k"), (2 * quoting.sharpe(x[:2].ravel(), 2772) + quoting.sharpe(x[2], 2772)) / 3)
