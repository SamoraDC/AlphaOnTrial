"""
The formulas of the article, read from the article itself.

WorldQuant LLC holds the rights to the formulas; the article prints them so that readers can "replicate and test" them. This
file therefore holds the language in which they are written, not the formulas: ``formulas`` takes them out of the PDF on arXiv,
and ``Market.value`` computes one of them for all contracts and days at once. Nobody has copied a formula by hand.

An array has one row per day and one column per contract. A value in row t uses days up to t. NaN means "no value", and
a window with a missing day has no value either.
"""

import re
from functools import lru_cache
from typing import Dict, List, Tuple, Union

import numpy as np
import pandas as pd

from paperlab import sources

ARTICLE = "https://arxiv.org/pdf/1601.00991v3"
TOKEN = re.compile(r"(\d+\.?\d*|\.\d+)|([A-Za-z_][\w.]*)|(\|\||==|[-+*/^<>?:(),])")
STRENGTH = {"||": 1, "<": 2, ">": 2, "==": 2, "+": 3, "-": 3, "*": 4, "/": 4, "^": 6}
Node = Tuple  # ("number", 2.0), ("name", "close"), ("call", "rank", node, ...), ("+", node, node), ("?", node, node, node)


@lru_cache(maxsize=1)
def formulas() -> Dict[int, Node]:
    """Number to syntax tree, for all 101."""
    from pypdf import PdfReader

    text = re.sub(r"\s+", "", "".join(page.extract_text() for page in PdfReader(sources.fetch(ARTICLE)).pages))
    found = re.findall(r"Alpha#(\d+):(.*?)(?=Alpha#\d+:|A\.1\.FunctionsandOperators)", text)
    trees = {int(number): parse(body[:body.rindex(")") + 1]) for number, body in found}  # a page number may follow
    if sorted(trees) != list(range(1, 102)):
        raise ValueError(f"{len(trees)} formulas found in the article instead of 101")
    return trees


def parse(text: str) -> Node:
    """The syntax tree of an expression; white space does not matter and names are read in lower case."""
    text = re.sub(r"\s+", "", text)
    tokens: List[Tuple[str, str, str]] = TOKEN.findall(text)
    if "".join("".join(t) for t in tokens) != text:
        raise ValueError(f"unknown sign in {text!r}")
    tokens.append(("", "", ""))
    tree, end = _expression(tokens, 0, 0)
    if end != len(tokens) - 1:
        raise ValueError(f"cannot read {text!r} after token {end}")
    return tree


def _expression(tokens: List[Tuple[str, str, str]], at: int, bound: int) -> Tuple[Node, int]:
    number, name, sign = tokens[at]
    if number:
        left, at = ("number", float(number)), at + 1
    elif name:
        left, at = ("name", name.lower()), at + 1
        if tokens[at][2] == "(":
            arguments, at = _arguments(tokens, at + 1)
            left = ("call", left[1], *arguments)
    elif sign == "(":
        left, at = _expression(tokens, at + 1, 0)
        at = _skip(tokens, at, ")")
    elif sign == "-":  # binds stronger than * and weaker than ^
        inner, at = _expression(tokens, at + 1, 5)
        left = ("number", -inner[1]) if inner[0] == "number" else ("*", ("number", -1.0), inner)
    else:
        raise ValueError(f"unexpected {sign!r}")
    while True:
        sign = tokens[at][2]
        if sign == "?" and bound == 0:
            yes, at = _expression(tokens, at + 1, 0)
            no, at = _expression(tokens, _skip(tokens, at, ":"), 0)
            left = ("?", left, yes, no)
        elif STRENGTH.get(sign, 0) > bound:
            right, at = _expression(tokens, at + 1, STRENGTH[sign] - (sign == "^"))
            left = (sign, left, right)
        else:
            return left, at


def _arguments(tokens: List[Tuple[str, str, str]], at: int) -> Tuple[List[Node], int]:
    found = []
    while True:
        node, at = _expression(tokens, at, 0)
        found.append(node)
        if tokens[at][2] == ")":
            return found, at + 1
        at = _skip(tokens, at, ",")


def _skip(tokens: List[Tuple[str, str, str]], at: int, sign: str) -> int:
    if tokens[at][2] != sign:
        raise ValueError(f"expected {sign!r}, found {''.join(tokens[at])!r}")
    return at + 1


def names(tree: Union[Node, float, str]) -> set:
    """All names in a formula: inputs, functions and industry levels."""
    if not isinstance(tree, tuple):
        return set()
    own = {tree[1]} if tree[0] in ("name", "call") else set()
    return own.union(*(names(part) for part in tree[1:]))


# -------------------------------------------------------------------- over time


