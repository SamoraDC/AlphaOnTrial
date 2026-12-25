"""Charts that compare the studies. Each one reads its numbers from the results of the studies."""

import json
from pathlib import Path
from typing import Callable, Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from data import ROOT, Study  # noqa: E402
from paperlab.report import number  # noqa: E402

INK, MUTED, GRID, BAND, WHITE = "#191919", "#666666", "#e4e4e4", "#f3f3f3", "#ffffff"
BLUE, ORANGE, AQUA, GRAY, RED = "#257de0", "#f47230", "#00b894", "#8f8f8f", "#dc3c3d"
WIDE = 6.85  # inches: the width of the text on an A4 page
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 8, "svg.fonttype": "none", "svg.hashsalt": "alphaontrial", "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False, "ytick.major.size": 0, "xtick.major.size": 0})


# the signals of the order book studies in plain words
SIGNALS = {"execution-timing": "Imbalance of the two best queues, one minute", "imbalance-market-making": "Imbalance, as a market maker reads it", "imbalance-maker-taker": "Strong imbalance",
           "predictable-horizon": "Ten levels of the book, ten seconds", "next-trade-sign": "Side of the next order", "mechanical-arbitrage": "Gap between two Bitcoin futures, late contract only",
           "exploratory-latency": "Lead of another exchange", "propagator-response": "Foreseeable order flow", "bitcoin-lead-lag": "Books and trades of three markets, half a second",
           "spread-impact-volatility": "Copying the last large trade", "integrated-cross-ofi": "Order flow of eight contracts, next minute"}


