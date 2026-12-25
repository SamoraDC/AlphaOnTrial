# Do eight days a year earn a third of the stock market's return?

Ariel (1990), [High Stock Returns before Holidays: Existence and Evidence on Possible Causes](https://doi.org/10.1111/j.1540-6261.1990.tb03731.x),
*The Journal of Finance* 45(5), 1611–1626. **We could read only the [abstract](https://ideas.repec.org/a/bla/jfinan/v45y1990i5p1611-26.html)**: we
found no legal open copy. The numbers come from two papers that quote the article's tables, [Smit and Smit
(1998)](https://sajbm.org/index.php/sajbm/article/download/777/709) and [Ko and Yang (2024)](https://doi.org/10.1561/104.00000111)
([copy](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf)); they agree wherever both quote a number. We found no code by the author.

> **Summary.** From 1963 to 1982 the US stock market rose 0.34% more on the trading day before a holiday than on an average other day; these eight
> days a year brought a third of the whole gain. We confirmed this with almost the same data. After the sample 0.096% was left, and since publication
> 0.076%, which may already be luck; only the smallest companies kept most of it, but their stocks cost more to trade and their closing prices can
> mislead. We cannot show a profit after costs for somebody who holds stocks only on these days (0.030% per holiday, which may be luck), and they earn
> much less than somebody who stays invested all year. The payers are people who sell one day too early, perhaps to avoid holding stocks over the
> holiday; this is a hypothesis, because our data do not show who sells.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **decayed** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1963-01 to 1982-12 | 1963-02 to 1982-12 | 1926-07 to 1962-12 | 1983-02 to 2026-09 | 1983-02 to 1990-12 | 1991-02 to 2026-09 |
| **The day before a holiday minus an average other day**, % per holiday | 0.34 (6.9)\* | 0.34 (4.8)\* | 0.36 (5.5)\* | 0.096 (2.7)\* | 0.19 (4.4)\* | 0.076 (1.8) |
| The same, every company with the same weight, % per holiday | 0.47 (8.8)\* | 0.44 (7.3)\* | 0.45 (6.2)\* | 0.32 (8.0)\* | 0.38 (9.9)\* | 0.31 (6.7)\* |
| The same, compared with other days of the same weekday, % per holiday | 0.30 | 0.30 (4.8)\* | 0.32 (4.6)\* | 0.097 (2.7)\* | 0.17 (3.3)\* | 0.082 (2.0) |
| The same, without the days around the turn of a month, % per holiday |  | 0.30 (4.6)\* | 0.27 (4.6)\* | 0.13 (1.9) | 0.19 (2.9)\* | 0.11 (1.4) |
| The day before and the day after a holiday minus two average other days, % per holiday |  | 0.39 (4.0)\* | 0.23 (1.3) | 0.077 (0.9) | 0.11 (0.9) | 0.069 (0.7) |
| Market above Treasury bills on the day before a holiday, % per holiday |  | 0.34 (5.5)\* | 0.38 (5.8)\* | 0.13 (3.9)\* | 0.21 (4.5)\* | 0.11 (2.9)\* |
| … the same after trading costs |  | 0.24 (3.9)\* | 0.28 (4.3)\* | 0.030 (0.9) | 0.11 (2.3) | 0.013 (0.3) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **28%** of the effect in the sample (95% interval 6% to 63%). The drop is 0.24 (t = 3.06, p = 0.004).
- Half-life, if it decayed exponentially from the end of the sample: 8.86 years (95% interval 1.94 to 30.0 years).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect that would be found with a probability of 80% is 0.11. If half of the effect were lost, this would show as a drop with probability 66%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 1976-12, from 0.41 to 0.11, p = 0.002 (searched from 1969-07 to 2020-05).

![The day before a holiday minus an average other day over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit `7755d5f` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

On the last trading day before a holiday stocks rose far more than on other days. From 1963 to 1982 the US market, weighted by company size,
gained 0.364% on such a day and 0.026% on any other (p. 1614). With the same weight for every company it was 0.528% against 0.059%. Eight
such days a year brought 34.7% of the return of twenty years.

They were not riskier: returns swung by 0.61% before holidays and by 0.78% on other days. The holidays are New Year, Presidents' Day, Good Friday,
Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas.

## Reproduction

Everything that we can compare is reproduced, as the rows *Paper* and *Sample* show. The other rows belong to the next section.

<!-- table days -->
| Index | Window | Days before | Before a holiday % | Other days % | Ratio | Swing before % | Swing other % | Rises before % | Share of the return % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Weighted by size | Paper | 160 | 0.36 | 0.026 | 14.0 | 0.61 | 0.78 | 75.0 | 34.7 |
| Weighted by size | Before the sample | 293 | 0.38 | 0.027 | 14.0 | 0.87 | 1.17 | 76.8 | 35.0 |
| Weighted by size | Sample | 160 | 0.37 | 0.026 | 14.3 | 0.60 | 0.78 | 75.6 | 34.6 |
| Weighted by size | After the sample | 349 | 0.14 | 0.048 | 3.01 | 0.83 | 1.12 | 60.2 | 9.94 |
| Every company alike | Paper | 160 | 0.53 | 0.059 | 8.90 | 0.66 | 0.79 | 85.6 |  |
| Every company alike | Before the sample | 293 | 0.53 | 0.081 | 6.56 | 1.07 | 1.29 | 80.9 | 17.4 |
| Every company alike | Sample | 160 | 0.50 | 0.057 | 8.65 | 0.60 | 0.73 | 86.2 | 22.9 |
| Every company alike | After the sample | 349 | 0.39 | 0.068 | 5.76 | 0.86 | 1.09 | 74.5 | 16.9 |
<!-- /table -->

*Swing: standard deviation of the daily return. Shares are of sums of logarithms.*

We use Kenneth French's returns of the US market, which come from the database of the paper (CRSP) and have the same 5,020 trading days. With equal
weights we find 0.50% and the paper 0.53%. Ko and Yang find 0.49% with the paper's own index, so this index was probably corrected after the paper.

**The t-value is lower here: 4.8 instead of 6.9.** The t-value is an average divided by its uncertainty; above about two, luck alone is an unlikely
explanation. Our measure of the uncertainty allows for good and bad stretches of years. A regression on all days gives 5.4
([controls](results/controls.csv)).

**It was not another calendar pattern.** Compared with other days of the same weekday, 0.30% is left, as in the paper. We added a test of our own: 67
of the 160 days lie at the [turn of a month](../turn-of-the-month), when stocks rise anyway. The others alone give 0.30% (t = 4.6). Before seven of
the eight holidays stocks gained more than on other days; Presidents' Day is the exception ([holidays](results/holidays.csv)).

## After the sample

**About a quarter is left in the market as a whole, and most of the effect only in the smallest companies.** The day before a holiday was 0.096% ahead
of other days (t = 2.7, 349 holidays), after 0.34% in the sample. The verdict *decayed* says that the effect is above zero, and smaller than before.
What is left may be anything from 6% to 63%. Since publication the lead is 0.076% (t = 1.8), which may be chance. If the effect had not changed, these
data would not have missed it. It is less certain that anything is left: Ko and Yang, with a simple test and the years to 2019, get t = 1.92, and away
from the turn of the month our 0.13% (t = 1.9) may be chance too.

**The sample was not a lucky one.** From 1926 to 1962 the day was 0.36% ahead (t = 5.5). And the readers of the article are unlikely to have caused
most of the fall: the likeliest break is in December 1976, fourteen years earlier, from 0.41% to 0.11% (p = 0.002), and between the end of the sample
and publication the average was already down to 0.19%. In the figure the effect is weak from about 1980 on, below zero in the middle of the 1990s, and
mostly a little above zero later.

**The smallest companies kept most, the largest least.** The smallest tenth is 0.37% ahead (t = 9.3), after 0.46%. The largest tenth, which has the
most weight in the market as a whole, shows 0.048%, which cannot be told from zero, after 0.30%. The eight tenths between them still show 0.14% to
0.26%, after 0.34% to 0.48%, and each is clearly above zero ([sizes](results/sizes.csv)). With the same weight for every company, the day is 0.32%
ahead (t = 8.0), but there the many very small companies have most of the weight. Ko and Yang say that the premium "has largely become a small-firm
effect" (p. 5); in our tenths it is missing only among the largest.

**Single holidays tell little.** Thanksgiving (0.22%, t = 2.7) is still clearly ahead, Good Friday (0.34%, t = 1.9) not clearly; the last day of the
year went from +0.42% to −0.11% (t = −1.2). The third day before a holiday is now 0.16% ahead (t = 3.3) and was not ahead in the sample, but it is one
of eight days that we looked at ([neighbours](results/neighbours.csv)). Picking single days in this way describes the data and tests nothing.

## Can it be traded?

**A profit is not shown, and anybody who holds stocks only on these days now gives up most of what stocks pay.** The paper proposes no strategy, so we
take the one that its numbers suggest: the market on the day before a holiday, Treasury bills otherwise.

<!-- table strategies: Window, Strategy, Above bills % per year, Volatility % per year, Sharpe ratio, Share of the gain %, Share needed % -->
| Window | Strategy | Above bills % per year | Volatility % per year | Sharpe ratio | Share of the gain % | Share needed % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Before the sample | Always in the market | 9.50 | 19.5 | 0.49 | 100 |  |
| Before the sample | Days before holidays, bills otherwise | 3.05 | 2.69 | 1.14 | 32.1 | 13.7 |
| Before the sample | The same after costs | 2.25 | 2.59 | 0.87 | 23.7 | 13.2 |
| Sample | Always in the market | 2.90 | 12.3 | 0.24 | 100 |  |
| Sample | Days before holidays, bills otherwise | 2.72 | 1.95 | 1.40 | 93.8 | 15.9 |
| Sample | The same after costs | 1.92 | 1.83 | 1.05 | 66.2 | 14.9 |
| After the sample | Always in the market | 9.40 | 17.6 | 0.53 | 100 |  |
| After the sample | Days before holidays, bills otherwise | 1.04 | 2.38 | 0.44 | 11.0 | 13.5 |
| After the sample | The same after costs | 0.24 | 2.35 | 0.10 | 2.58 | 13.3 |
<!-- /table -->

*Days added up, not compounded. Last column: see "What Lean proves".*

- **A small gain against a cautious cost.** Before costs the days earn 0.13% each above bills, which is clear (t = 3.9). After costs 0.030% per
  holiday is left (t = 0.9), 0.24% a year above bills. Per unit of risk (Sharpe ratio: the gain above bills divided by the volatility) that is 0.10
  against 0.53 for holding always, a clear difference (t = −2.5). Before costs the two cannot be told apart (t = −0.6).
- **The assumed cost decides the verdict.** We charge 0.10% per round trip (buying once and selling once). The CME Group, which sells index futures,
  put the cost at [0.03% for them and 0.065% to 0.075% for funds](https://thehedgefundjournal.com/the-big-picture-d1/) in 2015. With a cost below
  0.06% the gain above bills would be clearly above zero, but part of it is what stocks pay on any day, and nothing shows that the rule would beat
  holding always. For the sample 0.10% is far too low.
- **We cannot show that small companies are a way out.** The spread, the gap between the asking price of those who sell and the bid of those who buy,
  is "much wider" there ([Jones
  2002](https://business.columbia.edu/sites/default/files-efs/pubfiles/4048/A%20century%20of%20Market%20Liquidity%20and%20Trading%20Costs.pdf), p. 9).
  We have no cost for them; a round trip of 0.37% would take all of the gain.
- **For somebody who trades anyway** using the day costs nothing extra: they can buy before it or sell after it. On average that was worth 0.096%
  after 1982.

## Who pays

**In the author's view** the gain "is not a reward for bearing extra risk" (p. 1614, as quoted by Smit and Smit). We could not read whether the
article names a loser.

**In the data** the losers are people who sold one day too early. They missed 0.34% in the sample and 0.096% since. If hurried buyers had pushed the
price up for a day, it should fall when the exchange opens again. In the sample it did not: the two days around a holiday were 0.39% ahead of two
average days. Before the sample (0.23%, t = 1.3) and after it (0.077%, t = 0.9) this is too uncertain to say.

**Why they accept it.** *These are hypotheses, because prices do not show who trades.*

- *No stocks over the holiday.* People who fear news while the exchange is closed sell before that, and some of them sell a day too early. The loss
  was less than half of a usual day's swing, so it is hard to notice in one trade.
- *Short sellers* buy back before the closure and pay the higher price; a study of
  [New Zealand](https://repository.usp.ac.fj/id/eprint/7566/1/Firm_Size_%26_Pre_Holiday_Effect.pdf) lists this among the explanations (p. 172).
- *In small companies part of it may be no gain at all.* Keim ([1989](https://ideas.repec.org/p/fth/pennfi/22-89.html), abstract) finds that closing
  prices lie nearer to the bid or to the asking price in regular patterns, and that holiday effects are related to these patterns. In that case nobody
  loses what the index seems to gain.

**What changed.**

- *Luck and risk* explain little of the fall: the effect was as large before the sample, and these days swing less than others, then and now (0.83%
  against 1.12%).
- *Knowing it was not enough.* Fields described the pattern in 1934 (Ko and Yang, p. 1), and it lived on for four decades. After the article, Chong
  and others ([2005](https://doi.org/10.1016/j.jimonfin.2005.08.015); abstract, seen only through a search engine) report losses before holidays from
  1991 to 1997 and no effect from 1997 to 2003; the part that we saw does not say in which markets.
- *Trading became cheap.* From 1953 to 1975 half a spread and the commission took at least 1% each way, even in the largest companies; fixed
  commissions ended on 1 May 1975, and rates fell fast from 1976 (Jones, pp. 8–9). Futures on stock indices came [in
  1982](https://sajbm.org/index.php/sajbm/article/download/777/709) (Smit and Smit, p. 121). Anybody who paid 1% could not profit from a gain of
  0.34%. Later the largest companies, whose stocks are cheap to trade, lost most of the gain, and the smallest kept most of it. *This is a
  hypothesis:* we know only that the dates coincide.

Our numbers speak against luck and against a risk that went away. They show that much of the fall came before the article, but not how much its readers
added later. They cannot tell cheaper trading from sellers who changed their habits.

## What Lean proves

[`PreholidayReturns.lean`](PreholidayReturns.lean) takes any number of days known in advance, each with its own expected gain above bills, its own
risk (variance) and any distribution. One assumption is strong: the gains of different days are not correlated. Except in the last result, stocks must
also earn more than bills over the year.

- **When a few days beat the whole year** (`rule_beats_holding_iff`). Holding stocks on these days only has the higher Sharpe ratio exactly when their
  share of the gain, after costs, is above the *square root* of their share of the risk.
- **What a reward for risk allows** (`no_calendar_beats_holding_iff`). No calendar fixed in advance beats holding always if and only if every day pays
  the same price for its risk. That is the paper's argument (p. 1614), in both directions.
- **Only holidays count** (`holidays_needed`). How surely the premium can be measured depends on the number of holidays, and thousands of other days
  do not replace them. If no day before a holiday swings by less than 0.61%, it takes more than 200 holidays, or 26 years, until a quarter of the
  paper's premium has a t-value of 2 on average.

**What went wrong.** [`PreholidayReturnsOutcome.lean`](PreholidayReturnsOutcome.lean), for the same year of days, again with stocks that earn more
than bills:

- **The bar for leaving the market** (`rule_wins_iff`). A chosen day must earn more than a bar. The bar is the trading cost of the day plus a product:
  the square root of the chosen days' share of the risk, times the gain of the whole year divided by the number of chosen days. With our averages
  taken as the true ones, the bar was 0.16% in the sample and the days earned 0.34%. Now it is 0.26%, because the rest of the year pays more, and the
  days earn 0.13%. Even if trading were free, the bar would be 0.16%. With our costs the smaller gain alone was enough to miss the bar: 0.34% would
  still clear the new bar, and 0.13% misses the old one too (`after_the_sample`).
- **The bar for holding more on these days** (`tilt_helps_iff`). Somebody who stays invested and only puts *more* money into stocks on these days
  faces a lower bar, with the share of the risk instead of its root: 0.12% now. The days pass it by less than 0.01%, which may be chance. *For a
  trader:* a weak calendar effect is at best a reason to hold a little more on some days, not to leave the market on the others.
- **Closing prices hide the spread** (`closing_prices_hide_the_spread`). Suppose that stocks close, on average, at least as near to the asking price
  on the day before the holiday as on the day before that. Then a trader who buys at the asking price and sells at the bid gets less than the index
  shows, and at least the whole spread is missing.

**Where real markets differ.** Trends and reversals from day to day violate the assumption that days are not correlated. The true averages are not
known: it may be chance that the days miss the bar before costs; after our costs it is clear. We have not measured where closing prices lie between
the bid and the asking price. Lean does not show who sells, or why.

## Deviations and limits

- **The article was not read.** Its numbers are second-hand, and the 0.338% is a difference that we computed from them.
- **Later results were known before this design.** Ko and Yang cover 1983 to 2019: 0.14% before holidays with weights by size (t = 1.92 for the
  difference to other days). [Dumitriu and Stefanescu (2020)](https://mpra.ub.uni-muenchen.de/100463/) find gains three or four days before holidays
  from 1990 to April 2020; our third day repeats this in much the same years. Only the years from 2020 on are new to us.
- **What could overturn the result:** quotes for the stocks of small companies around holidays, and more years: the 285 holidays since publication
  cannot settle whether anything is left.
- **The calendar** follows the rules of the exchange: unexpected closings do not count, and a holiday on a Saturday counts even when the exchange
  opened on the Friday. The days before Martin Luther King Day (0.15%, t = 1.0) and Juneteenth (five days) count as other days.
