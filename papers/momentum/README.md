# Do past winners keep winning?

Jegadeesh and Titman (1993), [Returns to Buying Winners and Selling Losers](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x),
*Journal of Finance* 48(1), 65–91. The authors published no code; the portfolios come from the
[data library of Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

> **Summary.** Buying the stocks that rose most in a year and selling those that fell most earned 1.31% a month in the paper and 1.33% in our
> reproduction. After the sample (1990–2026) half was left, 0.70% a month, but with so many sudden crashes that we can say neither that the effect is
> alive nor that it is dead. In the version that can be traded, weighted by company size, 0.84% is left before costs and 0.19% after them: a profit is
> not shown. Our data do not show who pays; other papers point to people who sell winners early or hold on to losers. Those who follow the rule lose
> in a few months when the market recovers and the prices of the losers jump (a loss of 45% in April 2009).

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **53%** of the effect in the sample (95% interval −5% to 129%). The drop is 0.63 (t = 1.40, p = 0.085).
- Half-life, if it decayed exponentially from the end of the sample: 17.5 years (95% interval: 0 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 93%; the smallest effect that would be found with a probability of 80% is 1.09. If half of the effect were lost, this would show as a drop with probability 42%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2002-10, from 1.36 to 0.33, p = 0.44 (searched from 1968-03 to 2023-09).

![Winners minus losers over time](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Winners minus losers*. Later data seen before this design existed, on 2026-12-24, while the first version of this study was written: *Winners minus losers, February to December; Loss in January; Winners minus the average decile; Average decile minus losers; Winners minus losers, stocks weighted by size*. The design was public in commit `3938fea` before the later data were opened on 2026-12-24. It was corrected after that, so it is no longer blind; the design used here is that of commit `32745cb` (opening 2, 2026-12-24). The deviations below say what changed. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Rank stocks by their return over the past 3 to 12 months, buy the best tenth and sell the worst tenth. Between 1965 and
1989 this earned about 1% per month, and 1.31% with a year of past returns. Part of the gain reverses in the two years
that follow, and in January the strategy loses.

## Reproduction

We use the ten portfolios of Kenneth French, ranked on the returns of months 12 to 2 before the holding month. The paper holds for three months and
does not skip a month; ours holds for one and skips the month between the ranking and the purchase. The result has the same size and the same January
pattern: a loss of 5.3% on average against 6.9% in the paper.

## After the sample

About half is left, but the answer is *inconclusive* rather than *decayed*: the interval for what is left runs from nothing to more than the original
effect. Even 37 years are short for a strategy whose returns swing this much. If half of the effect had been lost, the drop would have shown with a
probability of only 42%.

The average also hides two opposite things. Outside January the strategy still earns 1.34% per month, clearly above zero. The
damage is done in January and in a few violent months:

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

*Stocks weighted by size, 1927 to 2026. The two worst months ever were in 1932.*

Six of the eight came when the market had lost more than a fifth in two years. The losers are then the shares of companies close to failure, and their
prices jump when the market turns up. Daniel and Moskowitz ([2016](https://doi.org/10.1016/j.jfineco.2015.12.002)) study these crashes.

## Can it be traded?

A profit is not shown. The version that can be traded weights stocks by size. It has decayed, from 1.64% to 0.84% per month (p = 0.04, the probability
of such a drop by luck alone), and is still above zero before costs. About a third of each side is replaced every month, which costs 0.65% per month
according to Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063)). The 0.19% that remains cannot be told apart from zero. Their number
is an average over 1963 to 2013, so today's cost is probably lower. The fee for borrowing the losers is not included; it would raise the cost.

## Who pays

**In the authors' view** there are two candidates, and they say plainly that the paper "does not allow us to distinguish" between them (p. 90). Either
traders who chase past returns push prices too far, and they lose when prices come back. Or investors react too slowly to news about the next few
quarters; then those who sell a winner early or keep a loser pay.

**In the data** both sides contribute. Against the average decile (the mean of the ten portfolios), holders of losers gave up 0.69% per month in the
sample and 0.41% since; people who did not own the winners missed 0.63% and 0.29%. Since 1990 neither side alone is clearly above zero.

**Why they accept it.** Many investors sell winners to lock in a gain and hold losers to avoid admitting a loss. Grinblatt and Han
([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) show that such holders slow down the movement of the price, and that a measure of their
unrealised gains explains momentum in US stocks. Hong, Lim and Stein ([2000](https://doi.org/10.1111/0022-1082.00206)) add that bad news travels
slowly: momentum is stronger in stocks that few analysts follow, above all among losers. These sellers and holders do not compare themselves with a
strategy; they see only their own gain or loss. *This is evidence from other papers, not from our data.*

**What changed.** The most likely single break is in October 2002, close to the change to prices in cents and to the growth of funds that trade such
signals, but the test cannot confirm that there was a break at all (p = 0.44). A handful of months weighs as much as any slow decline:

<!-- table without_crashes -->
| Months | Number | Winners minus losers % | t |
| --- | ---: | ---: | ---: |
| All months after the sample | 442 | 0.70 | 1.88 |
| Without January 2001 and March to May 2009 | 438 | 1.04 | 3.07 |
<!-- /table -->

About half of the fall comes from those four months, which we picked after seeing them. *Whether the rest was bad luck or arbitrage (traders who use
the signal until little of it is left) remains open.*

## What Lean proves

[`Momentum.lean`](Momentum.lean) proves equation (3) of the paper. In a one-factor market, where one common factor moves all stocks and the rest is
news of single companies, the expected profit has three sources: stocks that always earn more, a factor that repeats itself, and company news absorbed
slowly. Without the first two, a profit requires slow news. The theorem assumes that no stock follows the market or another stock with a delay; real
stocks do, and this is a fourth source. The theorem weights every stock by its past return, while we hold only the best and the worst tenth.

**When it crashes.** [`MomentumOutcome.lean`](MomentumOutcome.lean): after a fall the strategy is short the market (it loses when the market rises),
because it has sold the stocks that move most with the market. This holds unless the ranking came from company news or from alphas, the returns that
the market does not explain. A rebound then costs the strategy the fall, times the rebound, times the spread of the betas (beta says how strongly a
stock moves with the market). The table of the worst months points that way but does not test it: it counts the fall over 24 months, the theorem over
the time in which stocks are ranked. Real betas change in a crash; those of the model do not.

**What a hedge leaves.** If, in the same model, betas are known and explain expected returns, a strategy that is hedged against the market earns
something exactly when prices absorb news slowly. With betas estimated only from data known at the time, Daniel and Moskowitz find no improvement.

**Why it cannot be told.** If the other months earn 1.04% and a crash loses 37%, twelve crashes in 442 months still leave a gain and thirteen leave
none; we saw four. These four still decide the verdict: without them the t-value (the average divided by its error) is 3.07 instead of 1.88, and it
falls mostly because they lower the average, not because they add noise. But we picked them after seeing them, so a profit is not shown, and the
answer stays *inconclusive*.

## Deviations and limits

- **The strategy is similar, not identical** (see the reproduction). Table IV of the paper, used for January, holds for six months.
- **The later data had been opened before.** The main effect and its cost were tested on 2026-12-23 in the old project, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml). The January, side and size effects were
  added after that and are descriptions, not tests made in advance.
- **An error was corrected after the results were known.** The first version of this page subtracted the cost of the strategy weighted by
  size and showed the result under the one weighted equally. A review by a second AI agent found it. The shared standard errors
  changed in the same review.
- **The portfolio is a paper portfolio.** Returns assume that every loser can be sold short at the closing price.