def signed(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace("-", "−")


def rows_axis(axis, names: List[str]) -> None:
    axis.set_yticks(range(len(names)), names)
    axis.set_ylim(len(names) - 0.4, -0.6)
    axis.xaxis.grid(True, color=GRID, linewidth=0.6)
    axis.set_axisbelow(True)


def left_after_sample(studies: List[Study]):
    """What is left of the effect, with its 95% interval, for studies that could measure the paper's own sample."""
    found = [s for s in studies if s.decay.get("kept") is not None and s.verdict["after_sample"] not in ("nothing to follow", "too few data")]
    found.sort(key=lambda s: -s.decay["kept"])
    figure, axis = plt.subplots(figsize=(WIDE, 0.235 * len(found) + 0.75), layout="constrained")
    low_edge, high_edge = -100, 260
    axis.axvspan(100, high_edge, color=BAND, zorder=0)
    for k, s in enumerate(found):
        kept, interval = 100 * s.decay["kept"], s.decay.get("kept_interval")
        if interval:
            low, high = (100 * x if isinstance(x, (int, float)) else high_edge * 2 for x in interval)
            a, b = max(low, low_edge), min(high, high_edge)
            axis.plot([a, b], [k, k], color=BLUE, linewidth=1.6, alpha=0.45, solid_capstyle="butt")
            for edge, beyond in ((low_edge, low < low_edge), (high_edge, high > high_edge)):
                if beyond:
                    axis.plot(edge, k, marker="<" if edge == low_edge else ">", color=BLUE, alpha=0.6, markersize=4, clip_on=False)
        axis.plot(kept, k, "o", color=BLUE, markersize=6, markeredgecolor=WHITE, markeredgewidth=1.0)
        axis.text(high_edge + 8, k, f"{signed(kept, 0)}%  {s.verdict['after_sample']}", va="center", color=INK, fontsize=7.5)
    rows_axis(axis, [f"{s.name}" for s in found])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.axvline(100, color=MUTED, linewidth=0.8, linestyle=(0, (3, 2)))
    axis.set_xlim(low_edge, high_edge)
    axis.set_xticks([-100, 0, 100, 200], ["−100%", "0%: nothing", "100%: all of it", "200%"])
    return figure


def after_costs(studies: List[Study]):
    """t-value of the version that can be traded, after costs, on the later data."""
    found = [(s, s.window(effect=s.traded).get("net") or {}) for s in studies]
    found = sorted(((s, net) for s, net in found if net.get("t") is not None), key=lambda x: -x[1]["t"])
    figure, axis = plt.subplots(figsize=(WIDE, 0.168 * len(found) + 0.7), layout="constrained")
    edge = 13.0
    axis.axvspan(-2, 2, color=BAND, zorder=0)
    for k, (s, net) in enumerate(found):
        clear = net.get("clear")
        color = GRAY if not clear else BLUE if net["estimate"] > 0 else ORANGE
        x = float(np.clip(net["t"], -edge, edge))
        axis.plot([0, x], [k, k], color=color, linewidth=1.6)
        axis.plot(x, k, "o" if abs(net["t"]) <= edge else "<", color=color, markersize=5.5, markeredgecolor=WHITE, markeredgewidth=0.8)
        unit = s.unit(s.traded).replace("basis points of the value traded", "basis points per order")
        axis.text(edge + 0.8, k, number(net["estimate"]) + ("" if unit.startswith("%") else " ") + unit, va="center", fontsize=7, color=INK)
    rows_axis(axis, [s.name for s, _ in found])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlim(-edge - 0.5, edge)
    axis.set_xticks([-12, -8, -4, 0, 4, 8, 12], ["−12", "−8", "−4", "0", "4", "8", "12"])
    axis.set_xlabel("t-value of the gain after costs (between −2 and 2: may be chance)")
    return figure


def paper_to_pocket(studies: List[Study]):
    """Monthly long-short strategies: published, our sample, later, and the version that can be traded before and after costs."""
    slugs = ["short-term-reversal", "time-series-momentum", "momentum", "betting-against-beta", "long-term-reversal", "triple-momentum", "industry-momentum", "value-and-size"]
    chosen = [next(s for s in studies if s.slug == slug) for slug in slugs]
    figure, axis = plt.subplots(figsize=(WIDE, 2.9), layout="constrained")
    marks = [("published", GRAY, "o", WHITE), ("repeated by us", GRAY, "o", GRAY), ("later data", BLUE, "o", BLUE), ("later, version that can be traded", ORANGE, "D", WHITE), ("the same after costs", ORANGE, "D", ORANGE)]
    for k, s in enumerate(chosen):
        traded = s.window(effect=s.traded)
        values = [s.effects[s.main].get("published"), s.window("in_sample").get("estimate"), s.window().get("estimate"), traded.get("estimate"), traded["net"]["estimate"]]
        known = [v for v in values if v is not None]
        axis.plot([min(known), max(known)], [k, k], color=GRID, linewidth=2.2, zorder=1)
        for (label, edge, shape, fill), value in zip(marks, values):
            axis.plot(value, k, shape, color=edge, markerfacecolor=fill, markersize=6.2 if shape == "o" else 5.4, markeredgewidth=1.2 if fill == WHITE else 0.6,
                      markeredgecolor=edge if fill == WHITE else WHITE, label=label if k == 0 else None, zorder=3)
    rows_axis(axis, [s.name for s in chosen])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlabel("% per month")
    figure.legend(loc="outside upper left", ncols=5, frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.4)
    return figure


def signal_and_cost(studies: List[Study]):
    """What order book signals earn at mid-prices, 0.1 second late, and what the round trip costs."""
    rows = []
    for s in studies:
        if s.slug in SIGNALS:
            table = s.table("delay").set_index("Delay, s").loc[0.1]
            gain, after = table["At mid-prices"], table["After regular fees"]
            rows.append((SIGNALS[s.slug], gain, table["Through the book"], gain - after - table["Through the book"]))
    rows.sort(key=lambda r: -r[1])
    figure, axis = plt.subplots(figsize=(WIDE, 0.27 * len(rows) + 0.85), layout="constrained")
    for k, (_, gain, book, fees) in enumerate(rows):
        axis.barh(k, max(gain, 0.0), height=0.62, color=BLUE, label="gain at mid-prices" if k == 0 else None)
        start = 3.2
        axis.barh(k, book, left=start, height=0.62, color="#f9b48f", label="cost: walking through the book" if k == 0 else None)
        axis.barh(k, fees, left=start + book + 0.08, height=0.62, color=ORANGE, label="cost: two fees of a regular client" if k == 0 else None)
        axis.text(max(gain, 0.0) + 0.1, k, signed(gain), va="center", fontsize=7.5)
        axis.text(start + book + fees + 0.3, k, f"{book + fees:.1f}", va="center", fontsize=7.5)
    rows_axis(axis, [r[0] for r in rows])
    axis.xaxis.grid(False)
    axis.set_xticks([])
    axis.spines["bottom"].set_visible(False)
    axis.set_xlabel("basis points per round trip of 10,000 dollars, both on the same scale")
    figure.legend(loc="outside upper left", ncols=3, frameon=False, fontsize=7.5, handlelength=1.0, columnspacing=1.6)
    return figure


def resting_orders(studies: List[Study]):
    """What a filled resting order has left some seconds later, before fees."""
    by = {s.slug: s for s in studies}
    rows = [("Waiting side of all trades, one second", by["realized-spread-term"].window()), ("Best price on Binance, ten seconds", by["order-flow-imbalance"].window(effect="resting_order_loss")),
            ("End of the queue, imbalance rule, ten seconds", by["imbalance-market-making"].window(effect="resting_rule")), ("End of the queue, always quoting, one second", by["realized-spread-term"].window(effect="resting_order")),
            ("End of the queue, after a wide spread, ten seconds", by["spread-impact-volatility"].window(effect="resting")), ("End of the queue, newcomer, one second", by["negative-drift"].window(effect="newcomer"))]
    figure, axis = plt.subplots(figsize=(WIDE, 0.27 * len(rows) + 0.6), layout="constrained")
    for k, (label, window) in enumerate(rows):
        value = -abs(window["estimate"])
        half = abs(window["interval"][1] - window["interval"][0]) / 2
        axis.barh(k, value, height=0.6, color=ORANGE)
        axis.plot([value - half, value + half], [k, k], color=INK, linewidth=1.0)
        axis.text(0.04, k, signed(value), va="center", fontsize=7.5)
    rows_axis(axis, [r[0] for r in rows])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlim(-2.6, 0.35)
    axis.set_xlabel("basis points per fill, before fees; the line is the 95% interval")
    return figure


def latency(studies: List[Study]):
    """The gain on paper grows while fewer orders find the price that they saw."""
    table = next(s for s in studies if s.slug == "exploratory-latency").table("years")
    label = [h.replace(", first half", " I").replace(", second half", " II").replace("the paper's week", "paper") for h in table["Half-year"]]
    figure, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 2.2), layout="constrained")
    for axis, column, color, title, unit in ((a, "On paper, bp", BLUE, "Gain in a backtest without delay, basis points", ""), (b, "Filled %", ORANGE, "Orders that still find the price they saw, %", "%")):
        y = table[column].to_numpy(float)
        axis.plot(range(len(y)), y, color=color, linewidth=2, marker="o", markersize=4.5, markeredgecolor=WHITE)
        axis.set_xticks(range(len(y)), label, rotation=35, ha="right", fontsize=7)
        axis.set_title(title, loc="left", fontsize=8.5, color=INK, fontweight="bold")
        axis.yaxis.grid(True, color=GRID, linewidth=0.6)
        axis.set_ylim(0, max(y) * 1.22)
        axis.set_xlim(-0.6, len(y) - 0.4)
        axis.tick_params(axis="y", colors=MUTED)
        for k in (0, len(y) - 1):
            below = k == 0 and y[1] > y[0]
            axis.annotate(f"{y[k]:.3g}{unit}", (k, y[k]), xytext=(0, -13 if below else 6), textcoords="offset points", ha="center", fontsize=8)
    return figure


