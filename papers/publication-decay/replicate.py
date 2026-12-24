"""
McLean and Pontiff (2016) with 212 signals: how much is left after the sample and after publication.

Returns are long minus short, in percent per month, as built by Chen and Zimmermann.
"""

from functools import lru_cache
from typing import Dict, NamedTuple, Optional, Tuple

import numpy as np
import pandas as pd

from paperlab import decay, library, panel, stats
from paperlab.stats import Test
from paperlab.study import Effect

ALTERNATIVE = "Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_VWforce.parquet"
COSTS = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/2020.07/PortCosts/{file}.parquet"


class Data(NamedTuple):
    dates: pd.DatetimeIndex
    signals: pd.DataFrame  # one row per signal, in the order of the columns below
    long_short: np.ndarray  # months by signals, NaN outside the months used
    long_side: np.ndarray  # long leg minus the average portfolio of the same signal
    short_side: np.ndarray  # average portfolio minus the short leg
    value_weighted: np.ndarray
    sample: np.ndarray  # True in the paper's own years
    gap: np.ndarray  # after the sample, up to the year of publication
    later: np.ndarray  # after the year of publication
    least: int  # signals needed for a pooled number


def wide(path: str) -> Dict[str, pd.DataFrame]:
    """Long minus short and its two halves for every signal."""
    ports = library.openap(path)
    ports["date"] = pd.to_datetime(ports["date"]) + pd.offsets.MonthEnd(0)
    legs = ports[ports["port"] != "LS"]
    table = legs.pivot_table(index="date", columns=["signalname", "port"], values="ret")
    names = table.columns.get_level_values(0).unique()
    out = {k: {} for k in ("long_short", "long_side", "short_side")}
    for name in names:
        own = table[name].dropna(axis=1, how="all")
        high, low = own[own.columns.max()], own[own.columns.min()]
        average = own.mean(axis=1)
        out["long_short"][name] = high - low
        out["long_side"][name] = (high - average).where(low.notna())
        out["short_side"][name] = (average - low).where(high.notna())
    return {k: pd.DataFrame(v) for k, v in out.items()}


@lru_cache(maxsize=2)
def load(study) -> Data:
    listed = library.openap_signals()
    listed = listed[listed["Cat.Signal"] == "Predictor"]
    original, forced = wide("Portfolios/Full Sets OP/PredictorPortsFull.parquet"), wide(ALTERNATIVE)
    original = {k: study.visible(v) for k, v in original.items()}
    dates = original["long_short"].index
    years = dates.year.to_numpy()[:, None]
    first, last, published = (listed[c].to_numpy(dtype=float) for c in ("SampleStartYear", "SampleEndYear", "Year"))
    has = original["long_short"].reindex(columns=listed.index).notna().to_numpy()
    ours = np.asarray(dates <= study.sample[1])[:, None]  # three signals use data up to 2014
    sample = (years >= first) & (years <= last) & ours
    keep = (sample & has).sum(axis=0) >= study.design["signals"]["minimum_months"]
    listed, sample = listed[keep], sample[:, keep]
    gap, later = ((years > last) & (years <= published))[:, keep], (years > np.maximum(published, last))[:, keep]
    used = sample | gap | later

    def table(frame: pd.DataFrame) -> np.ndarray:
        return np.where(used, frame.reindex(index=dates, columns=listed.index).to_numpy(dtype=float), np.nan)

    return Data(dates, listed, table(original["long_short"]), table(original["long_side"]), table(original["short_side"]),
                table(forced["long_short"]), sample, gap, later, study.design["signals"]["minimum_signals"])


# ------------------------------------------------------------- pooled estimates


def _means(y: np.ndarray, cells: np.ndarray) -> Tuple[float, np.ndarray, np.ndarray]:
    """Average of the signals' means, its error split by month, and the signals used."""
    use = cells & ~np.isnan(y)
    count = use.sum(axis=0)
    who = count > 0
    y, use, count = y[:, who], use[:, who], count[who]
    if not len(count):
        return np.nan, np.zeros(len(y)), who
    means = np.where(use, y, 0.0).sum(axis=0) / count
    return means.mean(), (np.where(use, y - means, 0.0) / count).sum(axis=1) / len(count), who


