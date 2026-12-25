# Does the part of a price that the market does not explain come back?

Avellaneda and Lee (2010), [Statistical arbitrage in the US equities market](https://doi.org/10.1080/14697680903124632), *Quantitative Finance* 10(7),
761–782. We read the authors' [working paper](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071108.pdf) of 11 July 2008 and cite its pages. We
found no code.

> **Summary.** The paper takes the part of a stock's price that the market and the industry do not explain and bets that it returns to its usual
> level. In the United States, from 1997 to 2007, this gave a Sharpe ratio (gain per unit of risk) of 1.44 a year after costs. The calculation cannot
> be repeated, because the data are not free; we applied the same rule to the 50 most traded futures of Binance, almost all of them on crypto. From
> 2021 to 2026 the ratio was −0.40 with the paper's costs and −0.51 with ours: the gain did not appear, and the loss may be chance. So we cannot show
> that the rule can be traded at a profit, and the reason is that it had no gain even before costs. Repeated every four hours, the rule clearly loses,
> because it trades five and a half times as much and earns no more. We found nobody who loses to the rule. Its followers are the ones who pay: to the
> exchange, to those who quote the prices and to the traders on the other side of the contracts.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **absent** | **not shown** |

| Estimate (t) | Published | Ours, days used to write the code | Ours, all other days |
| --- | ---: | ---: | ---: |
|  | 1997-01 to 2007-12 | 2020-01 to 2020-12 | 2021-01 to 2026-12 |
| **Sharpe ratio of the residual strategy (paper: 15 factors; here: factors for 55% of the variance)**, a year | 1.44 | −2.97 (−2.9)\* | −0.40 (−1.2) |
| … the same after trading costs |  | −3.03 (−2.9)\* | −0.51 (−1.5) |
| The same with five factors, a fixed number as in the paper, a year |  | −3.83 (−4.3)\* | −0.64 (−1.6) |
| … the same after trading costs |  | −3.95 (−4.4)\* | −0.79 (−1.9) |
| The same with returns in trading time, a year | 0.80 | −2.58 (−2.4)\* | −0.49 (−1.3) |
| … the same after trading costs |  | −2.66 (−2.5)\* | −0.60 (−1.6) |
| The same every four hours, a year |  | −2.58 (−2.5)\* | −1.75 (−3.9)\* |
| … the same after trading costs |  | −3.11 (−3.1)\* | −2.44 (−5.4)\* |
| More gained in a week when the price ran away on little volume, % |  | −6.97 (−7.9)\* | 0.39 (0.4) |

\* the 95% interval excludes “no effect”.

- Size against the published number: −28% (95% interval −74% to 18%). Another market or period is used, so a difference may come from the market and not from time.

![Sharpe ratio of the residual strategy (paper: 15 factors; here: factors for 55% of the variance) over time](results/effect.svg)

Data: 46,575 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `4908e2d` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A share moves with the market and its industry, and a part of its move is its own. The authors remove the common moves with a few factors. These are
either the principal components of the correlations (the baskets of shares that explain most of the common movement) or funds that hold one industry.
Then they add up what is left. This residual, they say, swings around a middle. Its distance from the middle, counted in standard deviations, is the
*score*. When the residual is 1.25 standard deviations below the middle, they buy the share and sell the factors against it; when it is as far above,
they do the opposite; and they close the position when the residual is near the middle again. With 15 factors this earned a Sharpe ratio of 1.44 a
year after costs of 0.05% per trade, from 1997 to 2007 (abstract, Table 19). The gain was already fading: 0.9 from 2003 to 2007, and −0.7 in 2007.

## Reproduction

Price histories of US shares that include delisted companies have to be bought, so we cannot recompute the paper's numbers: *not testable*. We run the
same rule on another market: all futures that Binance has listed against USDT, a digital dollar, since 2020, nearly all of them on coins, delisted
ones included. On each day the 50 with the largest traded value over the last 30 days take part. The thresholds, the window of 60 days and the limit
of 30 days for the return to the middle are those of the paper. Orders are filled five minutes after the close that gives the signal.

**How many factors?** The paper takes 15 for some 1400 shares (Figure 7); these explain about half of the variance (p. 6). In a second version it
takes as many factors as are needed to explain 55%. That version had a Sharpe ratio of 0.7 from 2003 to 2007, against 0.9 with 15 factors (Table 27).
Only the second version can be carried over to another market, and there it means few factors: one on most days of 2020 and 2.3 on average since then,
because coins move together so strongly. The 1.44 above belongs to the first version; it is the number the paper is known for. We also run the paper's
version in *trading time*, in which a move on little volume counts more and a move on much volume counts less.

**We used 2020 to write the code.** The rule lost money in that year, with a Sharpe ratio of −3.0 after the costs of the paper (t = −2.9, that is, 2.9
standard errors below zero). The residuals did not come back but moved further away: contracts with a high score rose further and those with a low
score fell further (tables of 2020 in commit `4908e2d`). We did not reverse the rule after seeing this. A second program, written only from the
article and the raw price data, gives the same Sharpe ratio.

## After the sample

**The gain of the paper did not appear.** From 2021 to 2026 the Sharpe ratio was −0.40 a year after the costs of the paper (t = −1.2, interval −1.06
to 0.26). *Absent* means: not shown to be above zero, and less than half of the published size. The data are precise enough to say so: the full 1.44
is more than four times the standard error of 0.33, and even half of it lies outside the interval. It is not shown that the rule loses. Six of the
eight other versions give −0.35 to −0.73 ([table](results/versions.csv)); the other two, one better and one worse, are described below. All our data
are later than the article, so we cannot compare the time before and after its publication or measure how fast the gain declined.

**2020 misled us, but not in the usual way.** With a t-value of −2.9 it looked as if one should do the opposite of the rule. Since then the opposite
would have earned 1.9% a year before costs and paid 4.1% in costs. Our study of [crashes](../intraday-crash-reversal) had the reverse surprise: a good
2020 and losses later. A t-value measures how much luck there can be in the days of one year, not whether the next year will be similar. The years
differ ([table](results/years.csv)): after the paper's costs −1.80 in 2021 and −0.83 in 2022, 1.09 in 2023 and 0.80 in 2024, −0.21 in 2025 and −0.49
in 2026.

**How far did prices come back?** Not far enough in the time that the rule holds a position. The table shows how the price of a contract moved in the
days after its score was measured, compared with the average contract that has a score. The rule needs a rise in the first group and a fall in the
last.

<!-- table reach -->
| Days | Score below -1.25, % | Score -1.25 to 0, % | Score 0 to 1.25, % | Score above 1.25, % |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.064 | −0.022 | 0.011 | −0.10 |
| 2 | 0.092 | −0.011 | −0.058 | −0.032 |
| 3 | 0.060 | −0.038 | −0.053 | 0.081 |
| 5 | −0.15 | −0.041 | −0.11 | −0.095 |
| 10 | 0.13 | −0.25 | 0.077 | −0.46 |
| 20 | 0.24 | −0.44 | 0.19 | −0.80 |
| 30 | 0.095 | −0.46 | 0.26 | −1.24 |
<!-- /table -->

After one day both outer groups have moved in the right direction, but only by about a tenth of a percent or less. After five days the cheap contracts
(the first group) had fallen a little further, and the two sides together had gained nothing. Only after ten days or more did the expensive ones (the
last group) lag behind, by 0.46% to 1.2%. That is more than the cost of a round trip, one purchase and one sale (0.15%, or up to twice that with the
hedge, the factors sold against the position). But the table leaves out the hedge and funding, the payments between buyers and sellers of a future,
and the rule often closes the position earlier: with 0.41 of the capital invested and 0.15 traded a day, a dollar stays invested for about five days.
Two checks that are not in the saved tables show that neither outer group is clearly different from zero, and that most positions, though not all, are
closed within ten days.

**One version did better.** Without the constant in the regression the Sharpe ratio was 0.41 before costs, 0.10 after the paper's and −0.05 after
ours. There may be a reason: with the constant, half of the score depends on an old price (statement 3 below). But this version is the best of nine
and has not been tested on other data. It is an idea for another study, not a result.

## Can it be traded?

A profit is not shown, and the reason is the size of the effect: even before costs the daily rule returned −1.9% a year. Costs turn this into −6.0%
(Sharpe ratio −0.51, t = −1.5, interval −1.17 to 0.15). The problem is not a lack of data, since even the upper end of that interval would be too low
for a strategy. Trading a dollar cost 0.073% on average: the fee that a regular client paid on that day ([sources](../../catalogue/fees.csv)), one
price step and one basis point (0.01%).

**Every four hours it loses clearly**: −1.75 after the paper's costs (t = −3.9) and −2.44 after ours (t = −5.4). Before costs its Sharpe ratio was
−0.34, against −0.16 for the daily rule. In steps of four hours the rule traded five and a half times as much and gained no more, so its costs grew
from 4.1% to 22.9% of the capital a year. One can sell a future short without borrowing a coin; instead, buyers and sellers pay each other funding,
which we include. Our costs are realistic for orders of a few thousand dollars. We did not study how much capital the rule could carry.

## Who pays

**In the authors' view.** They speak of "over-reaction" (pp. 2 and 16): somebody pushes one price too far away from the prices of similar shares, and
whoever takes the other side is paid when it returns. For the losses of August 2007 they follow Khandani and Lo: many funds may have held the same
positions and closed them at the same time (p. 41). So the follower of the strategy can be the one who pays.

**In the data** we see nobody who pays the followers of the rule. The followers themselves pay, in two ways. *Costs* go to the exchange and to those
who quote the prices: 4.1% of the capital a year, or 22.9% a year for the version in steps of four hours. *Funding* goes to the traders on the other
side of the contracts, [not to the exchange](https://www.binance.com/en/support/faq/360033525031), and the followers of the rule paid it in five of
six years: 7.0% in 2025 and 8.8% in 2026, while price moves brought them 7.5% and 4.2%. The nine reversal rules of our [151
strategies](../trading-strategies-151) paid funding too. *Evidence*, though the loss before costs may be chance. One test looked for the loser that
the paper describes: if moves on little volume are only pushes without news, betting against them should pay more. It paid 0.39% more in a week (t =
0.4, interval −1.5% to 2.3%); this is too imprecise to say anything.

**Why they accept it.** In US shares the loser is probably someone in a hurry, such as a fund that must sell today and pays whoever takes the shares.
Nagel ([2012](https://doi.org/10.1093/rfs/hhs066); [abstract](https://ideas.repec.org/p/nbr/nberwo/17653.html)) explains the gain of short-term
reversal in this way and finds that it rises steeply in times of fear. *Evidence of others, for shares.* Our *hypothesis* for coins: when one coin
moves away from the others, the cause is often news, attention or a few large holders, and nobody has a reason to bring the price back. Why does
somebody follow such a rule all the same? It is well known and plausible, and its score seems to show a return to the middle even where there is none
(statement 2 below).

**What changed.** There are four possible reasons for the missing gain, and our numbers settle only the first.
- *Costs* are not the main reason: there is no gain even before them. They are, however, most of the loss of the version that trades every four
  hours. The fee rose from 0.04% to 0.05% between May 2023 and May 2024 ([table](../../catalogue/fees.csv)).
- *Luck of the first sample* cannot be checked, since we do not have the paper's data on shares. Over eleven years, luck alone is unlikely, but the
  authors chose the thresholds with data from 2000 to 2004, which are part of their own sample, with industry funds as factors (p. 20), and their
  number falls to 0.9 from 2003 on. For 2002 to 2016 [Guijarro-Ordonez, Pelger and Zanotti](https://arxiv.org/abs/2106.04028) (Table I) give a similar
  rule with 15 factors on large US shares a Sharpe ratio of 0.62 before costs; some of these years are the paper's own.
- *Investors who learned of the rule* may have divided the gain in US shares among themselves; that is a *hypothesis*, and our data cannot show it.
  The losses of August 2007, when many funds with such portfolios seem to have sold at once ([Khandani and
  Lo](https://ideas.repec.org/p/nbr/nberwo/14465.html)), belong to the paper's own years and explain nothing about coins.
- *Another market, another loser:* we changed the market and the years together, so we cannot separate them. The market for coins changed as well: the
  archive has 86 contracts for January 2021 and 906 for November 2026 ([list](../../catalogue/futures.csv)). We have not shown that this matters.

Three other tests in this library found no profit after costs for reversal either: [after a crash](../intraday-crash-reversal), [from month to month
in US shares](../short-term-reversal) and in the nine reversal rules mentioned above. An unreviewed [note by Bryan
Vine](https://bryanvine.github.io/alpha-research/paper3.html) tested the paper's score on 30 coins from 2023 to 2026 and also found no gain before
costs (a Sharpe ratio of −0.06).

## What Lean proves

[`ResidualArbitrage.lean`](ResidualArbitrage.lean) is about the signal.

1. Suppose that the residual is pulled back to a known middle, so that after *h* steps the part *b*ʰ of its distance is left. Then buying at a score
   *s* pays on average exactly when *s* is further below zero than the cost divided by the product of the standard deviation and (1 − *b*ʰ). In real
   trading the middle is not known; the score uses an estimate of it.
2. The estimate shows a pull towards the middle even where there is none. The residuals of the regression add up to zero, so their running sum begins
   and ends at zero. For *every* such path that moves in between, the slope over all steps shows a pull. The paper leaves out the first step, so a
   path with one huge first move could be an exception. In [simulated random walks](../../tests/papers/test_pca_statistical_arbitrage.py) of 60 steps,
   which have no pull at all, the estimated time to come back has quartiles of 5, 8 and 12 steps. The paper's Table 3 gives 4.9, 7.5 and 11 days for
   shares in 2007, so such numbers alone are no evidence of a pull.
3. Half of the score is old. Here *price* means the price after the common moves are removed. Because the regression has a constant, the score does
   not measure how far today's price is from the average of the window. It measures how far the midpoint between the first and the last price is from
   that average (up to 1/120 of the move between them). So the price of sixty days ago counts as much as that of today. The authors note only that the
   sum ends at zero (p. 45). Their regression gives nearly the same average. None of the three statements says that real residuals are pulled back.

**What went wrong.** [`ResidualArbitrageOutcome.lean`](ResidualArbitrageOutcome.lean) looks at a trader who holds one unit for each unit of distance
from a middle. On every path this trader earns, before costs, half of the following sum: the squared steps plus the squared distance at the start,
less the squared distance at the end. So a price that swings back and forth pays, and a price that moves away for good loses. If neither the first
distance nor any step between decisions is larger than the cost of a round trip, no path leaves a profit; above that size some path does. These two
theorems are not measurements: the paper trades at thresholds, and our tables do not contain the squared steps. The other two compare the daily rule
with the one in steps of four hours. On average neither gained anything before costs. A version that trades *k* times as much, at no lower price and
without gaining more, ends the year behind the slow one by at least *k* − 1 times the slow one's costs: with *k* = 5.5, at least 18 percentage points
a year; we measured 20.6. We have not shown that the true gain is zero or less, or that faster trading can never gain more.

## Deviations and limits

- **Another market**, with one strong common factor instead of industries, open every day, with data since 2020 and at most 50 contracts at a time.
  Coins that are always worth about a dollar are left out: the factors divide by the standard deviation of each contract, and theirs is close to zero.
- **The window of the correlations** is 60 days, the same as for the residuals; the paper takes a year, but few contracts lived for a year in 2020.
- **The hedge is part of the portfolio.** The factors are baskets of the same contracts, so we add up all positions in each contract, hold only the
  net sum and adjust it every day; the paper hedges a position only when it is opened. Each position has a fiftieth of the capital, as in the paper's
  example for "2+2" leverage, two dollars bought and two sold short for each dollar of capital (p. 24).
- **A contract whose residual comes back too slowly** has no score. The paper opens nothing in it and does not say what happens to a position that is
  open; we close it. Equation 18 subtracts the average middle of all shares; we take this average over the contracts that have a score.
- **Four hours.** The paper trades once a day and says that such strategies hold "from a few seconds to days, weeks or even longer" (p. 2). Our
  version in steps of four hours keeps every number of the rule but counts steps instead of days.
- **Moves on little and on much volume.** We count volume in dollars, the paper in shares. Our test splits new positions by the volume of the last
  five days against that of the last sixty and follows them for a week.
- **What could overturn this.** Three things could: more years like 2023 and 2024; the version without the constant, if it passes a test of its own on
  other data; or cheaper trading with waiting orders, which we did not test. Our result says nothing about US shares after 2007.
- **Known when the design was written:** in the data of 2020, this library's study of [151 strategies](../trading-strategies-151) had seen reversal
  lose and momentum of residuals win among the same contracts; for later years nothing was known about residuals. The study of [buying after a
  crash](../intraday-crash-reversal), on the same contracts but over an hour, was opened on the day on which this design was written. We also knew,
  from the literature and from [our study](../short-term-reversal), that the profits of reversal in US shares had faded.