def shifted(x: np.ndarray, days: int) -> np.ndarray:
    """The value ``days`` earlier."""
    out = np.full(x.shape, np.nan)
    if days < len(x):
        out[days:] = x[:len(x) - days]
    return out


def total(x: np.ndarray, days: int) -> np.ndarray:
    """Sum of the last ``days`` values; a division by zero among them counts as a missing one."""
    missing = ~np.isfinite(x)
    kept = np.cumsum(np.where(missing, 0.0, x), axis=0)
    holes = np.cumsum(missing, axis=0)
    before = np.zeros((1, x.shape[1]))
    kept, holes = np.vstack([before, kept]), np.vstack([before, holes])
    out = np.full(x.shape, np.nan)
    out[days - 1:] = np.where(holes[days:] == holes[:-days], kept[days:] - kept[:-days], np.nan)
    return out


def centred(x: np.ndarray) -> np.ndarray:
    """Less the first known value of each contract: the sums of squares lose fewer digits."""
    known = ~np.isnan(x)
    first = x[known.argmax(axis=0), np.arange(x.shape[1])]
    return x - np.where(known.any(axis=0), first, 0.0)


def constant(x: np.ndarray, days: int) -> np.ndarray:
    """True where all of the last ``days`` values are the same."""
    changed = np.zeros(x.shape)
    changed[1:] = x[1:] != x[:-1]
    return total(changed, days - 1) == 0 if days > 1 else np.ones(x.shape, bool)


def covariance(x: np.ndarray, y: np.ndarray, days: int) -> np.ndarray:
    """With the divisor ``days - 1``."""
    both = ~np.isfinite(x) | ~np.isfinite(y)
    x, y = np.where(both, np.nan, centred(x)), np.where(both, np.nan, centred(y))
    return (total(x * y, days) - total(x, days) * total(y, days) / days) / (days - 1)


def deviation(x: np.ndarray, days: int) -> np.ndarray:
    return np.where(constant(x, days), np.where(np.isnan(total(x, days)), np.nan, 0.0), np.sqrt(np.maximum(covariance(x, x, days), 0.0)))


def correlation(x: np.ndarray, y: np.ndarray, days: int) -> np.ndarray:
    """Zero where one of the two did not move: what stands still is related to nothing."""
    both = ~np.isfinite(x) | ~np.isfinite(y)
    x, y = np.where(both, np.nan, x), np.where(both, np.nan, y)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = covariance(x, y, days) / np.sqrt(covariance(x, x, days) * covariance(y, y, days))
    out[constant(x, days) | constant(y, days) | ~np.isfinite(out)] = 0.0
    out[np.isnan(total(x + y, days))] = np.nan
    return np.clip(out, -1.0, 1.0)


def over_lags(x: np.ndarray, days: int, start: np.ndarray, step) -> np.ndarray:
    """Folds ``step(result, older value, lag)`` over the last ``days`` values; a missing one makes the result missing."""
    out, hole = start, np.isnan(x)
    for lag in range(days):
        older = shifted(x, lag)
        hole |= np.isnan(older)
        out = step(out, older, lag)
    return np.where(hole, np.nan, out)


def highest(x: np.ndarray, days: int) -> np.ndarray:
    return over_lags(x, days, np.full(x.shape, -np.inf), lambda out, older, lag: np.fmax(out, older))


def days_since_highest(x: np.ndarray, days: int) -> np.ndarray:
    """0 when today is the highest; the last of several equal days counts."""
    best, when = np.full(x.shape, -np.inf), np.zeros(x.shape)

    def step(out: np.ndarray, older: np.ndarray, lag: int) -> np.ndarray:
        nonlocal best
        higher = older > best
        best = np.where(higher, older, best)
        return np.where(higher, lag, out)

    return over_lags(x, days, when, step)


def rank_in_time(x: np.ndarray, days: int) -> np.ndarray:
    """Place of today's value among the last ``days``, the highest is 1; equal values share the average place."""
    below = over_lags(x, days, np.zeros(x.shape), lambda out, older, lag: out + (older < x) + 0.5 * (older == x))
    return (below + 0.5) / days


def faded(x: np.ndarray, days: int) -> np.ndarray:
    """Average with the weights ``days``, ``days - 1``, ..., 1 from today backwards."""
    return over_lags(x, days, np.zeros(x.shape), lambda out, older, lag: out + (days - lag) * older) / (days * (days + 1) / 2.0)


# ------------------------------------------------------------- over the contracts


def rank(x: np.ndarray) -> np.ndarray:
    """Place among all contracts of the day, the highest is 1; equal values share the average place."""
    return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()