def final_test(studies: List[Study]):
    """The study and the last test on reserved days, side by side."""
    said = {a["question"]: a for a in json.loads((ROOT / "library/reserve/execution-timing.json").read_text())["answers"]}
    study = next(s for s in studies if s.slug == "execution-timing")
    net = study.window(effect="must_trade")["net"]
    first = {"main": net, "added": study.window(effect="beyond_waiting")["net"] if study.window(effect="beyond_waiting").get("net") else study.window(effect="beyond_waiting")}
    names = [("main", "Choosing the moment instead of the end of the minute"), ("added", "The same rule added to a waiting limit order")]
    figure, axis = plt.subplots(figsize=(WIDE, 1.85), layout="constrained")
    for k, (id, _) in enumerate(names):
        one, two = first[id], said[id]
        low, high = one["interval"] if one.get("interval") else (one["estimate"] - 2 * one["std_error"], one["estimate"] + 2 * one["std_error"])
        for offset, x, a, b, color in ((-0.2, one["estimate"], low, high, GRAY), (0.2, two["estimate"], two["low"], two["high"], BLUE)):
            axis.plot([a, b], [k + offset] * 2, color=color, linewidth=1.8)
            axis.plot(x, k + offset, "o", color=color, markersize=6.5, markeredgecolor=WHITE, label=None if k else ("study, 86 days" if color == GRAY else "final test, 96 days kept apart for it"))
            axis.text(b + 0.05, k + offset, signed(x), va="center", fontsize=7.5)
    rows_axis(axis, [n for _, n in names])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlim(-2.1, 0.65)
    axis.set_xticks([-2, -1.5, -1, -0.5, 0, 0.5], ["−2", "−1.5", "−1", "−0.5", "0", "0.5"])
    axis.set_xlabel("basis points saved per order of 10,000 dollars, after the book and the fees")
    figure.legend(loc="outside upper left", ncols=2, frameon=False, fontsize=7.5)
    return figure


