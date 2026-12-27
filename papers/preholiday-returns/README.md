# Do eight days a year earn a third of the stock market's return?

Ariel (1990), [High Stock Returns before Holidays: Existence and Evidence on Possible Causes](https://doi.org/10.1111/j.1540-6261.1990.tb03731.x),
*The Journal of Finance* 45(5), 1611–1626. **We could read only the [abstract](https://ideas.repec.org/a/bla/jfinan/v45y1990i5p1611-26.html)**,
because we found no legal open copy. The numbers come from two papers that quote the article's tables, [Smit and Smit
(1998)](https://sajbm.org/index.php/sajbm/article/download/777/709) and [Ko and Yang (2024)](https://doi.org/10.1561/104.00000111)
([copy](https://cfr.ivo-welch.info/published/papers/ko2021pre.pdf)). Wherever both quote a number, they agree. We found no code by the author.

> **Summary.** Much of this effect was gone before the article about it was printed. From 1963 to 1982 US stocks gained 0.34% more on the trading day
> before a holiday than on an average other day, and these eight days a year brought a third of the market's whole return. We confirm that with almost
> the same data. But the most likely break is in 1976, the lead has been 0.096% since 1983, and the 0.076% since publication is small enough to be
> luck. Only the smallest companies kept most of it, and there trading costs more and closing prices can mislead. A rule that owns stocks on these
> days only is left with 0.030% per holiday after costs, which may be nothing, and it earns much less than an investor who stays in all year. The gain
> is missed by people who sell one day too early, perhaps because they don't want to hold stocks over the holiday. That reason is a guess, since our
> data don't show who sells.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **28%** of the effect is left (95% interval 6% to 63%). The drop is 0.24 (t = 3.06, p = 0.004).
- If the effect decayed exponentially from the end of the sample, its half-life is 8.86 years (95% interval 1.94 to 30.0 years).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 66%. The smallest effect found with a probability of 80% is 0.11.
- If there was one sudden break, its most likely date is 1976-12, from 0.41 to 0.11 (p = 0.002, searched from 1969-07 to 2020-05).

![The day before a holiday minus an average other day over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit [`7755d5f`](https://github.com/SamoraDC/AlphaOnTrial/blob/7755d5ff44/papers/preholiday-returns/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Ariel took eight holidays (New Year, Presidents' Day, Good Friday, Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas) and looked
at the last trading day before each of them. From 1963 to 1982 the value-weighted US market gained 0.364% on such a day and 0.026% on any other (p.
1614). So eight days a year brought 34.7% of the return of twenty years. With the same weight for every company it was 0.528% against 0.059%.

The days before holidays weren't riskier either, with a standard deviation of 0.61% against 0.78% on other days.

## Reproduction

Everything that we can compare agrees with the paper. We use Kenneth French's returns of the US market, which come from the paper's own database
(CRSP) and have the same 5,020 trading days. In the table, the rows to compare are *Paper* and *Sample*; the others belong to the next section.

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

With equal weights we're slightly lower, at 0.50% instead of 0.53%. But Ko and Yang find 0.49% with the paper's own index, so that index was probably
corrected after the article. Our t-value for the main effect is also lower, 4.8 instead of 6.9, because we allow for good and bad stretches of years.
A regression on all days gives 5.4 ([controls](results/controls.csv)).

The holiday isn't another calendar pattern in disguise. Compared with other days of the same weekday, 0.30% is left, as in the paper. We also added a
test of our own. Of the 160 days, 67 lie at the [turn of a month](../turn-of-the-month), when stocks rise anyway, but the others alone give 0.30% as
well (t = 4.6). Nor does a single holiday make the result. Stocks gained more than on other days before seven of the eight, all but Presidents' Day
([holidays](results/holidays.csv)).

## After the sample

About a quarter of the lead is left in the market as a whole. Over 349 holidays the day has been 0.096% ahead of other days (t = 2.7), down from
0.34%, and what remains may be anything from 6% to 63%. That it shrank is hard to doubt, because these data would not have missed an unchanged effect.
It's less certain that anything is left. Since publication the lead has been 0.076% (t = 1.8), which may be chance. Ko and Yang, with a simple test
and the years to 2019, get t = 1.92, and away from the turn of the month our 0.13% (t = 1.9) may be chance too. The 285 holidays since publication
can't settle it, so more years could still change this answer.

The readers of the article are unlikely to have caused most of the fall, because it began too early. The most likely break is in December 1976,
fourteen years before publication, from 0.41% to 0.11% (p = 0.002). Between the end of the sample and publication the average was already down to
0.19%. In the figure the effect is weak from about 1980 on, below zero in the middle of the 1990s, and mostly a little above zero later. Nor was the
sample simply a lucky one: from 1926 to 1962 the day was 0.36% ahead (t = 5.5).

Most of the effect survives only in the smallest companies ([sizes](results/sizes.csv)). In the smallest tenth the lead went from 0.46% to 0.37% (t =
9.3). In the eight tenths in the middle it was 0.34% to 0.48% and is now 0.14% to 0.26%, still clearly above zero in each. The largest tenth has the
most weight in the market as a whole, and there it went from 0.30% to 0.048%, which can't be told from zero. With the same weight for every company
the day still looks strong, 0.32% ahead (t = 8.0), but then the many very small companies have most of the weight. Ko and Yang say that the premium
"has largely become a small-firm effect" (p. 5). In our tenths it is missing only among the largest.

Single holidays tell us little. Thanksgiving is still clearly ahead (0.22%, t = 2.7), Good Friday not clearly (0.34%, t = 1.9), and the last day of
the year went from +0.42% to −0.11% (t = −1.2). The third day before a holiday, which was not ahead in the sample, is now 0.16% ahead (t = 3.3). But
it's one of eight days that we looked at ([neighbours](results/neighbours.csv)), and picking single days like this describes the data and tests
nothing.

## Can it be traded?

The paper proposes no strategy, so we take the one that its numbers suggest: the market on the day before a holiday, Treasury bills otherwise. After
the sample each of these days made 0.13% above bills, which is clearly above zero (t = 3.9). A round trip costs 0.10%, and the 0.030% that remains may
be luck (t = 0.9). That's no profit that we can show, and an investor who follows the rule now gives up most of what stocks pay:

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

After costs that is 0.24% a year above bills. Per unit of risk it's far behind holding stocks always, with a Sharpe ratio of 0.10 against 0.53, a
clear difference (t = −2.5). Before costs the two can't be told apart (t = −0.6).

Our cost is a cautious one, and it decides the verdict. The CME Group, which sells index futures, put a round trip at [0.03% for them and 0.065% to
0.075% for funds](https://thehedgefundjournal.com/the-big-picture-d1/) in 2015. Below 0.06% the gain above bills would be clearly above zero. But a
part of that gain is what stocks pay on any day, and nothing shows that the rule would beat holding always. For the sample 0.10% is far too low.

Small companies may look like a way out, but we can't show that they are one. Their spread is "much wider" ([Jones
2002](https://business.columbia.edu/sites/default/files-efs/pubfiles/4048/A%20century%20of%20Market%20Liquidity%20and%20Trading%20Costs.pdf), p. 9).
We have no cost for them, and a round trip of 0.37% would take all of the gain. Quotes for these stocks around holidays could overturn our answer.

An investor who trades anyway can use the day at no extra cost, by buying before it or selling after it. On average that was worth 0.096% after 1982.

## Who pays

The losers sold one day too early. They missed 0.34% in the sample and 0.096% since. If hurried buyers had only pushed the price up for a day, it
should have fallen when the exchange opened again, and in the sample it did not: the two days around a holiday were 0.39% ahead of two average days.
Before the sample (0.23%, t = 1.3) and after it (0.077%, t = 0.9) this is too uncertain to say. Ariel writes that the gain "is not a reward for
bearing extra risk" (p. 1614, as quoted by Smit and Smit). We could not read whether the article names a loser.

Prices don't show who trades, so the reasons are guesses. People who fear news while the exchange is closed may sell before that, and some of them a
day too early. Since the loss was less than half of a usual day's swing, it's hard to notice in one trade. Short sellers may buy back before the
closure and pay the higher price, which a study of [New Zealand](https://repository.usp.ac.fj/id/eprint/7566/1/Firm_Size_%26_Pre_Holiday_Effect.pdf)
lists among the explanations (p. 172). In small companies, part of it may be no gain at all. Keim
([1989](https://ideas.repec.org/p/fth/pennfi/22-89.html), abstract) finds that closing prices lie nearer to the bid or to the asking price in regular
patterns, and that holiday effects are related to these patterns. In that case nobody loses what the index seems to gain.

One candidate for the fall is cheaper trading, although we know only that the dates coincide. From 1953 to 1975 half a spread and the commission
took at least 1% each way, even in the largest companies, and no trader who paid that could profit from a gain of 0.34%. Fixed commissions ended on 1
May 1975, and rates fell fast from 1976 (Jones, pp. 8–9). Futures on stock indices came [in
1982](https://sajbm.org/index.php/sajbm/article/download/777/709) (Smit and Smit, p. 121). Later the largest companies, whose stocks are cheap to
trade, lost most of the gain, and the smallest kept most of it. All this fits, but it remains a hypothesis, and sellers who changed their habits would
look the same in our numbers.

Knowing about the pattern was not enough to end it. Fields described it in 1934 (Ko and Yang, p. 1), and it lived on for four decades. We can't say
how much Ariel's readers added to the fall. After the article, Chong and others ([2005](https://doi.org/10.1016/j.jimonfin.2005.08.015); abstract,
seen only through a search engine) report losses before holidays from 1991 to 1997 and no effect from 1997 to 2003, but the part that we saw does not
say in which markets. Luck and a risk that went away explain little of the fall, because the effect was as large before the sample, and the days
before holidays swing less than others, then and now (0.83% against 1.12%).

## What Lean proves

If every day paid the same price for its risk, no calendar could beat staying invested. This is Ariel's argument (p. 1614), and
[`PreholidayReturns.lean`](PreholidayReturns.lean) proves it in both directions: no calendar fixed in advance does better than holding always if, and
only if, every day pays the same price for its risk (`no_calendar_beats_holding_iff`). The proof takes any number of days known in advance, each with
its own expected gain above bills, its own variance and any distribution, and stocks that earn more than bills over the year. Its strong assumption is
that the gains of different days are not correlated. Trends and reversals from day to day violate it.

A rule that holds stocks on a few days only has the higher Sharpe ratio exactly when these days' share of the gain, after costs, is above the *square
root* of their share of the risk (`rule_beats_holding_iff`). In the table of strategies this is the "share needed". The third theorem is about
patience, and it holds even if stocks earn no more than bills (`holidays_needed`). How surely the premium can be measured depends on the number of
holidays, and thousands of other days do not replace them. If no day before a holiday swings by less than 0.61%, it takes more than 200 holidays, or
26 years, until a quarter of the paper's premium has a t-value of 2 on average.

Why did the rule stop working? Under the assumptions of the first two theorems, [`PreholidayReturnsOutcome.lean`](PreholidayReturnsOutcome.lean) turns
the condition into a bar that a chosen day must pass (`rule_wins_iff`). The bar is the trading cost of the day, plus the square root of the chosen
days' share of the risk times the gain of the whole year per chosen day. With our averages taken as the true ones, it was 0.16% in the sample, and the
days earned 0.34%. Now it is 0.26%, because the rest of the year pays more, and the days earn 0.13%. Even with free trading the bar would be 0.16%.
With our costs the smaller gain alone was enough to miss it: 0.34% would still clear the new bar, and 0.13% misses the old one too
(`after_the_sample`).

An investor who stays in the market and only puts *more* money into stocks on these days faces a lower bar, with the share of the risk instead of its
root (`tilt_helps_iff`). It's 0.12% now, and the days pass it by less than 0.01%, which may be chance. So a weak calendar effect is at best a reason
to hold a little more on some days, not to leave the market on the others.

The last theorem is about closing prices, which hide the spread (`closing_prices_hide_the_spread`). Suppose that stocks close, on average, at least as
near to the asking price on the day before the holiday as on the day before that. Then a trader who buys at the asking price and sells at the bid gets
less than the index shows, by at least the whole spread. We have not measured where closing prices lie between the two.

The true averages are not known either. That the days miss the bar before costs may be chance, but after our costs it's clear. And Lean does not show
who sells, or why.

## Deviations and limits

- Known before the design: the later results of others. Ko and Yang cover 1983 to 2019 and find 0.14% before holidays with weights by size (t = 1.92
  for the difference to other days). [Dumitriu and Stefanescu (2020)](https://mpra.ub.uni-muenchen.de/100463/) find gains three or four days before
  holidays from 1990 to April 2020, and our third day repeats this in much the same years. Only the years from 2020 on are new to us.
- We did not read the article. Its numbers are second-hand, and the 0.338% is a difference that we computed from them.
- The calendar follows the rules of the exchange. Unexpected closings do not count, and a holiday on a Saturday counts even when the exchange opened
  on the Friday. The days before Martin Luther King Day (0.15%, t = 1.0) and Juneteenth (five days) count as other days.