def _test(estimate: float, by_month: np.ndarray) -> Test:
    """Signals may move together inside a month and months may be related."""
    if np.isnan(estimate):
        return stats.make_test(np.nan, np.nan, 0)
    by_month = by_month[by_month != 0.0]  # months without data
    n = len(by_month)
    if n < 2:
        return stats.make_test(estimate, 0.0, n)
    variance = stats.long_run_covariance(by_month[:, None])[0, 0] * n
    return stats.make_test(estimate, float(np.sqrt(variance)), n, stats.cosine_terms(n))


def mean_of_means(y: np.ndarray, cells: np.ndarray) -> Test:
    estimate, by_month, _ = _means(y, cells)
    return _test(estimate, by_month)


def left(data: "Data", cells: np.ndarray) -> Test:
    """Mean on ``cells`` over the in-sample mean of the same signals, in percent."""
    top, top_by_month, who = _means(data.long_short, cells)
    bottom, bottom_by_month, _ = _means(data.long_short, data.sample & who)
    ratio = top / bottom
    return _test(ratio, (top_by_month - ratio * bottom_by_month) / bottom).scaled(100.0)


def decline(data: Data, months: np.ndarray, weights: tuple, month_effects: bool = False) -> Optional[Test]:
    """
    Their equation (1): return on a dummy for each stage and signal effects.

    The paper's own years are always in; later cells only in ``months``. The answer is
    minus the weighted sum of the two coefficients, in percent of the in-sample mean.
    None when fewer than ``least`` signals speak.
    """
    inside = months[:, None]
    y = np.where(data.sample | ((data.gap | data.later) & inside), data.long_short, np.nan)
    seen = ~np.isnan(y)
    if month_effects:  # only months with signals on both sides of publication tell them apart
        both = np.minimum((seen & data.later).sum(axis=1), (seen & ~data.later).sum(axis=1)) >= data.least
        if (both & months).sum() < 24:
            return None
    dummies, used = [], []
    for stage, weight in zip((data.gap, data.later), weights):
        cells = stage & inside
        if (cells & seen).any(axis=0).sum() >= data.least:
            dummies.append(cells)
            used.append(weight)
        elif weight:
            return None
        else:
            y = np.where(cells, np.nan, y)
    fit = panel.fixed_effects(y, dummies, months=month_effects)
    return fit.combination([-w for w in used]).scaled(100.0 / mean_of_means(data.long_short, data.sample).estimate)


def effects(study):
    data = load(study)

    def fall(name, weights, month_effects=False):
        return Effect(name, data.dates, lambda mask: decline(data, mask, weights, month_effects))

    def average(name, y):
        def estimate(mask):
            cells = data.later & mask[:, None]
            return mean_of_means(y, cells) if (cells & ~np.isnan(y)).any(axis=0).sum() >= data.least else None
        return Effect(name, data.dates, estimate)

    return [
        fall("decline_after_publication", (0, 1)),
        fall("decline_before_publication", (1, 0)),
        fall("decline_from_publication", (-1, 1)),
        fall("decline_with_month_effects", (0, 1), month_effects=True),
        average("return_after_publication", data.long_short),
        average("short_side_after_publication", data.short_side),
    ]


# ----------------------------------------------------------------- extra tables


