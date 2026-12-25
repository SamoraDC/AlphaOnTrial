"""One figure per study: the main effect in consecutive blocks of years."""

from pathlib import Path
from typing import List, NamedTuple

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from paperlab.study import Effect, Study  # noqa: E402

INK, MUTED, GRID, BAND = "#191919", "#666666", "#e4e4e4", "#f3f3f3"
IN_SAMPLE, LATER = "#8f8f8f", "#257de0"
MINIMUM_OBSERVATIONS = 12
# Text stays text in the file: a tenth of the size, and it can be read and searched.
plt.rcParams.update({"font.family": ["DejaVu Sans", "sans-serif"], "font.size": 9, "svg.hashsalt": "paperlab", "svg.fonttype": "none", "text.color": INK,
                     "axes.edgecolor": GRID, "xtick.color": MUTED, "ytick.color": MUTED})


class Block(NamedTuple):
    middle: pd.Timestamp
    estimate: float
    low: float
    high: float
    later: bool


def blocks(study: Study, effect: Effect, years: float) -> List[Block]:
    """
    Blocks counted from the end of the sample, backwards and forwards, so that none mixes both.

    A rest shorter than half a block at either end joins its neighbour. A sealed study shows only
    the window that it may estimate.
    """
    dates = effect.dates
    allowed = np.logical_or.reduce(list(study.windows(dates).values()) or [np.zeros(len(dates), bool)])
    origin = study.sample[1] if study.sample else study.development[1]
    age = (dates - origin).total_seconds().to_numpy() / (365.25 * 86400.0)
    number = np.where(age <= 0, np.ceil(age / years) - 1, np.floor(age / years)).astype(int)
    for edge, inside in ((number.max(), number.max() - 1), (number.min(), number.min() + 1)):
        rest = number == edge
        if (edge >= 0) == (inside >= 0) and (number == inside).any() and np.ptp(age[rest]) < 0.5 * years:
            number[rest] = inside
    out = []
    for k in np.unique(number):
        mask = (number == k) & allowed
        if mask.sum() < MINIMUM_OBSERVATIONS:
            continue
        test = effect.estimate(mask)
        if test is None or not test.std_error > 0:
            continue
        low, high = test.interval()
        middle = dates[mask][0] + (dates[mask][-1] - dates[mask][0]) / 2
        out.append(Block(middle, test.estimate, low, high, k >= 0))
    return out


def draw(study: Study, effect: Effect, file: Path) -> None:
    """The estimate and its 95 percent interval in every block."""
    design = study.effects[effect.id]
    years = float(study.design.get("figure", {}).get("block_years", 5))
    found = blocks(study, effect, years)
    figure, axis = plt.subplots(figsize=(7.2, 3.4), dpi=110)
    axis.set_axisbelow(True)
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.axhline(design.get("null", 0.0), color=MUTED, linewidth=0.9)
    margin = pd.Timedelta(days=0.6 * 365.25 * years)
    if found:
        axis.set_xlim(found[0].middle - margin, max(found[-1].middle, study.publication if study.sample else found[-1].middle) + margin)
    if study.sample:
        start = max(study.sample[0], effect.dates[0], found[0].middle - margin if found else study.sample[0])
        axis.axvspan(start, study.sample[1], color=BAND, zorder=0)
        axis.text(start, 1.01, "paper's sample", transform=axis.get_xaxis_transform(), color=MUTED, va="bottom", fontsize=8)
        axis.axvline(study.publication, color=MUTED, linewidth=0.9)
        axis.text(study.publication, 0.02, "published ", transform=axis.get_xaxis_transform(), color=MUTED, va="bottom",
                  ha="right", rotation=90, fontsize=8)
    if "published" in design:
        axis.axhline(design["published"], color=MUTED, linewidth=1.4, dashes=(6, 4), zorder=1.5)
        axis.annotate(f"paper: {design['published']:g}", (1.0, design["published"]), xycoords=("axes fraction", "data"),
                      xytext=(5, 0), textcoords="offset points", va="center", color=MUTED, annotation_clip=False)
    for block in found:
        color = LATER if block.later else IN_SAMPLE
        axis.plot([block.middle] * 2, [block.low, block.high], color=color, linewidth=2, solid_capstyle="round")
        axis.plot(block.middle, block.estimate, "o", color=color, markersize=7.5, markeredgecolor="white",
                  markeredgewidth=1.6)
    for side in ("top", "right", "left"):
        axis.spines[side].set_visible(False)
    axis.tick_params(length=0)
    shown = (found[-1].middle - found[0].middle).days / 365.25 if found else 0.0
    if shown > 6:
        axis.xaxis.set_major_locator(mdates.YearLocator(2 if shown < 16 else 5 if shown < 45 else 10))
        axis.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    else:
        axis.xaxis.set_major_formatter(mdates.ConciseDateFormatter(axis.xaxis.get_major_locator()))
    span = f"{years:g}-year" if years >= 1 else f"{years * 12:.0f}-month" if years * 12 >= 1 else f"{years * 365.25:.0f}-day"
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.86))
    title = figure.text(0.012, 0.975, design["label"], va="top", fontsize=11, fontweight="bold")
    wide = title.get_window_extent(figure.canvas.get_renderer()).width / figure.bbox.width
    title.set_fontsize(min(11.0, 11.0 * 0.976 / wide))  # a long label gets smaller letters instead of being cut off
    figure.text(0.012, 0.905, f"{design['unit']}, estimate and 95% interval in {span} blocks", va="top", color=MUTED)
    file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(file, metadata={"Date": None} if file.suffix == ".svg" else None)
    plt.close(figure)
