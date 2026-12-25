"""The replay of the quotes, the reader of one-second candles and the tables, on made-up markets with known answers."""

import importlib.util
import math
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from paperlab import sources
from paperlab.study import Study

FILE = Path(__file__).resolve().parents[2] / "papers" / "market-making" / "replicate.py"
spec = importlib.util.spec_from_file_location("market_making", FILE)
code = importlib.util.module_from_spec(spec)
spec.loader.exec_module(code)
quotes = code.quotes
DAY, LEANS, FEES = code.DAY, {"0.1": 0.6, "0.01": 0.06, "1": 6.0}, {"any": 0.001, "best": 0.00012}
START, PRICES = pd.Timestamp("2024-02-01"), ["open", "high", "low", "close"]


def random_orders(days, seed):
    """Seconds of the paper's market around 10,000: orders know nothing about the price."""
    rng, n = np.random.default_rng(seed), days * DAY
    path = 10_000.0 + np.r_[0.0, np.where(rng.random(n) < 0.5, -0.21213, 0.21213).cumsum()]
    up, down = (np.maximum(np.log(0.7 / (1.0 - rng.random(n))), 0.0) for _ in range(2))
    return pd.DataFrame({"open": path[:-1], "high": path[:-1] + up, "low": path[:-1] - down, "close": path[1:], "trades": 1.0})


def price_only(seconds, seed, parts=20):
    """Seconds in which nobody trades at random: a quote is reached only when the price goes there."""
    path = 10_000.0 + np.random.default_rng(seed).normal(0.0, parts**-0.5, seconds * parts).cumsum().reshape(-1, parts)
    return pd.DataFrame({"open": path[:, 0], "high": path.max(axis=1), "low": path.min(axis=1), "close": path[:, -1], "trades": 1.0})


@pytest.fixture(scope="module")
def paper_like():
    return quotes.market_days(random_orders(5, 1), START, LEANS, 200, FEES)


def small_market(top, bottom, seen, end, sell_now=None):
    columns = [np.array(x, dtype=float)[:, None] for x in (seen, top, bottom)]
    never = np.full((len(seen), 1), np.inf)
    now = -never if sell_now is None else np.array(sell_now, dtype=float)[:, None]
    return quotes.Market(*columns, now, never, np.array([float(end)]))


def test_fills_and_profit_by_hand():
    # first quotes 0 -+ 1.5: sold at 1.5; then short one share, centre 1 + 0.5, quotes 1.5 -+ 1.25: bought at 0.25
    market = small_market(top=[2, 2], bottom=[-1, 0], seen=[0, 1], end=5)
    leaning = quotes.replay(market, lean=1.0, base=1.0, inventory=True)
    assert (leaning.profit[0], leaning.held[0], leaning.trades[0]) == (1.25, 0.0, 2.0)
    # one step late the dealers do not know that they sold: bid at 1 - 1.25, nothing bought
    late = quotes.replay(market, lean=1.0, base=1.0, inventory=True, late=1)
    assert (late.profit[0], late.held[0], late.trades[0]) == (1.5 - 5.0, -1.0, 1.0)
    # symmetric quotes use the average spread: 0 -+ 1.25 and 1 -+ 1.25
    plain = quotes.replay(market, lean=1.0, base=1.0, inventory=False)
    assert (plain.profit[0], plain.held[0]) == (1.25 - 5.0, -1.0)
    assert quotes.replay(market, lean=1.0, base=1.0, inventory=False, wider=1.0).trades[0] == 0


def test_an_order_beyond_the_market_trades_at_the_market():
    market = small_market(top=[2], bottom=[0], seen=[0], end=0, sell_now=[1.75])
    found = quotes.replay(market, lean=0.0, base=1.5, inventory=False)
    assert (found.profit[0], found.crossed[0]) == (1.75, 1.0)


def test_the_replay_is_the_procedure_of_the_paper():
    """Its words in dollars: with probability A exp(-k d) dt one share trades at distance d, then the price moves."""
    gamma, sigma, k, a, dt, steps, sessions = 0.1, 2.0, 1.5, 140.0, 0.005, 200, 50
    market = code.model(a * dt, k * sigma * dt**0.5, steps, sessions, np.random.default_rng(3))
    lean = gamma * sigma**2 * k
    ours = quotes.replay(market, lean, quotes.base_of(lean, (k * sigma) ** 2), inventory=True)
    rng = np.random.default_rng(3)
    ups, buys, sells = rng.random((steps, sessions)) >= 0.5, 1.0 - rng.random((steps, sessions)), 1.0 - rng.random((steps, sessions))
    for j in range(sessions):
        s, x, q = 100.0, 0.0, 0
        for i in range(steps):
            left = 1.0 - i * dt
            r = s - q * gamma * sigma**2 * left
            half = (gamma * sigma**2 * left + 2.0 / gamma * math.log(1.0 + gamma / k)) / 2.0
            ask, bid = r + half, r - half
            sold, bought = buys[i, j] < a * math.exp(-k * (ask - s)) * dt, sells[i, j] < a * math.exp(-k * (s - bid)) * dt
            x, q = x + sold * ask - bought * bid, q + int(bought) - int(sold)
            s += sigma * dt**0.5 * (1 if ups[i, j] else -1)
        assert ours.held[j] == q and ours.profit[j] / k == pytest.approx(x + q * s, abs=1e-8)