def signals_of_212(studies: List[Study]):
    """The average of 212 published stock signals, before and after their papers."""
    s = next(s for s in studies if s.slug == "publication-decay")
    row, verdicts = s.table("groups").set_index("Signals").loc["All"], s.table("verdicts")
    figure, (a, b) = plt.subplots(1, 2, figsize=(WIDE, 2.1), layout="constrained", width_ratios=[1, 1.25])
    values = [row["In sample %"], row["Until publication %"], row["After publication %"]]
    a.bar(range(3), values, width=0.55, color=[GRAY, "#9cc4f2", BLUE])
    for k, value in enumerate(values):
        a.text(k, value + 0.015, f"{value:.2f}", ha="center", fontsize=8)
    a.set_xticks(range(3), ["in the paper’s\nsample", "until\npublication", "after\npublication"], fontsize=7.5)
    a.set_yticks([])
    a.set_ylim(0, max(values) * 1.15)
    a.set_title("Average signal, % per month before costs", loc="left", fontsize=8.5, fontweight="bold")
    b.barh(range(len(verdicts)), verdicts["Signals"], height=0.62, color=BLUE)
    for k, count in enumerate(verdicts["Signals"]):
        b.text(count + 1.2, k, str(count), va="center", fontsize=7.5)
    rows_axis(b, list(verdicts["Verdict"]))
    b.xaxis.grid(False)
    b.set_xticks([])
    b.spines["bottom"].set_visible(False)
    b.set_title("Signals by verdict after the sample", loc="left", fontsize=8.5, fontweight="bold")
    return figure


def used_up(studies: List[Study]):
    """How fast the news in the order book is used up."""
    table = next(s for s in studies if s.slug == "execution-timing").table("horizon")
    table = table[table["Seconds"] <= 60]
    share = table[[c for c in table.columns if c.startswith("Share of the move")][0]]
    figure, axis = plt.subplots(figsize=(WIDE, 1.9), layout="constrained")
    axis.plot(table["Seconds"], share, color=BLUE, linewidth=2, marker="o", markersize=5, markeredgecolor=WHITE)
    axis.set_xscale("log")
    axis.set_xticks([0.1, 0.2, 0.5, 1, 2, 5, 10, 30, 60], ["0.1 s", "0.2", "0.5", "1 s", "2", "5", "10 s", "30", "60 s"])
    axis.minorticks_off()
    axis.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
    axis.tick_params(axis="y", colors=MUTED)
    axis.set_ylim(0, 112)
    axis.yaxis.grid(True, color=GRID, linewidth=0.6)
    for x, y in zip(table["Seconds"], share):
        if x in (0.1, 1.0, 10.0):
            axis.annotate(f"{y:.0f}%", (x, y), xytext=(0, 7), textcoords="offset points", ha="center", fontsize=8)
    axis.set_xlabel("time after a strong imbalance of the two best queues")
    return figure


def windows(studies: List[Study]):
    """Which years each paper used and which years we tested."""
    figure, axis = plt.subplots(figsize=(WIDE, 0.165 * len(studies) + 0.75), layout="constrained")
    def year(text): stamp = pd.Timestamp(text); return stamp.year + (stamp.dayofyear - 1) / 365.25
    row, ticks, names, area = 0, [], [], None
    for s in studies:
        if s.area != area:
            row, area = row + (0.7 if area is not None else 0), s.area
        later, inside, sample = s.window(), s.window("in_sample"), s.paper.get("sample")
        axis.barh(row, year(later["to"]) - max(year(later["from"]), 1960), left=max(year(later["from"]), 1960), height=0.62, color=BLUE)
        if inside and s.slug != "market-making":  # a simulation has no years
            a, b = max(year(inside["from"]), 1960), year(inside["to"])
            axis.barh(row, max(b - a, 0.35), left=b - max(b - a, 0.35), height=0.62, color=GRAY)  # a sample of a week is drawn wider, and ends where it ends
        elif sample and not inside:
            a, b = max(year(sample[0]), 1960), year(sample[1])
            axis.barh(row, max(b - a, 0.35), left=b - max(b - a, 0.35), height=0.62, facecolor=WHITE, edgecolor=GRAY, linewidth=0.9)
        ticks.append(row); names.append(s.name); row += 1
    axis.set_yticks(ticks, names, fontsize=7)
    axis.set_ylim(row - 0.3, -0.7)
    axis.set_xlim(1960, 2027.5)
    axis.xaxis.grid(True, color=GRID, linewidth=0.6)
    axis.set_axisbelow(True)
    handles = [plt.Rectangle((0, 0), 1, 1, color=GRAY), plt.Rectangle((0, 0), 1, 1, facecolor=WHITE, edgecolor=GRAY), plt.Rectangle((0, 0), 1, 1, color=BLUE)]
    figure.legend(handles, ["the paper’s sample, repeated", "the paper’s sample, data not public", "later data"], loc="outside upper left", ncols=3, frameon=False, fontsize=7.5)
    return figure