def demeaned(x: np.ndarray) -> np.ndarray:
    known = ~np.isnan(x)
    count = np.maximum(known.sum(axis=1, keepdims=True), 1)
    return x - np.where(known, x, 0.0).sum(axis=1, keepdims=True) / count


def scaled(x: np.ndarray, size: float = 1.0) -> np.ndarray:
    """Absolute values that add up to ``size`` every day."""
    whole = np.nansum(np.abs(x), axis=1, keepdims=True)
    return size * x / np.where(whole > 0, whole, np.nan)


# ------------------------------------------------------------------- a formula


def truth(a: np.ndarray, b: np.ndarray, outcome: np.ndarray) -> np.ndarray:
    """1 or 0, and no value where a side has none."""
    return np.where(np.isnan(a) | np.isnan(b), np.nan, outcome)


SIGNS = {
    "+": np.add, "-": np.subtract, "*": np.multiply, "/": np.divide, "^": np.power,
    "<": lambda a, b: truth(a, b, a < b), ">": lambda a, b: truth(a, b, a > b), "==": lambda a, b: truth(a, b, a == b),
    "||": lambda a, b: truth(a, b, (a != 0) | (b != 0)),
}
PLAIN = {"rank": rank, "scale": scaled, "indneutralize": demeaned, "abs": np.abs, "log": np.log, "sign": np.sign}
WINDOWS = {"sum": total, "stddev": deviation, "ts_max": highest, "ts_min": lambda x, d: -highest(-x, d), "ts_rank": rank_in_time,
           "decay_linear": faded, "product": lambda x, d: over_lags(x, d, np.ones(x.shape), lambda out, older, lag: out * older)}


class Market:
    """
    The inputs of the formulas. ``fields`` has open, high, low, close, vwap and volume, each days by contracts.

    ``adv20`` is the average volume of 20 days in the unit of ``volume``: the formulas compare the two. ``argmax_from_today`` counts the
    days since the highest value; the other reading of "which day" counts from the far end of the window.
    """

    def __init__(self, fields: Dict[str, np.ndarray], argmax_from_today: bool = True):
        self.fields = dict(fields, returns=fields["close"] / shifted(fields["close"], 1) - 1.0)
        self.argmax_from_today = argmax_from_today
        self._kept: Dict[Node, np.ndarray] = {}

    def value(self, tree: Node) -> np.ndarray:
        """The formula for every day and contract."""
        with np.errstate(all="ignore"):
            out = np.asarray(self._value(tree), dtype=float)
            return np.where(np.isfinite(out), out, np.nan)

    def _value(self, tree: Node) -> Union[np.ndarray, float]:
        kind = tree[0]
        if kind == "number":
            return tree[1]
        if kind == "name":
            return self._name(tree[1])
        if tree in self._kept:
            return self._kept[tree]
        if kind == "?":
            condition, yes, no = (self._value(part) for part in tree[1:])
            out = np.where(np.isnan(condition), np.nan, np.where(condition != 0, yes, no))
        elif kind == "call":
            out = self._call(tree[1], tree[2:])
        else:
            out = SIGNS[kind](self._value(tree[1]), self._value(tree[2]))
        if kind == "call" and all(part[0] in ("name", "number") for part in tree[2:]):  # these come back in other formulas
            self._kept[tree] = out
        return out

    def _name(self, name: str) -> np.ndarray:
        if name.startswith("adv"):
            days = int(name[3:])
            return self._value(("call", "sum", ("name", "volume"), ("number", float(days)))) / days
        return self.fields[name]  # a KeyError for 'cap': the market value is not among the data

    def _call(self, name: str, arguments: Tuple[Node, ...]) -> np.ndarray:
        if name == "indneutralize":  # there are no industries: the level is not used
            return demeaned(self._value(arguments[0]))
        if name in PLAIN:
            return PLAIN[name](*(self._value(a) for a in arguments))
        if name == "signedpower":
            return np.power(self._value(arguments[0]), self._value(arguments[1]))  # the article defines it as x^a
        x, last = self._value(arguments[0]), arguments[-1]
        if name in ("min", "max") and last[0] != "number":
            return (np.minimum if name == "min" else np.maximum)(x, self._value(last))
        days = int(np.floor(last[1]))
        if name in ("correlation", "covariance"):
            return (correlation if name == "correlation" else covariance)(x, self._value(arguments[1]), days)
        if name in ("ts_argmax", "ts_argmin"):
            since = days_since_highest(x if name == "ts_argmax" else -x, days)
            return since if self.argmax_from_today else days - 1.0 - since
        if name == "delay":
            return shifted(x, days)
        if name == "delta":
            return x - shifted(x, days)
        return WINDOWS[{"min": "ts_min", "max": "ts_max"}.get(name, name)](x, days)
