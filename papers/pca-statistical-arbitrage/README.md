# Does the part of a price that the market does not explain come back?

Avellaneda and Lee (2010), [Statistical arbitrage in the US equities market](https://doi.org/10.1080/14697680903124632), *Quantitative Finance* 10(7), 761–782. We read the authors' [working paper](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071108.pdf) of 11 July 2008 and cite its pages. We found no code.

> **Summary.** The paper takes the part of a stock's price that the market and the industry do not explain and bets that it returns to the middle;
> in the United States, from 1997 to 2007, this gave a Sharpe ratio (gain per unit of risk) of 1.44 a year after costs. The calculation cannot be
> repeated, because the data are sold; we applied the same rule to the 50 most traded futures of Binance, almost all of them on crypto. From 2021 to
> 2026 the ratio was −0.40 with the paper's costs and −0.51 with ours: the gain did not appear, and the loss may be chance. A profit is not shown,
> and the reason is that there is no gain even before costs; repeated every four hours, the rule clearly loses, because it trades five and a half
> times as much capital and earns no more. We could not show anybody losing to the rule: its followers pay, to the exchange, to those who quote the
> prices and to those on the other side of the contracts.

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

Data: 46575 public files, addresses and hashes in `results/results.json`. The design was public in commit `4908e2d` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A share moves with the market and its industry, and a part of its move is its own. The authors take out the common moves with a few factors, found by the principal components of the correlations (the baskets that explain most of the common movement) or given by funds of an industry, and add up what is left. This residual, they say, swings around a
middle. When it is 1.25 standard deviations below, they buy the share and sell the factors against it; when it is above, the opposite; and they close when it is near the middle again. With 15 factors this earned a Sharpe ratio (gain per unit of risk) of 1.44 a year after costs of 0.05% per trade from 1997 to 2007
(abstract, Table 19). It was fading already: 0.9 from 2003 to 2007, and −0.7 in 2007.

## Reproduction

The shares and their history with delisted companies are sold, so the paper's numbers cannot be recomputed: *not testable*. We run the same rule on another market, all futures that Binance has listed against USDT since 2020, nearly all of them on coins, delisted ones included. The 50 with the
largest traded value of the last 30 days take part. The thresholds, the 60 days of the window and the limit of 30 days for the way back are those of the paper. Orders are filled five minutes after the close that gives the signal.

**How many factors?** The paper takes 15 for some 1400 shares (Figure 7), which explain about half of the variance (p. 6), and in a second version as many as explain 55%. That version had a Sharpe ratio of 0.7 from 2003 to 2007, against 0.9 with 15 factors (Table 27). Only the second can be carried
to another market, and there it means few factors: one on most days of 2020, 2.3 on average since. Coins move together that much. The 1.44 above belongs to the first version, which is the number the paper is known for.

**2020 served to write the code.** The rule lost in that year, with a Sharpe ratio of −3.0 after the costs of the paper (t = −2.9, that is 2.9 errors below zero). The residuals did not come back, they went on: contracts with a high score rose further and those with a low one fell further (tables of 2020 in commit `4908e2d`). We
did not turn the rule round after seeing this. A second program, written from the article and the raw candles alone, gives the same Sharpe ratio.

## After the sample

**The gain of the paper did not appear.** From 2021 to 2026 the Sharpe ratio was −0.40 a year after the costs of the paper (t = −1.2, interval −1.06 to 0.26). *Absent* means: not shown to be above zero, and less than half of the published size. The data were good enough
for that: the full 1.44 is more than four times the error of 0.33, and even its half lies beyond the interval. That the rule loses is not shown. Six of the eight other versions give −0.35 to −0.73 ([table](results/versions.csv)); the other two, one better and one worse, come below. All our data are younger than the article, so there is no split at its
publication and no speed of a decline to measure.

**2020 misled, but not as usual.** A t of −2.9 made it look like a rule to be turned round. Turned round, it would have earned 1.9% a year before costs since then and paid 4.1% for them. Our study of [crashes](../intraday-crash-reversal) had the opposite surprise, a good 2020 and losses later. A
t-statistic knows the luck of the days within a year, not whether the next year is like it. The years differ ([table](results/years.csv)): after the paper's costs −1.80 in 2021 and −0.83 in 2022, 1.09 in 2023 and 0.80 in 2024, −0.21 in 2025 and −0.49 in 2026.

**How far did prices come back?** Not far enough, soon enough. Below is what contracts did after their score, compared with the average contract that has one. The rule needs a plus in the first group and a minus in the last.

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

After one day both outer groups have the right sign, by about a tenth of a percent or less. After five days the cheap ones had fallen a little further, and the two sides together had gained nothing. Only after ten days or more did the dear ones lag, by 0.46% to 1.2%. That is more than a round trip costs
(0.15%, or up to twice that with the hedge). But the table leaves out hedge and funding, and the rule often leaves earlier: with 0.41 of the capital invested and 0.15 traded a day, a dollar stays in for about five days. Two checks
outside the saved tables add that neither outer group is clearly different from zero, and that most positions, though not all, are closed within ten days.

**One version did better.** Without the constant in the regression the Sharpe ratio was 0.41 before costs, 0.10 after the paper's and −0.05 after ours. There may be a reason: with the constant, half of the score is old news (statement 3 below). But it is the best of nine and has no test: a hint for
a study, not a result.

## Can it be traded?

A profit is not shown, and the reason is the size of the effect: before any costs the daily rule had −1.9% a year. Costs make it −6.0% (Sharpe ratio −0.51, t = −1.5, interval −1.17 to 0.15). A lack of data is not the excuse, since even the best end of that interval is no strategy. Trading a dollar
cost 0.073% on average: the fee of a regular client on the day ([sources](../../catalogue/fees.csv)), a price step and one basis point (0.01%).

**Every four hours it loses clearly**: −1.75 after the paper's costs (t = −3.9) and −2.44 after ours (t = −5.4). Before costs it had −0.34, against −0.16 for the daily rule. The rule, now counted in steps of four hours, traded five and a half times as much and gained no more, so the bill grew from 4.1% to 22.9% of the
capital a year. A future is sold short without borrowing a coin; instead, longs and shorts pay each other funding, which is counted. Our costs fit orders of some thousand dollars. How much capital the rule could carry was not studied.

## Who pays

**In the authors' view.** They speak of "over-reaction" (pp. 2 and 16): somebody pushes one price too far from its peers, and whoever takes the other side is paid when it returns. For the losses of August 2007 they follow Khandani and Lo: many funds may have held the same positions and closed them at the same
time (p. 41). So the follower of the strategy can be the one who pays.

**In the data** nobody is seen to pay the rule. Whoever follows it pays, in two ways. *Costs* go to the exchange and to those who quote the prices: 4.1% of the capital a year, or 22.9% a year for the version in steps of four hours. *Funding* goes to the traders on the other side of the contracts, [not to the
exchange](https://www.binance.com/en/support/faq/360033525031), and the follower paid it in five of six years: 7.0% in 2025 and 8.8% in 2026, while prices brought 7.5% and 4.2%. The nine reversal rules of our [151 strategies](../trading-strategies-151) paid funding too. *Evidence*, though the loss before
costs may be chance. One test looked for the loser of the paper: if moves on little volume are mere pushes, betting against them should pay more. It was 0.39% more in a week (t = 0.4, interval −1.5% to 2.3%), which says nothing either way.

**Why they accept it.** In US shares the loser is probably someone in a hurry, such as a fund that must sell today and pays whoever takes the shares. Nagel ([2012](https://doi.org/10.1093/rfs/hhs066); [abstract](https://ideas.repec.org/p/nbr/nberwo/17653.html)) reads the gain of short-term reversal
this way and finds that it rises steeply in times of fear. *Evidence of others, for shares.* Our *hypothesis* for coins: when one leaves the crowd, it is often news, attention or a few large holders, and nobody has to bring the price back. Why somebody follows such a rule all the same: it is well
known, plausible, and its score looks like a return to the middle even where there is none (statement 2 below).

**What changed.** Of four possible sources of the lost gain our numbers settle one.
- *Costs* are not the first reason: no gain is seen even before them. They are most of the loss of the fast version. The fee rose from 0.04% to 0.05% between May 2023 and May 2024 ([table](../../catalogue/fees.csv)).
- *Luck of the first sample* cannot be checked, since the shares of the paper are sold. Eleven years make luck alone unlikely, but the authors chose the thresholds on their own years 2000 to 2004, with industry funds as factors (p. 20), and their number falls to 0.9 from 2003 on. For 2002 to 2016 [Guijarro-Ordonez, Pelger and Zanotti](https://arxiv.org/abs/2106.04028) (Table I) give a similar rule with 15
  factors on large US shares a Sharpe ratio of 0.62 before costs; some of these years are the paper's own.
- *Investors who learned of it* may have shared the gain in shares; that is a *hypothesis*, and our data cannot show it. The losses of August 2007, when many funds with such portfolios seem to have sold at once ([Khandani and Lo](https://ideas.repec.org/p/nbr/nberwo/14465.html)), belong to the
  paper's own years and explain nothing about coins.
- *Another market, another loser:* we changed the market and the years together, so we cannot separate them. Among coins the field changed as well: the archive has 86 contracts for January 2021 and 906 for November 2026 ([list](../../catalogue/futures.csv)). That this matters is not shown.

Reversal showed no profit after costs in three other places of this library either: [after a crash](../intraday-crash-reversal), [from month to month in US shares](../short-term-reversal) and in the nine rules above. An unreviewed [note by Bryan
Vine](https://bryanvine.github.io/alpha-research/paper3.html) tested the paper's score on 30 coins from 2023 to 2026 and also found nothing before costs (−0.06).

## What Lean proves

[`ResidualArbitrage.lean`](ResidualArbitrage.lean) is about the signal.

1. If the residual is pulled back to a known middle, so that after *h* steps the part *b*ʰ of its distance is left, buying at a score *s* pays on average exactly when *s* is further below zero than the cost divided by the deviation times (1 − *b*ʰ). The traded score only estimates that middle.
2. The estimate shows a pull even where there is none. The residuals of the regression add up to zero, so their sum begins and ends at zero; for *every* such path that moves in between, the slope over all steps shows a pull. The paper leaves out the first step, so a path with one huge
   first move could escape. In [made-up random walks](../../tests/papers/test_pca_statistical_arbitrage.py) of 60 steps the time to come back has quartiles of 5, 8 and 12 steps. The paper's Table 3 has 4.9, 7.5 and 11 days for shares in 2007, which alone is no evidence of a pull.
3. Half of the score is old. Because the regression has a constant, the score measures how far the middle between the first and the last price is from the average of the window (up to 1/120 of the move between them), not how far today's price is. The price of sixty days ago counts as
   much as that of today. The authors note only that the sum ends at zero (p. 45). Their regression gives nearly the same average. None of the three says that real residuals are pulled back.

**What went wrong.** [`ResidualArbitrageOutcome.lean`](ResidualArbitrageOutcome.lean) proves for every path that holding one unit per unit of distance from a middle earns, before costs, half of the
squared steps plus the squared distance at the start less that at the end. Swings pay, journeys away lose. If neither the first distance nor any step between decisions exceeds the cost of a round
trip, no path leaves a profit; above that some path does. Neither is a measurement: the paper trades at thresholds, and our tables lack the squared steps. On average neither version gained before
costs. A version trading *k* times as much, at no lower price and without gaining more, ends at least *k* − 1 times the old costs behind: at 5.5, at least 18 points a year; we measured 20.6. Not
shown: that the true gain is zero or less, or that haste can never gain more.

## Deviations and limits

- **Another market**, with one strong common factor instead of industries, open every day, with data since 2020 and at most 50 contracts at a time. Coins worth a dollar are left out: a factor divides by the deviation, and theirs is close to zero.
- **The window of the correlations** is the 60 days of the residuals; the paper takes a year, but few contracts lived for a year in 2020.
- **The hedge is part of the portfolio.** The factors are baskets of the same contracts, so we hold the netted sum, renewed every day; the paper adjusts only new positions. Each position has a fiftieth of the capital, as in the paper's example for "2+2" leverage, two dollars bought and two sold short for each dollar of capital (p. 24).
- **A contract whose residual comes back too slowly** has no score. The paper opens nothing in it and does not say what happens to a position that is open; we close it. The average middle of equation 18 is taken over the contracts that have a score.
- **Four hours.** The paper trades once a day and says that such strategies hold "from a few seconds to days, weeks or even longer" (p. 2). Ours in steps of four hours keeps every number of the rule and counts steps instead of days.
- **Quiet and loud moves.** Volume is counted in dollars, in the paper in shares. Our test splits new positions by the volume of the last five days against that of the last sixty and follows them for a week.
- **What could overturn this.** Years like 2023 and 2024 becoming the rule; the version without the constant, if it passes a test of its own on other data; cheaper trading with waiting orders, which we did not test. About US shares after 2007 our result says nothing.
- **Known when the design was written:** in 2020 this library's study of [151 strategies](../trading-strategies-151) had seen reversal lose and momentum of residuals win among the same contracts; nothing later was known for residuals. The study of [buying after a crash](../intraday-crash-reversal),
  on the same contracts but over an hour, was opened on the day this design was written. That contrarian profits in US shares had faded was known too, from the literature and from [our study](../short-term-reversal).