def speed(studies: List[Study]):
    """What a delay leaves of each signal."""
    rows = []
    for s in studies:
        if s.slug in SIGNALS and s.slug != "integrated-cross-ofi":  # that one gains nothing at any delay
            gain = s.table("delay").set_index("Delay, s")["At mid-prices"]
            rows.append((SIGNALS[s.slug], gain.loc[0.0], gain.loc[0.1], gain.loc[1.0]))
    rows.sort(key=lambda r: -r[3] / r[1])
    figure, axis = plt.subplots(figsize=(WIDE, 0.27 * len(rows) + 0.85), layout="constrained")
    for k, (_, now, tenth, second) in enumerate(rows):
        axis.plot([second, now], [k, k], color=GRID, linewidth=2.2, zorder=1)
        for x, color, label in ((now, "#14467f", "no delay (nobody can do this)"), (tenth, BLUE, "0.1 second late"), (second, "#9cc4f2", "1 second late")):
            axis.plot(x, k, "o", color=color, markersize=6.4, markeredgecolor=WHITE, markeredgewidth=0.8, label=label if k == 0 else None, zorder=3)
        axis.text(2.0, k, f"{100 * second / now:.0f}% left after a second", va="center", fontsize=7.5)
    rows_axis(axis, [r[0] for r in rows])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlim(0, 1.95)
    axis.set_xlabel("gain of a round trip at mid-prices, basis points")
    figure.legend(loc="outside upper left", ncols=3, frameon=False, fontsize=7.5, handletextpad=0.3, columnspacing=1.4)
    return figure


def three_users(studies: List[Study]):
    """One signal, and what it is worth to three people."""
    s = next(s for s in studies if s.slug == "execution-timing")
    waiting = s.window(effect="beyond_waiting")
    rows = [("has to trade, uses market orders", s.window(effect="must_trade")["net"]["estimate"]), ("has to trade, waits first with a limit order", waiting["estimate"]),
            ("does not have to trade", s.table("delay").set_index("Delay, s").loc[0.1, "After regular fees"])]
    figure, axis = plt.subplots(figsize=(WIDE, 1.15), layout="constrained")
    for k, (_, value) in enumerate(rows):
        axis.barh(k, value, height=0.6, color=BLUE if value > 0 else ORANGE)
        axis.text(max(value, 0) + 0.3, k, ("+" if value > 0 else "") + signed(value, 2 if abs(value) < 10 else 1), va="center", fontsize=8)
    rows_axis(axis, [r[0] for r in rows])
    axis.axvline(0, color=INK, linewidth=0.8)
    axis.set_xlim(-22, 2.2)
    axis.set_xlabel("basis points that the signal adds, after the book and the fees")
    return figure