def monthly_costs(study, data: Data) -> pd.DataFrame:
    """Cost of both legs in percent per month; empty for signals without a usable estimate."""
    rules, out = study.design["costs"], {}
    for weight, file in (("EW", "allportretdeccost"), ("VW", "allportretdecvwcost")):
        raw = pd.read_parquet(library.fetch(COSTS.format(file=file)), columns=["signalname", "port", "date", "ret", "cost"])
        raw["date"] = pd.to_datetime(raw["date"]) + pd.offsets.MonthEnd(0)
        raw["port"] = raw["port"].astype(int)
        by_name = dict(list(raw.groupby("signalname")))
        for i, name in enumerate(data.signals.index):
            own = by_name.get(rules["renamed"].get(name, name))
            if own is None or data.signals["Stock Weight"].iloc[i] != weight:
                continue
            tables = own.pivot_table(index="date", columns="port", values=["ret", "cost"])
            high, low = own["port"].max(), own["port"].min()
            spread = (tables["ret"][high] - tables["ret"][low]).reindex(data.dates).to_numpy()
            both = data.sample[:, i] & ~np.isnan(spread) & ~np.isnan(data.long_short[:, i])
            if both.sum() < 24 or abs(np.corrcoef(spread[both], data.long_short[both, i])[0, 1]) < rules["minimum_correlation"]:
                continue
            cost = (tables["cost"][high] + tables["cost"][low]).dropna()
            series = cost.reindex(data.dates)
            series[data.dates > cost.index[-1]] = cost.iloc[-rules["later_months"]:].mean()
            out[name] = series
    return pd.DataFrame(out, index=data.dates).reindex(columns=data.signals.index)


def signal_table(study, data: Data) -> pd.DataFrame:
    """One row per signal with the same rules as every other study."""
    rules, costs, rows = study.design["signals"], monthly_costs(study, data), []
    for i, (name, about) in enumerate(data.signals.iterrows()):
        def test(y, cells):
            values = y[cells[:, i], i]
            values = values[~np.isnan(values)]
            return stats.mean_test(values) if len(values) >= rules["minimum_months"] else None
        before, after = test(data.long_short, data.sample), test(data.long_short, data.gap | data.later)
        later, weighted = test(data.long_short, data.later), test(data.value_weighted, data.gap | data.later)
        net = test(data.long_short - costs.to_numpy(), data.gap | data.later)
        short, whole, there = test(data.short_side, data.sample), before.estimate, before.interval()[0] > 0
        clean = about["Test in OP"] in rules["clean_tests"]
        row = {
            "Signal": name, "What it is": about["LongDescription"], "Paper": f"{about['Authors']} ({about['Year']})",
            "Journal": about["Journal"], "Data": about["Cat.Data"], "Weights": about["Stock Weight"],
            "Sample": f"{about['SampleStartYear']:.0f}–{about['SampleEndYear']:.0f}",
            "Published %": about["Return"] if clean else None, "Published t": about["T-Stat"],
            "In sample %": before.estimate, "In sample t": before.t, "Textbook t": _textbook_t(data.long_short[data.sample[:, i], i]),
            "Reproduced": "yes" if there else "no",
            "Short side share %": 100.0 * short.estimate / whole if there else None,
        }
        if not study.sealed:
            held = after is not None
            row |= {
                "After sample %": after.estimate if held else None, "After sample t": after.t if held else None,
                "After publication %": later.estimate if later else None, "After publication t": later.t if later else None,
                "Left %": 100.0 * after.estimate / before.estimate if held and there else None,
                "Above zero after the sample": _above(after), "Above zero by size": _above(weighted),
                "Above zero after costs": _above(net),
                "Value-weighted after sample %": weighted.estimate if weighted else None,
                "Value-weighted after sample t": weighted.t if weighted else None,
                "After costs %": net.estimate if net else None, "After costs t": net.t if net else None,
                "Months after": after.n if held else None,
                "Verdict": decay.TOO_FEW if after is None else decay.judge_after(before, after),
                "Adjusted p": np.nan if after is None else stats.p_one_sided(after),
            }
        rows.append(row)
    table = pd.DataFrame(rows)
    if not study.sealed:
        table["Adjusted p"] = stats.benjamini_hochberg(table["Adjusted p"])
    return table.sort_values(["Data", "Signal"]).reset_index(drop=True)


def _above(test: Optional[Test]) -> str:
    return "" if test is None else "yes" if test.interval()[0] > 0 else "no"