def test_symmetric_quotes_have_a_closed_form():
    chance, steps = 0.7 * np.exp(-1.118), 200
    market = code.model(0.7, 0.21213, steps, 40_000, np.random.default_rng(4))
    found = quotes.replay(market, 0.6, 0.968, inventory=False)
    assert found.trades.mean() == pytest.approx(2 * steps * chance, rel=0.005)
    assert found.held.std() == pytest.approx((2 * steps * chance * (1 - chance)) ** 0.5, rel=0.02)
    assert found.profit.mean() == pytest.approx(1.118 * found.trades.mean(), rel=0.01)


def in_dollars(bars, day, steps, lean, inventory, late, fee):
    """A second implementation of one market day, second by second with the symbols of the paper."""
    o, h, l, c = (bars[x].tolist() for x in PRICES)
    beyond, moves = [], []
    for t in range(day):
        last, seen = c[max(t - 1, 0)], c[max(t - 1 - late, 0)]
        beyond += [max(h[t], last) / seen - 1, 1 - min(l[t], last) / seen]
        if t % steps == 0:
            moves.append(c[t + steps - 1] / last - 1)
    beyond = [x for x in beyond if x > 0]
    profits, held = [], []
    for first in range(day, 2 * day, steps):
        start = c[first - 1]
        k, variance = 1 / (sum(beyond) / len(beyond) * start), sum(m * m for m in moves) / len(moves) * start**2
        gamma = lean / (k * variance)
        x, shares = 0.0, {}
        for t in range(first, first + steps):
            q, left, seen, last = shares.get(t - 1, 0), 1 - (t - first) / steps, c[t - 1 - late], c[t - 1]
            r = seen - inventory * shares.get(t - 1 - late, 0) * gamma * variance * left
            half = (gamma * variance * (left if inventory else 0.5) + 2 / gamma * math.log(1 + gamma / k)) / 2 + fee * start
            ask, bid = r + half, r - half
            if max(h[t], last) > ask:
                x, q = x + max(ask, min(last, o[t])), q - 1
            if min(l[t], last) < bid:
                x, q = x - min(bid, max(last, o[t])), q + 1
            shares[t] = q
        average_half = gamma * variance / 4 + math.log(1 + gamma / k) / gamma + fee * start
        profits.append((x + q * c[first + steps - 1]) / average_half)
        held.append(q)
    return np.mean(profits), np.std(profits, ddof=1), np.std(held, ddof=1)


@pytest.mark.parametrize("name, lean, late, fee", [("0.1", 0.6, 0, 0.0), ("1", 6.0, 0, 0.0), ("late", 0.6, 1, 0.0), ("fee-best", 0.6, 0, 0.00012)])
def test_a_second_implementation_agrees(monkeypatch, name, lean, late, fee):
    monkeypatch.setattr(quotes, "DAY", 6000)  # two short days of 30 sessions
    bars = price_only(12_000, 8, parts=5)
    bars["open"] += np.random.default_rng(9).normal(0.0, 0.3, len(bars))
    bars["high"], bars["low"] = bars[["open", "high"]].max(axis=1), bars[["open", "low"]].min(axis=1)
    fast = quotes.market_days(bars, START, LEANS, 200, FEES).iloc[0]
    for kind in ("inventory", "symmetric"):
        slow = in_dollars(bars, 6000, 200, lean, kind == "inventory", late, fee)
        assert [fast[f"{name} {kind} {what}"] for what in ("profit", "profit_sd", "held_sd")] == pytest.approx(slow, rel=1e-8)


def test_the_error_of_a_standard_deviation_with_fat_tails():
    x = np.random.default_rng(12).laplace(size=(4000, 500))
    _, (mean_error, spread_error) = code.mean_and_spread(x.ravel(), 500)
    assert mean_error == pytest.approx(x.mean(axis=1).std(), rel=0.05)
    assert spread_error == pytest.approx(x.std(axis=1).std(), rel=0.05)


