# Do past winners keep winning?

Jegadeesh and Titman (1993), [Returns to Buying Winners and Selling Losers](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x),
*Journal of Finance* 48(1), 65–91. The authors published no code. The portfolios we use are in
[Kenneth French's data library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

> **Summary.** Buying last year's best stocks and shorting the worst made 1.31% a month in the paper, and we get 1.33% for the same years. Since 1990
> the gap has averaged 0.70%. That looks like half an effect, but every now and then momentum crashes so hard (in April 2009 the value-weighted
> version lost 45%) that 37 years of data still can't tell us whether the rest is real. The tradable version, which is value-weighted, has made 0.84%
> a month before costs and 0.19% after them, and 0.19% is well within luck. Our data don't show who is on the losing side. Other papers point to
> investors who sell their winners too early and hang on to their losers.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1965-01 to 1989-12 | 1965-01 to 1989-12 | 1927-01 to 1964-12 | 1990-01 to 2026-10 | 1990-01 to 1993-03 | 1993-04 to 2026-10 |
| **Winners minus losers**, % per month | 1.31 (3.7)\* | 1.33 (5.3)\* | 0.68 (1.9) | 0.70 (1.9) | 0.35 (0.5) | 0.73 (1.8) |
| Winners minus losers, February to December, % per month | 1.66 (6.7)\* | 1.93 (7.8)\* | 1.18 (3.0)\* | 1.34 (2.9)\* | 1.54 (2.8)\* | 1.32 (2.5)\* |
| Loss in January, % per January | 6.86 (3.5)\* | 5.27 (3.9)\* | 4.79 (3.2)\* | 6.30 (4.3)\* |  | 5.85 (4.2)\* |
| Winners minus the average decile, % per month |  | 0.63 (4.8)\* | 0.46 (2.5)\* | 0.29 (1.8) | 0.74 (1.6) | 0.25 (1.4) |
| Average decile minus losers, % per month |  | 0.69 (3.4)\* | 0.22 (1.0) | 0.41 (1.2) | −0.39 (−0.8) | 0.48 (1.3) |
| Winners minus losers, stocks weighted by size, % per month |  | 1.64 (5.8)\* | 1.08 (3.1)\* | 0.84 (2.5)\* | 2.30 (3.9)\* | 0.70 (1.9) |
| … the same after trading costs |  | 0.99 (3.5)\* | 0.43 (1.2) | 0.19 (0.6) | 1.65 (2.8)\* | 0.054 (0.1) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **53%** of the effect is left (95% interval −5% to 129%). The drop is 0.63 (t = 1.40, p = 0.085).
- If the effect decayed exponentially from the end of the sample, its half-life is 17.5 years (95% interval: 0 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 93%. Had half of it gone, that would have shown as a drop with probability 42%. The smallest effect found with a probability of 80% is 1.09.
- If there was one sudden break, its most likely date is 2002-10, from 1.36 to 0.33 (p = 0.44, searched from 1968-03 to 2023-09).

![Winners minus losers over time](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Winners minus losers*. Later data seen before this design existed, on 2026-12-24, while the first version of this study was written: *Winners minus losers, February to December; Loss in January; Winners minus the average decile; Average decile minus losers; Winners minus losers, stocks weighted by size*. The design was public in commit [`3938fea`](https://github.com/SamoraDC/AlphaOnTrial/blob/3938fea5d4/papers/momentum/study.toml) before the later data were opened on 2026-12-24. It was corrected after that, so it is no longer blind; the design used here is that of commit [`32745cb`](https://github.com/SamoraDC/AlphaOnTrial/blob/32745cb07e/papers/momentum/study.toml) (opening 2, 2026-12-24). The deviations below say what changed. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Rank stocks by their return over the past 3 to 12 months, buy the top tenth and short the bottom tenth. Between 1965 and 1989 this made about 1% a
month, or 1.31% when the ranking used a full year. Two details in the paper matter later on: part of the gain is given back over the next two years,
and January is a losing month.

## Reproduction

We didn't rebuild the portfolios stock by stock. Kenneth French publishes ten of them, ranked on the returns of months 12 to 2 before the holding
month, and those are the ones we use. They differ from the paper in two ways: the paper holds for three months and buys right after ranking, while
French's portfolios hold for one month and leave a month's gap in between. The result still lands in the same place, January included. We lose 5.3% in
an average January, the paper 6.9%.

## After the sample

About half of the effect is left, and still the verdict is *inconclusive* and not *decayed*. The interval for the share that survived runs from
nothing to more than the whole effect. For a strategy that swings this much, 37 years is not a long time: if half of the effect had really gone, we'd
have had a 42% chance of noticing.

The average also mixes two different stories. Outside January the strategy still makes 1.34% a month, clearly above zero. What hurts is January
itself, plus a few violent months:

<!-- table worst_months -->
| Month | Winners % | Losers % | Winners minus losers % | Market, 24 months before % |
| --- | ---: | ---: | ---: | ---: |
| 1932-08 | 16.2 | 93.8 | −77.7 | −67.6 |
| 1932-07 | 12.6 | 74.9 | −62.4 | −74.7 |
| 2009-04 | −0.12 | 45.1 | −45.2 | −40.5 |
| 1939-09 | 7.92 | 52.3 | −44.4 | −21.9 |
| 2001-01 | −5.81 | 36.0 | −41.8 | 10.7 |
| 2009-03 | 5.47 | 44.7 | −39.2 | −44.8 |
| 1938-06 | 10.2 | 43.6 | −33.4 | −28.2 |
| 2020-04 | 14.7 | 46.8 | −32.2 | −0.69 |
<!-- /table -->

*Value-weighted, 1927 to 2026. The two worst months on record are both from 1932.*

In six of these eight, the market had lost more than a fifth over the two years before. By then the losers are companies close to failure, and their
shares jump when the market turns. Daniel and Moskowitz ([2016](https://doi.org/10.1016/j.jfineco.2015.12.002)) study these crashes in detail.

## Can it be traded?

The tradable version is value-weighted. It went from 1.64% to 0.84% a month (p = 0.04, so luck alone would rarely do this), and before costs it is still
clearly above zero. The problem is turnover. About a third of each side is replaced every month, and at the costs that Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063)) estimate, this eats 0.65% a month. That leaves 0.19%, too little to tell from zero, so we can't show a
profit. The first version of this page got this wrong: it had subtracted the cost of the value-weighted strategy and shown the result under the
equal-weighted one. A review by a second AI agent caught it.

The cost estimate is an average over 1963 to 2013, so trading is probably cheaper today. On the other hand, nothing here pays for borrowing the losers,
and that would make it more expensive.

## Who pays

Jegadeesh and Titman see two possibilities and say plainly that the paper "does not allow us to distinguish" between them (p. 90). Either return
chasers push prices too far and lose when prices come back, or investors are slow to take in news about the next few quarters. In the second case the
bill goes to those who sell a winner early or sit on a loser.

In our numbers both sides of the trade contribute. Compared with the average decile, people who held the losers gave up 0.69% a month in the sample
and 0.41% since; people who didn't own the winners missed 0.63% and 0.29%. Since 1990 neither side is clearly above zero on its own.

Why would anyone keep paying? Many investors sell a winner to lock in the gain and keep a loser because selling it would mean admitting the loss.
Grinblatt and Han ([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) show that holders like these slow the price down, and that a measure of
their unrealised gains explains momentum in US stocks. Hong, Lim and Stein ([2000](https://doi.org/10.1111/0022-1082.00206)) add that bad news travels
slowly: momentum is stronger in stocks that few analysts follow, above all among the losers. All of this is evidence from other papers. Our data don't
say who trades.

If something changed at one point in time, the best guess is October 2002, close to the switch to prices in cents and to the rise of funds that trade
signals like this one. The test can't even confirm that there was a break, though (p = 0.44), and a handful of months weighs as much as any slow
decline:

<!-- table without_crashes -->
| Months | Number | Winners minus losers % | t |
| --- | ---: | ---: | ---: |
| All months after the sample | 442 | 0.70 | 1.88 |
| Without January 2001 and March to May 2009 | 438 | 1.04 | 3.07 |
<!-- /table -->

Those four months explain about half of the fall. We picked them after seeing them, so the second row is an illustration and not a result. Whether the
rest was bad luck, or traders using the signal until little of it was left, is still open.

## What Lean proves

Take a market where one common factor moves every stock and the rest is company news. The expected profit of momentum then has three sources: stocks that
always earn more, a factor that repeats itself, and company news that prices absorb slowly. Without the first two, a profit needs slow news. This is
equation (3) of the paper, and [`Momentum.lean`](Momentum.lean) proves it. The proof assumes that no stock follows the market or another stock with a
delay. Real stocks do, which would be a fourth source. It also weights every stock by its past return, while we hold only the top and the bottom tenth.

The crashes have their own theorem ([`MomentumOutcome.lean`](MomentumOutcome.lean)). After a fall in the market the strategy is short the market, because
the stocks it has sold are the ones that move most with it, unless the ranking came from company news or from alphas (returns that the market doesn't
explain). A rebound then costs the size of the fall, times the rebound, times the spread between the betas. The table of the worst months points the same
way, but it isn't a test of the theorem: it looks at the 24 months before, while the theorem looks at the months in which the stocks are ranked. And real
betas move in a crash. Those of the model stay put.

Can you hedge that away? In the model, if betas are known and explain expected returns, a strategy hedged against the market earns something if, and only
if, prices absorb news slowly. In practice betas have to be estimated from what was known at the time, and with those Daniel and Moskowitz find no
improvement.

The last theorem explains why we can't call it. If the other months earn 1.04% and a crash loses 37%, then twelve crashes in 442 months would still
leave a gain and thirteen would not. We saw four. Even those four decide the verdict: without them the t-value is 3.07 instead of 1.88, mostly because
they drag the average down and only a little because they add noise. But we chose them after the fact, so this doesn't show a profit, and the answer
stays *inconclusive*.

## Deviations and limits

- Known before the design: the main result. The effect and its cost had been tested on 2026-12-23 in the old project, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml), so this was not a blind test. The effects for
  January, for the two sides and for company size were added after that. They describe the data and test nothing that was fixed in advance.
- These are paper portfolios. The returns assume that every loser could be sold short at the closing price.
- Our strategy is similar to the one in the paper and not identical (see the reproduction). Table IV of the paper, which we use for January, holds for six
  months.
- The shared standard errors changed after the results were known, in the same review that found the error in the costs.