def _row(name: str, data: Data, chosen: np.ndarray, months: int) -> Dict[str, object]:
    """One group; only signals with enough months after publication, so that all columns speak of the same."""
    chosen = chosen & ((data.later & ~np.isnan(data.long_short)).sum(axis=0) >= months)
    own = data._replace(**{k: getattr(data, k)[:, chosen] for k in ("long_short", "sample", "gap", "later")})
    before, gap, later = (mean_of_means(own.long_short, cells) for cells in (own.sample, own.gap, own.later))
    share = left(own, own.later)
    low, high = share.interval()
    return {"Signals": name, "Number": int(chosen.sum()), "In sample %": before.estimate, "Until publication %": gap.estimate,
            "After publication %": later.estimate, "After publication t": later.t, "Left %": share.estimate,
            "Left, low %": low, "Left, high %": high}


def _textbook_t(x: np.ndarray) -> float:
    """The t-statistic for unrelated months, as in most of the papers; used to compare and to form groups, not to judge."""
    x = x[~np.isnan(x)]
    return float(x.mean() / x.std(ddof=1) * np.sqrt(len(x)))


def group_table(data: Data, months: int) -> pd.DataFrame:
    about, everything = data.signals, np.ones(len(data.signals), bool)
    t = np.array([_textbook_t(y[s]) for y, s in zip(data.long_short.T, data.sample.T)])
    year, kind = about["Year"].to_numpy(), about["Cat.Data"].to_numpy()
    rows = [_row("All", data, everything, months)]
    rows += [_row(f"Data: {k}", data, kind == k, months) for k in sorted(set(kind))]
    rows += [_row(f"Weights: {'equal' if w == 'EW' else 'value'}", data, about["Stock Weight"].to_numpy() == w, months) for w in ("EW", "VW")]
    rows += [_row(f"In-sample t {label}", data, chosen, months) for label, chosen in
             (("below 2", t < 2), ("2 to 4", (t >= 2) & (t < 4)), ("4 or more", t >= 4))]
    rows += [_row(f"Published {label}", data, chosen, months) for label, chosen in
             (("to 1999", year <= 1999), ("2000 to 2005", (year >= 2000) & (year <= 2005)), ("from 2006", year >= 2006))]
    return pd.DataFrame(rows)


def calendar_table(data: Data) -> pd.DataFrame:
    """The same years at different stages, relative to each signal's own past: the calendar or the publication?"""
    years, rows = data.dates.year.to_numpy(), []
    for start in range(1976, 2026, 5):
        inside = ((years >= start) & (years < start + 5))[:, None]
        row = {"Years": f"{start}–{start + 4}"}
        for label, cells in (("in sample", data.sample), ("until publication", data.gap), ("after publication", data.later)):
            number = (cells & inside & ~np.isnan(data.long_short)).any(axis=0).sum()
            share = left(data, cells & inside) if number >= data.least else None
            row |= {f"Signals {label}": int(number), f"Left {label} %": share.estimate if share else None,
                    f"Error {label}": share.std_error if share else None}
        rows.append(row)
    return pd.DataFrame(rows)


def side_table(data: Data) -> pd.DataFrame:
    """Who is on the other side: the two halves of the spread against the average stock of the sort."""
    rows = []
    for label, cells in (("In sample", data.sample), ("Until publication", data.gap), ("After publication", data.later)):
        whole, long, short = (mean_of_means(y, cells) for y in (data.long_short, data.long_side, data.short_side))
        rows.append({"Months": label, "Long minus short %": whole.estimate, "t": whole.t, "Long side %": long.estimate,
                     "Long side t": long.t, "Short side %": short.estimate, "Short side t": short.t,
                     "Share of the short side %": 100.0 * short.estimate / whole.estimate})
    return pd.DataFrame(rows)


def tables(study):
    data = load(study)
    out = {"signals": signal_table(study, data)}
    if not study.sealed:
        found = out["signals"]
        out |= {"groups": group_table(data, study.design["signals"]["minimum_months"]), "calendar": calendar_table(data), "sides": side_table(data),
                "verdicts": found["Verdict"].value_counts().rename_axis("Verdict").reset_index(name="Signals")}
    return out
