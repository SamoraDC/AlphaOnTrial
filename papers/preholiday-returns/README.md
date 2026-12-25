# Do eight days a year earn a third of the stock market's return?

Ariel (1990), [High Stock Returns before Holidays: Existence and Evidence on Possible Causes](https://doi.org/10.1111/j.1540-6261.1990.tb03731.x),
*The Journal of Finance* 45(5), 1611–1626. **We could read only the [abstract](https://ideas.repec.org/a/bla/jfinan/v45y1990i5p1611-26.html)**: no legal open
copy exists. The numbers come from two papers that quote the article's tables,
[Smit and Smit (1998)](https://sajbm.org/index.php/sajbm/article/download/777/709) and
[Ko and Yang (2024)](https://doi.org/10.1561/104.00000111) ([copy](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf));
they agree wherever both quote a number. We found no code of the author.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1963-01 to 1982-12 | 1963-02 to 1982-12 |
| **The day before a holiday minus an average other day**, % per holiday | 0.34 (6.9)\* | 0.34 (4.8)\* |
| The same, every company with the same weight, % per holiday | 0.47 (8.8)\* | 0.44 (7.3)\* |
| The same, compared with other days of the same weekday, % per holiday | 0.30 | 0.30 (4.8)\* |
| The same, without the days around the turn of a month, % per holiday |  | 0.30 (4.6)\* |
| The day before and the day after a holiday minus two average other days, % per holiday |  | 0.39 (4.0)\* |
| Market above Treasury bills on the day before a holiday, % per holiday |  | 0.34 (5.5)\* |
| … the same after trading costs |  | 0.24 (3.9)\* |

\* the 95% interval excludes “no effect”.

![The day before a holiday minus an average other day over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

On the last trading day before a holiday stocks rose far more than on other days. From 1963 to 1982 the US market, weighted by company size,
gained 0.364% on such a day and 0.026% on any other (p. 1614). With the same weight for every company it was 0.528% against 0.059%. Eight
such days a year, 3.19% of all, brought 34.7% of the return of twenty years.

They were not riskier: returns swung by 0.61% before holidays, by 0.78% otherwise. The holidays are New Year, Presidents' Day,
Good Friday, Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas.

## Reproduction

All that we can compare is reproduced.

<!-- table days -->
| Index | Window | Days before | Before a holiday % | Other days % | Ratio | Swing before % | Swing other % | Rises before % | Share of the return % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Weighted by size | Paper | 160 | 0.36 | 0.026 | 14.0 | 0.61 | 0.78 | 75.0 | 34.7 |
| Weighted by size | Sample | 160 | 0.37 | 0.026 | 14.3 | 0.60 | 0.78 | 75.6 | 34.6 |
| Every company alike | Paper | 160 | 0.53 | 0.059 | 8.90 | 0.66 | 0.79 | 85.6 |  |
| Every company alike | Sample | 160 | 0.50 | 0.057 | 8.65 | 0.60 | 0.73 | 86.2 | 22.9 |
<!-- /table -->

*Swing: standard deviation of the daily return. Shares are of sums of logarithms.*

We use the market of Kenneth French, which comes from the database of the paper (CRSP) and has the same 5,020 trading days, 160 of them before a holiday.
With equal weights we find 0.50%, the paper 0.53%. Ko and Yang find 0.49% with the paper's own index: it was probably corrected.

**The t-value is lower here: 4.8 instead of 6.9.** Our error allows good and bad stretches of years. A regression on all days, in which the days
before holidays have an error of their own, gives 5.4 ([controls](results/controls.csv)).

**It is not another calendar pattern.** Against the same weekdays 0.30% is left, as in the paper. Our own test: 67 of the 160 days lie at
the [turn of a month](../turn-of-the-month), when stocks rise anyway. The others alone give 0.30% (t = 4.6).

Seven of the eight holidays were ahead by 0.21% to 0.57%, Presidents' Day by nothing. With 20 days each, that may be luck
([holidays](results/holidays.csv)). The smallest companies were ahead by 0.46%, the largest by 0.30% ([sizes](results/sizes.csv)).

## After the sample

TODO after opening

## Can it be traded?

The paper's numbers contain a strategy: hold the market on the day before a holiday and Treasury bills otherwise. In the sample it
earned almost as much as holding stocks all year, with a sixth of the swings:

<!-- table strategies: Window, Strategy, Above bills % per year, Volatility % per year, Sharpe ratio, Share of the gain %, Share needed % -->
| Window | Strategy | Above bills % per year | Volatility % per year | Sharpe ratio | Share of the gain % | Share needed % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sample | Always in the market | 2.90 | 12.3 | 0.24 | 100 |  |
| Sample | Days before holidays, bills otherwise | 2.72 | 1.95 | 1.40 | 93.8 | 15.9 |
| Sample | The same after costs | 1.92 | 1.83 | 1.05 | 66.2 | 14.9 |
<!-- /table -->

*1963 to 1982. Days added up, not compounded. The last column: see "What Lean proves".*

The share of the gain exceeds the paper's 34.7% because it is measured above bills. We charge 0.10% for each of the eight round trips a year, more than a large
index fund cost [in 2015](https://thehedgefundjournal.com/the-big-picture-d1/) and far too little for the sample.

TODO after opening

## Who pays

**In the author's view** the gain "is not a reward for bearing extra risk" (p. 1614, as quoted by Smit and Smit). Whether the article names a loser we could not read.
The abstract says that returns are high "throughout the day"; an accident of closing prices would not show so.

**In the data.** If hurried buyers pushed the price up for one day, it should fall when the exchange opens again. It did not: the two days
around a holiday together were 0.39% ahead of two average days, no less than the first alone ([neighbours](results/neighbours.csv)).
[Meneu and Pardo (2001)](https://documentos.fedea.net/pubs/eee/eee95.pdf) say that the paper finds nothing unusual after holidays either. So whoever sold on the
day before could not, on average, buy back cheaper at once.

TODO after opening

**Why they accept it.** TODO after opening

**What changed.** TODO after opening

## What Lean proves

[`PreholidayReturns.lean`](PreholidayReturns.lean) takes any number of days known in advance, each with its own expected gain above bills, its own risk
(variance) and any distribution. One assumption is strong: the gains of different days are not correlated.

**When a few days beat the whole year** (`rule_beats_holding_iff`). Holding stocks on these days only has the higher Sharpe ratio (gain per unit of swing)
exactly when their share of the gain, after costs, is above the *square root* of their share of the risk. The paper's ratio of 14 and its "one
third" are one fact (`share_from_ratio`). *For a trader:* in the sample a share of 15.9% would have been enough (the theorem asks a little
less, for it does not count the switching as risk), and the days had 93.8%, or 66.2% after costs.

**What a reward for risk allows** (`no_calendar_beats_holding_iff`). No calendar fixed in advance, with any amounts, long or short, beats holding
always if and only if every day pays the same price for its risk. This is the paper's argument against a reward for risk (p. 1614), in both directions: a
calendar that truly beats holding proves that days are paid differently for the same risk. Dangers that daily swings do not show, such as bad news while the
exchange is closed, are left out.

**Only holidays count** (`holidays_needed`). However one weighs the days, if the estimate is right on average, thousands of other days do not
replace holidays. *For a trader:* if no day before a holiday swings by less than 0.61%, the premium of the paper needs at least 14 holidays, less than two
years, for a t-value of 2 on average. A quarter of it needs more than 200, or 26 years.

**What markets break.** Wild stretches do no harm, trends and reversals from day to day do. And the theorems speak of true averages, not samples: a calendar
found by looking at many looks better than it is ([proved here](../turn-of-the-month/TurnOfTheMonth.lean)). Examples in the file show that the
assumptions can hold together. Lean does not show who buys, or why.

## Deviations and limits

- **The article was not read.** Its numbers are second-hand, and the 0.338% is our subtraction. Its hourly prices are not public.
- **Later results were known before this design.** Ko and Yang cover 1983 to 2019: 0.14% before holidays with weights by size (t = 1.92 for the difference to
  other days) and 0.37% with equal weights (t = 6.76), nothing clear in the Dow, the S&P 500 or, by size,
  after taking out weekdays and New Year. Smit and Smit say that the paper itself found high returns from 1983 to 1986. In four indices from 1990 to April 2020, [Dumitriu and Stefanescu (2020)](https://mpra.ub.uni-muenchen.de/100463/) find gains
  three or four days before holidays and low returns after them. We chose all effects after reading this: they describe and do not test in advance. Only the years
  from 2020 on are new to us.
- **The calendar** follows the rules of the exchange: unexpected closings do not count. A holiday on a Saturday counts even when
  the exchange opened on the Friday; only so are there eight in every year, as in the paper.
- **The comparison** is with other days of the same calendar year. The days before Martin Luther King Day (since 1998) and Juneteenth (since 2022) count
  as other days; a table shows them apart after the opening.
- **Related studies.** [Turn of the month](../turn-of-the-month), [pre-FOMC drift](../pre-fomc-drift) and
  [moving-average timing](../moving-average-timing).
