# Do eight days a year earn a third of the stock market's return?

Ariel (1990), [High Stock Returns before Holidays: Existence and Evidence on Possible Causes](https://doi.org/10.1111/j.1540-6261.1990.tb03731.x),
*The Journal of Finance* 45(5), 1611–1626. **We could read only the [abstract](https://ideas.repec.org/a/bla/jfinan/v45y1990i5p1611-26.html)**: we found no legal
open copy. The numbers come from two papers that quote the article's tables,
[Smit and Smit (1998)](https://sajbm.org/index.php/sajbm/article/download/777/709) and
[Ko and Yang (2024)](https://doi.org/10.1561/104.00000111) ([copy](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf));
they agree wherever both quote a number. We found no code of the author.

> **Summary.** From 1963 to 1982 the US stock market rose 0.34% more on the trading day before a holiday than on an ordinary day; these eight days a
> year brought a third of the gain. We confirmed this with almost the same data. After the sample 0.096% was left, and since publication 0.076%,
> which may already be luck; only the smallest companies kept most of it, but there buying and selling is dearer and the closing price can mislead.
> Holding stocks only on these days shows no profit after costs (0.030% per holiday) and earns much less than staying invested all year. The payer
> is whoever sells one day too early, perhaps to avoid holding stocks over the holiday; this is a hypothesis, our data do not show who sells.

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
- Half-life, if it decayed exponentially from the end of the sample: 8.86 years (95% interval 1.94 to 30.0).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 0.11. The loss of half of it would show as a drop with probability 66%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 1976-12, from 0.41 to 0.11, p = 0.002 (searched from 1969-07 to 2020-05).

![The day before a holiday minus an average other day over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit `7755d5f` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

On the last trading day before a holiday stocks rose far more than on other days. From 1963 to 1982 the US market, weighted by company size,
gained 0.364% on such a day and 0.026% on any other (p. 1614). With the same weight for every company it was 0.528% against 0.059%. Eight
such days a year brought 34.7% of the return of twenty years.

They were not riskier: returns swung by 0.61% before holidays, by 0.78% otherwise. The holidays are New Year, Presidents' Day,
Good Friday, Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas.

## Reproduction

All that we can compare is reproduced: the rows *Paper* and *Sample*. The other rows are for the next section.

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

We use the market of Kenneth French, which comes from the database of the paper (CRSP) and has the same 5,020 trading days. With equal weights we find
0.50%, the paper 0.53%, Ko and Yang 0.49% with the paper's own index: it was probably corrected.

**The t-value is lower here: 4.8 instead of 6.9.** Our error allows good and bad stretches of years. A regression on all days gives 5.4
([controls](results/controls.csv)).

**It was not another calendar pattern.** Against the same weekdays 0.30% is left, as in the paper. Our own test: 67 of the 160 days lie at
the [turn of a month](../turn-of-the-month), when stocks rise anyway. The others alone give 0.30% (t = 4.6). Seven of the eight holidays were ahead,
Presidents' Day was not ([holidays](results/holidays.csv)).

## After the sample

**About a quarter is left in the market as a whole, and most of the effect only in the smallest companies.** The day before a holiday was 0.096% ahead
of other days (t = 2.7, 349 holidays), after 0.34%. *Decayed* says: above zero, and smaller than before. What is left may be 6% or 63%. Since the
publication it is 0.076% (t = 1.8), which may be chance. An unchanged effect could not have been missed. That anything is
left is less sure: Ko and Yang, with the plain test and the years to 2019, get t = 1.92, and away from the turn of the month our 0.13% (t = 1.9)
may be chance too.

**The sample was not a lucky one.** From 1926 to 1962 the day was 0.36% ahead (t = 5.5). And the readers of the article are unlikely to have caused
most of the fall: the likeliest break is in December 1976, fourteen years earlier, from 0.41% to 0.11% (p = 0.002), and between the sample and the
publication the average was already down to 0.19%. In the figure the effect is weak from about 1980 on, below zero in the middle of the 1990s,
and mostly a little above zero later.

**The smallest companies kept most, the largest least.** The smallest tenth is 0.37% ahead (t = 9.3), after 0.46%. The largest, which weighs most in
the market as a whole, shows 0.048%, which cannot be told from zero, after 0.30%. The eight between them kept 0.14% to 0.26% of 0.34% to 0.48%, each
clearly above zero ([sizes](results/sizes.csv)). With every company alike the day is 0.32% ahead (t = 8.0), but the very small ones are many and weigh
most there. Ko and Yang say that the premium "has largely become a small-firm effect" (p. 5); in our tenths it is missing only among the largest.

**Single holidays tell little.** Thanksgiving (0.22%, t = 2.7) is still clearly ahead, Good Friday (0.34%, t = 1.9) not clearly; the last day of the
year went from +0.42% to −0.11% (t = −1.2). The third day before a holiday is now 0.16% ahead (t = 3.3), once
nothing: one of eight days we looked at ([neighbours](results/neighbours.csv)). Such picks describe and do not test.

## Can it be traded?

**A profit is not shown, and whoever holds stocks only on these days now gives up most of what stocks pay.** The paper proposes no strategy; we take the
one in its numbers: the market on the day before a holiday, Treasury bills otherwise.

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
  holiday is left (t = 0.9), 0.24% a year above bills. Per unit of risk (Sharpe ratio) that is 0.10 against 0.53 for holding always, a clear
  difference (t = −2.5). Before costs the two cannot be told apart (t = −0.6).
- **The assumed cost decides the verdict.** We charge 0.10% per round trip. The CME Group, which sells the futures, counted [0.03% for them and 0.065%
  to 0.075% for funds](https://thehedgefundjournal.com/the-big-picture-d1/) in 2015. Below 0.06% the gain above bills would be clear, but part of it
  is what stocks pay on any day, and nothing shows that the rule would beat holding always. For the sample 0.10% is far too low.
- **Small companies are no way out that we can show.** Spreads there are "much wider"
  ([Jones 2002](https://business.columbia.edu/sites/default/files-efs/pubfiles/4048/A%20century%20of%20Market%20Liquidity%20and%20Trading%20Costs.pdf),
  p. 9). We have no cost for them; a round trip of 0.37% would take all.
- **For somebody who trades anyway** the day costs nothing extra: buy before it, sell after it. On average that was worth 0.096% after 1982.

## Who pays

**In the author's view** the gain "is not a reward for bearing extra risk" (p. 1614, as quoted by Smit and Smit). Whether the article names a loser we
could not read.

**In the data** the loser is whoever sold one close too early. They missed 0.34% in the sample and 0.096% since. If hurried buyers had pushed the
price up for a day, it should fall when the exchange opens again. In the sample it did not: the two days around a holiday were 0.39% ahead of two
average days. Before the sample (0.23%, t = 1.3) and after it (0.077%, t = 0.9) this is too uncertain to say.

**Why they accept it.** *Hypotheses, for prices do not show who trades.*

- *No shares over the holiday.* Somebody who fears news during the closure sells before it, some a day early. The loss was less than half of a usual
  day's swing, so it is hard to notice in one trade.
- *Short sellers* buy back before the closure and pay the higher price; a study of
  [New Zealand](https://repository.usp.ac.fj/id/eprint/7566/1/Firm_Size_%26_Pre_Holiday_Effect.pdf) lists this among the explanations (p. 172).
- *In small companies part of it may be no gain at all.* Keim ([1989](https://ideas.repec.org/p/fth/pennfi/22-89.html), abstract) finds that closing
  prices lean to the bid or the asking price in patterns, and that holiday effects are related to these. Then nobody loses what the index shows.

**What changed.**

- *Luck and risk* explain little of the fall: the effect was as large before the sample, and these days swing less than others, then and now (0.83%
  against 1.12%).
- *Knowing it was not enough.* Fields described the pattern in 1934 (Ko and Yang, p. 1), and it lived on for four decades. After the article,
  Chong and others ([2005](https://doi.org/10.1016/j.jimonfin.2005.08.015); abstract, seen only through a search engine) report losses before holidays
  from 1991 to 1997 and no effect from 1997 to 2003; what we saw does not say in which markets.
- *Trading became cheap.* From 1953 to 1975 half a spread and the commission took at least 1% each way, even in the largest companies; fixed
  commissions ended on 1 May 1975, and rates fell fast from 1976 (Jones, pp. 8–9). Futures on share indices came [in
  1982](https://sajbm.org/index.php/sajbm/article/download/777/709) (Smit and Smit, p. 121). Whoever paid 1% could not collect 0.34%. Later the
  largest companies, cheap to trade, lost most of the gain, and the smallest kept most of it. *A hypothesis:* the dates coincide, no more.

Our numbers speak against luck and against a risk that went away. They show that much of the fall came before the article, but not how much its readers
added later. They cannot tell cheaper trading from sellers who changed their habits.

## What Lean proves

[`PreholidayReturns.lean`](PreholidayReturns.lean) takes any number of days known in advance, each with its own expected gain above bills, its own risk
(variance) and any distribution. One assumption is strong: the gains of different days are not correlated.

- **When a few days beat the whole year** (`rule_beats_holding_iff`). Holding stocks on these days only has the higher Sharpe ratio exactly when their
  share of the gain, after costs, is above the *square root* of their share of the risk.
- **What a reward for risk allows** (`no_calendar_beats_holding_iff`). No calendar fixed in advance beats holding always if and only if every day pays
  the same price for its risk. That is the paper's argument (p. 1614), in both directions.
- **Only holidays count** (`holidays_needed`). Thousands of other days do not replace them. If no day before a holiday swings by less than 0.61%, a
  quarter of the paper's premium needs more than 200 holidays, or 26 years, for a t-value of 2 on average.

**What went wrong.** [`PreholidayReturnsOutcome.lean`](PreholidayReturnsOutcome.lean), for the same year of days:

- **The bar for leaving the market** (`rule_wins_iff`). A chosen day must earn more than its cost plus the root of the days' share of the risk times
  the gain of the whole year per chosen day. With our averages taken as the true ones, the bar was 0.16% in the sample and the days earned 0.34%. Now
  it is 0.26%, for the rest of the year pays more, and they earn 0.13%. Even free trades would need 0.16%. The smaller gain alone was enough: 0.34%
  would still clear the new bar, 0.13% misses the old one too (`after_the_sample`).
- **The bar for adding to it** (`tilt_helps_iff`). Who stays invested and only wants *more* money on these days needs the share of the risk, not its
  root: 0.12% now. The days pass by less than 0.01%, which may be chance. *For a trader:* a weak calendar effect can at best tilt a portfolio.
- **Closing prices hide the spread** (`closing_prices_hide_the_spread`). If shares close on average at least as near to the asking price before the
  holiday as the day before, whoever buys at the asking price and sells at the bid gets less than the index shows by at least the whole spread.

**What markets break.** Trends and reversals from day to day break the first assumption. The true averages are not known: that the days miss the bar
before costs may be chance; after our costs it is clear. Where closing prices lie between bid and asking price we have not measured. Lean does not
show who sells, or why.

## Deviations and limits

- **The article was not read.** Its numbers are second-hand, and the 0.338% is our subtraction.
- **Later results were known before this design.** Ko and Yang cover 1983 to 2019: 0.14% before holidays with weights by size (t = 1.92 for the
  difference to other days). [Dumitriu and Stefanescu (2020)](https://mpra.ub.uni-muenchen.de/100463/) find gains three or four days before holidays
  from 1990 to April 2020; our third day repeats this in much the same years. Only the years from 2020 on are new to us.
- **What could overturn the result:** quotes of small shares around holidays, and time: 285 holidays since the publication leave the rest open.
- **The calendar** follows the rules of the exchange: unexpected closings do not count, and a holiday on a Saturday counts even when the exchange
  opened on the Friday. The days before Martin Luther King Day (0.15%, t = 1.0) and Juneteenth (five days) count as other days.