def test_the_published_effects_follow_from_the_printed_tables():
    design = Study("market-making").design
    effects = {e["id"]: e.get("published") for e in design["effect"]}
    fall = lambda gamma, i: 100 * (1 - design["published"][gamma]["inventory"][i] / design["published"][gamma]["symmetric"][i])  # noqa: E731
    (spread, profit, *_), (_, plain, *_) = design["published"]["0.1"].values()
    expected = {"less_risk": fall("0.1", 2), "less_inventory": fall("0.1", 4), "profit": profit / (spread / 2),
                "given_up": (plain - profit) / (spread / 2), "less_risk_bold": fall("0.01", 2)}
    assert {k: round(v, 1) for k, v in expected.items()} == {k: v for k, v in effects.items() if v is not None}


@pytest.mark.parametrize("unit, header", [(1_000, False), (1_000_000, False), (1_000_000, True)])
def test_candles_of_the_archive(tmp_path, unit, header):
    bars = random_orders(1, 5).round(2)
    opened = (int((START - pd.Timestamp("1970-01-01")).total_seconds()) + np.arange(DAY)) * unit
    rows = pd.DataFrame({"t": opened, **{c: bars[c] for c in PRICES}, "volume": 1.0, "closed": opened + unit - 1,
                         "quote": 1.0, "n": 3, "taker": 0.5, "taker_quote": 0.5, "ignore": 0})
    rows.loc[20, [*PRICES, "n"]] = [1.0, 1.0, 1.0, 1.0, 0]  # a second without trades
    before = rows.iloc[[0]].assign(t=opened[0] - 5 * unit, close=7.0)  # belongs to the month before
    rows = pd.concat([before, rows.drop(index=[10, 11]), rows.iloc[[30]]])  # two seconds missing, one twice
    file = tmp_path / "candles.zip"
    with zipfile.ZipFile(file, "w") as archive:
        archive.writestr("candles.csv", rows.to_csv(header=header, index=False))
    found = quotes.candles(file, START, 1)
    assert len(found) == DAY and not found[PRICES].isna().any().any()
    assert np.allclose(found.drop(index=[10, 11, 20])[PRICES], bars.drop(index=[10, 11, 20])[PRICES])
    for second, last in ((10, 9), (11, 9), (20, 19)):
        assert (found.loc[second, PRICES] == bars.loc[last, "close"]).all()


def test_the_market_of_the_paper_is_recognised(paper_like):
    """Seconds made with the paper's parameters: they are measured again and give the numbers of its simulation."""
    assert len(paper_like) == 4 and paper_like.index[0] == START + pd.Timedelta(days=1)
    assert np.allclose(paper_like["arrival"], 0.7, atol=0.01) and np.allclose(paper_like["move"], 0.212, atol=0.02)
    assert np.allclose(paper_like["0.1 half_bp"], 1.118, atol=0.03)  # one hundredth of a percent of 10,000 is 1
    found = code.overview(paper_like)
    assert found["Less risk %"] == pytest.approx(51.5, abs=4) and found["Kept per trade %"] == pytest.approx(100, abs=1.5)
    assert found["Profit per session"] == pytest.approx(87, abs=2)
    assert np.allclose(paper_like[[f"after {s}" for s in quotes.AFTER]], 1.0, atol=0.02)
    assert code.fall(paper_like, "0.1", "held_sd").mean() == pytest.approx(65, abs=3)
    assert code.fall(paper_like, "0.01", "profit_sd").mean() == pytest.approx(34.5, abs=4)
    # risk aversion 1: quotes often cross the market, which pays more here than in the paper, so it is no effect of the study
    assert paper_like["1 inventory crossed"].mean() > 10 * paper_like["0.1 inventory crossed"].mean()
    assert code.fall(paper_like, "1", "profit_sd").mean() < 48


def test_quotes_reached_only_by_the_price_keep_nothing():
    found = code.overview(quotes.market_days(price_only(4 * DAY, 6), START, LEANS, 200, FEES))
    assert -40 < found["Kept per trade %"] < 2  # zero or less in the theorem; less because the price jumps over the quote
    assert found["Less risk %"] > 50


def test_a_day_without_trades_is_a_gap():
    bars = random_orders(4, 11)
    bars.loc[2 * DAY : 3 * DAY - 1, PRICES] = bars.loc[2 * DAY - 1, "close"]
    bars.loc[2 * DAY : 3 * DAY - 1, "trades"] = 0.0
    found = quotes.market_days(bars, START, LEANS, 200, FEES)
    assert list(found.index.day) == [2, 4] and found["active"].iloc[1] == 0.0