def order_book(_: List[Study]):
    """A drawn example that explains the words; not data."""
    figure, axis = plt.subplots(figsize=(WIDE, 2.7), layout="constrained")
    bids, asks = [(9, 2.0), (8, 4.3), (7, 4.9), (6, 5.8)], [(11, 6.4), (12, 4.6), (13, 5.2), (14, 6.0)]
    for side, color in ((bids, BLUE), (asks, ORANGE)):
        for k, (price, size) in enumerate(side):
            axis.bar(price, size, width=0.78, color=color, alpha=1.0 if k == 0 else 0.35)
    axis.plot([10, 10], [0, 9.6], color=MUTED, linewidth=0.9, linestyle=(0, (3, 2)))
    axis.text(10, 9.9, "mid-price", ha="center", fontsize=8, color=MUTED)
    axis.annotate("", (9.4, 4.6), (10.6, 4.6), arrowprops=dict(arrowstyle="<->", color=INK, linewidth=0.9, shrinkA=0, shrinkB=0))
    axis.text(10, 5.15, "spread", ha="center", fontsize=8, bbox=dict(facecolor=WHITE, edgecolor="none", pad=1.2))
    for x, height, where, text in ((9, 2.0, 9.25, "best bid: few buyers wait here,\nso the price will probably fall"), (11, 6.4, 10.75, "best ask: many sellers wait here")):
        axis.plot([x, x], [height + 0.25, 7.7], color=MUTED, linewidth=0.8)
        axis.text(where, 8.0, text, ha="right" if x == 9 else "left", va="bottom", fontsize=8)
    axis.annotate("", (5.55, 1.0), (9.3, 1.0), arrowprops=dict(arrowstyle="->", color=INK, linewidth=1.3, shrinkA=0, shrinkB=0))
    axis.text(5.4, 1.0, "a large sale walks\nthrough the book", ha="right", va="center", fontsize=8)
    axis.set_xlim(3.3, 14.6)
    axis.set_ylim(0, 10.8)
    axis.set_yticks([])
    axis.set_xticks([7.5, 12.5], ["prices at which people wait to buy", "prices at which people wait to sell"])
    axis.tick_params(axis="x", colors=INK)
    return figure


def three_questions(studies: List[Study]):
    """The verdicts of all studies in three bars."""
    def among(key: str, *words: str) -> int:
        return sum(s.verdict[key] in words for s in studies)

    pale_blue, pale_orange, neutral = "#9cc4f2", "#f9b48f", "#c9c9c9"
    rows = [("Does it repeat on the paper’s own years?", [("as published", among("reproduction", "reproduced"), BLUE), ("in part", among("reproduction", "partly"), pale_blue),
                                                           ("no", among("reproduction", "not reproduced"), ORANGE)]),
            ("Is it there in later data?", [("clearly there", among("after_sample", "holds", "present", "still positive", "decayed"), BLUE),
                                            ("cannot be told", among("after_sample", "inconclusive", "nothing to follow", "too few data"), neutral),
                                            ("not there", among("after_sample", "absent", "mostly gone"), pale_orange), ("reversed", among("after_sample", "reversed"), ORANGE)]),
            ("What is left after the costs of trading?", [("a gain", among("tradable", "yes"), BLUE), ("cannot be told from zero", among("tradable", "not shown"), neutral),
                                                          ("a loss", among("tradable", "no"), ORANGE)])]
    figure, axis = plt.subplots(figsize=(WIDE, 2.3), layout="constrained")
    for k, (question, parts) in enumerate(rows):
        total, left = sum(n for _, n, _ in parts), 0.0
        axis.text(0, k - 0.3, f"{question}  ({total} studies)", fontsize=8.5, va="bottom", fontweight="bold")
        for word, n, color in parts:
            width = 100 * n / total
            middle, wide = left + width / 2 - 0.2, width > 9
            axis.barh(k, width - 0.4, left=left, height=0.44, color=color)
            axis.text(middle, k, f"{n} {word}" if wide else n, ha="center", va="center", fontsize=8, color=WHITE if color in (BLUE, ORANGE) else INK)
            if not wide:  # the word stands under its small part
                axis.text(max(left, 0) if left < 50 else left + width - 0.4, k + 0.25, word, ha="left" if left < 50 else "right", va="top", fontsize=7.5, color=MUTED)
            left += width
    axis.set_xlim(0, 100)
    axis.set_ylim(2.48, -0.62)
    axis.axis("off")
    return figure


CHARTS: Dict[str, Callable] = {f.__name__: f for f in (left_after_sample, after_costs, paper_to_pocket, signal_and_cost, resting_orders, latency, final_test,
                                                       signals_of_212, used_up, windows, speed, three_users, order_book, three_questions)}


def make(studies: List[Study], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, chart in CHARTS.items():
        figure = chart(studies)
        figure.savefig(folder / f"{name}.svg", metadata={"Date": None})
        plt.close(figure)


def for_the_front_page(studies: List[Study], folder: Path) -> None:
    """Two charts for README.md, with letters drawn as shapes, because a browser may not have the font."""
    with plt.rc_context({"svg.fonttype": "path"}):
        for name in ("three_questions", "signal_and_cost"):
            figure = CHARTS[name](studies)
            figure.savefig(folder / f"{name}.svg", metadata={"Date": None}, pad_inches=0.1)
            plt.close(figure)