def test_a_day_uses_only_the_day_before(paper_like):
    bars = random_orders(5, 1)
    wild, last = bars.copy(), slice(4 * DAY, None)
    centre = bars.loc[last, "open"]
    wild.loc[last, "high"] = centre + 5.0 * (bars.loc[last, "high"] - centre)
    wild.loc[last, "low"] = centre - 5.0 * (centre - bars.loc[last, "low"])
    changed = quotes.market_days(wild, START, LEANS, 200, FEES)
    pd.testing.assert_frame_equal(changed.iloc[:-1], paper_like.iloc[:-1])
    assert changed["0.1 half_bp"].iloc[-1] == paper_like["0.1 half_bp"].iloc[-1]
    assert changed["0.1 symmetric trades"].iloc[-1] > 1.5 * paper_like["0.1 symmetric trades"].iloc[-1]


def test_fees_in_half_spreads():
    day = pd.DataFrame({"0.1 inventory trades": [10.0], "0.1 inventory crossed": [2.0], "0.1 inventory held": [1.0], "0.1 half_bp": [5.0]})
    assert code.fees(day, "0.1 inventory", maker=0.001, taker=0.002)[0] == pytest.approx((8 * 10 + 3 * 20) / 5)


@pytest.fixture
def study(monkeypatch):
    """The design with a seal that the test decides."""
    found = Study("market-making")
    code.load.cache_clear()
    yield lambda sealed: monkeypatch.setattr(Study, "sealed", property(lambda self: sealed)) or found
    code.load.cache_clear()


def test_a_sealed_study_reads_nothing(monkeypatch, study):
    sealed = study(True)
    for module, name in ((quotes, "fetch"), (code, "cached")):
        monkeypatch.setattr(module, name, lambda *a, **k: pytest.fail("a sealed study must not open the archive"))
    found = {e.id: e for e in code.effects(sealed)}
    assert list(found) == list(sealed.effects) and all(e.dates.max() <= sealed.sample[1] for e in found.values())
    everything = np.ones(len(found["profit"].dates), bool)
    assert found["less_risk"].estimate(everything).estimate == pytest.approx(51.5, abs=1)
    assert found["kept"].estimate(everything).estimate == pytest.approx(100, abs=1)
    assert found["profit"].net(everything) is None
    tables = code.tables(sealed)
    assert list(tables) == ["paper_tables"] and tables["paper_tables"]["Largest gap"].max() < 3


def test_the_archive_is_read_once_and_quiet_days_are_left_out(monkeypatch, tmp_path, study):
    asked, bars = [], random_orders(4, 7)
    bars.loc[: 0.6 * DAY, "trades"] = 0.0  # the first day has a trade in less than half of its seconds
    monkeypatch.setattr(sources, "CACHE", tmp_path / "raw")
    monkeypatch.setattr(quotes, "fetch", lambda url, timeout: asked.append(url))
    monkeypatch.setattr(quotes, "candles", lambda file, start, days: bars)
    for _ in range(2):
        found = code.real_days(study(False), "BTCUSDT", pd.period_range("2025-01", "2025-04", freq="M")[::3])
        assert [str(d.date()) for d in found.index] == ["2025-01-03", "2025-01-04", "2025-04-03", "2025-04-04"]
    assert [url.rsplit("/", 1)[1] for url in asked] == ["BTCUSDT-1s-2025-01.zip", "BTCUSDT-1s-2025-04.zip"]


def test_every_table_is_built_when_the_study_is_open(monkeypatch, study, paper_like):
    def made_up(study, symbol, months):
        days = pd.DatetimeIndex([d for m in months for d in pd.date_range(m.start_time + pd.Timedelta(days=1), periods=4)])
        noise = np.random.default_rng(len(symbol)).normal(1.0, 0.01, len(days))
        return pd.concat([paper_like] * len(months)).set_axis(days).mul(noise, axis=0)

    monkeypatch.setattr(code, "real_days", made_up)
    opened = study(False)
    profit = {e.id: e for e in code.effects(opened)}["profit"]
    after = np.asarray(profit.dates > opened.sample[1])
    assert profit.estimate(after).estimate == pytest.approx(87, abs=3)
    assert profit.net(after).estimate < -500  # 0.1% per trade against half-spreads of about 0.01%
    tables = code.tables(opened)
    assert list(tables) == ["paper_tables", "checks", "by_year", "after_the_trade", "fees", "assumption", "worst_days"]
    assert not any(t.isna().any().any() for t in tables.values())
    assert list(tables["checks"]["Days"]) == [144, 144, 8, 32, 32]  # 36 months of four days; two of them without fees
    assert list(tables["by_year"]["Year"]) == list(range(2018, 2027)) and len(tables["worst_days"]) == 6
    assert np.allclose(tables["assumption"]["Kept per trade %"], 100, atol=2)
    fees = tables["fees"].set_index(["Fee %", "Quotes"])["After fees (bp per trade)"]
    assert fees[(0.1, "as in the paper")] < -8 and fees[(0.012, "moved out by the fee")] > 0.5  # what the model promises
