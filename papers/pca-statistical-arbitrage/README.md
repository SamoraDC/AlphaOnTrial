# When a price runs away from its peers, does it come back?

Avellaneda and Lee (2010), [Statistical arbitrage in the US equities market](https://doi.org/10.1080/14697680903124632), *Quantitative Finance* 10(7),
761–782. We read the authors' [working paper](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071108.pdf) of 11 July 2008 and cite its pages. We
found no code.

> **Summary.** Show this method a random walk, and it still reports mean reversion. The rule bets on exactly that: when a stock has moved away from
> what its market and its industry explain, it should come back, and in the United States this gave a Sharpe ratio of 1.44 a year after costs from
> 1997 to 2007. Those data are not free, so we ran the same rule on the 50 most traded futures of Binance, almost all of them on crypto. There the
> gain did not appear: from 2021 to 2026 the ratio was −0.40 with the paper's costs and −0.51 with ours. That loss may be chance, but the rule made
> nothing even before costs. Run every four hours it clearly loses, because it trades five and a half times as much and earns no more. We found nobody
> who loses to the rule, while its followers pay the exchange, the market makers and the traders on the other side of the contracts.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is −28% of the published one (95% interval −74% to 18%). It comes from another market or period, so a difference need not be decay.

![Sharpe ratio of the residual strategy (paper: 15 factors; here: factors for 55% of the variance) over time](results/effect.svg)

Data: 46,575 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`4908e2d`](https://github.com/SamoraDC/AlphaOnTrial/blob/4908e2d975/papers/pca-statistical-arbitrage/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Part of a stock's move is shared with the market and its industry, and part is its own. This paper bets on the second part. The authors strip out the
common moves with a few factors, which are either principal components (the baskets of shares that explain most of the common movement) or funds that
hold one industry, and they add up the rest. This *residual*, they say, swings around a mean, and its distance from the mean in standard deviations is
the *score*. When the residual is 1.25 standard deviations below the mean, they buy the stock and sell the factors against it. When it is as far
above, they do the opposite, and near the mean they close the position.

With 15 factors this earned a Sharpe ratio of 1.44 a year from 1997 to 2007, after costs of 0.05% per trade (abstract, Table 19). But the gain was
already fading inside the sample, to 0.9 from 2003 to 2007 and −0.7 in 2007.

## Reproduction

The paper's own numbers are *not testable* for us, because price histories of US shares that include the delisted companies have to be bought. So we
took the rule to another market: all futures that Binance has listed against USDT, a digital dollar, since 2020, nearly all of them on coins and
delisted ones included. Each day we use the 50 contracts with the most dollars traded over the last 30 days. We kept the paper's thresholds, its
window of 60 days and its limit of 30 days for the return to the mean. Orders are filled five minutes after the close that gives the signal.

The number of factors could not simply be copied. The paper takes 15 for some 1400 shares (Figure 7), and these explain about half of the variance
(p. 6). But it also has a second version that takes as many factors as are needed to explain 55%, and this is the one that can be moved to another
market. For coins it means few factors, one on most days of 2020 and 2.3 on average since then, because they move together so strongly. The 1.44 that
the paper is known for belongs to the first version. The second one was a little weaker, with 0.7 from 2003 to 2007 against 0.9 (Table 27). We also
run the paper's version in *trading time*, in which a move on little volume counts more and a move on much volume counts less.

We wrote the code with the data of 2020, and in that year the rule lost money, with a Sharpe ratio of −3.0 after the paper's costs (t = −2.9). The
residuals did not come back but moved further away. Contracts with a high score rose further, and those with a low score fell further (the tables of
2020 are in commit `4908e2d`). It looked as if one should do the opposite of the rule, but we did not turn it round. A second program, written only
from the article and the raw price data, gives the same Sharpe ratio.

## After the sample

The paper's gain did not appear. From 2021 to 2026 the rule had a Sharpe ratio of −0.40 a year after the paper's costs (t = −1.2, interval −1.06 to
0.26). This does not show that the rule loses. But the data are precise enough to call the published gain *absent*, because 1.44 is more than four
times the standard error of 0.33, and even half of it lies outside the interval. Six of our eight other versions give −0.35 to −0.73
([table](results/versions.csv)), one did better and one much worse (more on both below). All our data are later than the article, so we can't compare
the time before and after its publication or measure how fast the gain declined.

An unreviewed [note by Bryan Vine](https://bryanvine.github.io/alpha-research/paper3.html) points the same way: it tested the paper's score on 30
coins from 2023 to 2026 and found no gain before costs (a Sharpe ratio of −0.06). Three other tests in this library found no profit after costs for
reversal either: [after a crash](../intraday-crash-reversal), [from month to month in US shares](../short-term-reversal) and in the nine reversal
rules of our [151 strategies](../trading-strategies-151).

Turning the rule round after 2020 would not have helped. Since then the opposite would have earned 1.9% a year before costs and paid 4.1% in costs. A
t-value like the −2.9 of 2020 measures how much luck there can be in the days of one year. It doesn't tell you whether the next year will be similar,
and these years were not: after the paper's costs the rule had −1.80 in 2021, 1.09 in 2023 and 0.80 in 2024, and it was below zero again in the last
two ([table](results/years.csv)). Our study of [crashes](../intraday-crash-reversal) had the reverse surprise, a good 2020 and losses later.

So how far did prices come back? Not far enough in the time that the rule holds a position. The table shows how the price of a contract moved in the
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

After one day both outer groups had moved in the right direction, but only by about a tenth of a percent or less. After five days the cheap contracts
(the first group) had fallen a little further, and the two sides together had gained nothing. Only after ten days or more did the expensive ones (the
last group) lag behind, by 0.46% to 1.2%.

That would pay for a round trip, which costs 0.15%, or up to twice that with the hedge. But the table leaves out the hedge and funding, and by then
the rule has often closed the position. With 0.41 of the capital invested and 0.15 traded a day, a dollar stays invested for about five days, and most
positions, though not all, are closed within ten (our own check, not in a table). By another such check, neither outer group is clearly different from
zero.

Nor can we take the model's word that prices will come back, because its estimate shows a pull towards the mean even where there is none. In
[simulated random walks](../../tests/papers/test_pca_statistical_arbitrage.py) of 60 steps, which have no pull at all, the estimated time to come back
has quartiles of 5, 8 and 12 steps. The paper's Table 3 gives 4.9, 7.5 and 11 days for shares in 2007. So such numbers alone are no evidence of a
pull. The section on Lean explains why.

The one version that did better leaves out the constant in the paper's regression. There may be a reason: with the constant, half of the score depends
on an old price (explained there too). Without it the Sharpe ratio was 0.41 before costs, 0.10 after the paper's and −0.05 after ours. But it is the
best of nine versions and has not been tested on other data, so for now it is an idea for another study. If it passed a test of its own, it could
overturn our answer. So could more years like 2023 and 2024, or cheaper trading with limit orders, which we did not test. About US shares after 2007
our result says nothing.

## Can it be traded?

Before costs the daily rule made −1.9% a year, and after our costs −6.0% (a Sharpe ratio of −0.51, t = −1.5, interval −1.17 to 0.15). So we can't show
a profit. The problem is the size of the effect and not a lack of data, since even the upper end of the interval would be too low for a strategy.

Trading a dollar cost 0.073% on average: the day's fee for a regular client ([sources](../../catalogue/fees.csv)), plus a price step and a basis
point. This fits orders of a few thousand dollars, and we did not study how much capital the rule could carry. A short position needs no borrowed
coin. Buyers and sellers pay each other funding instead, and we include it.

Trading more often makes it worse. Every four hours the rule clearly loses, with a Sharpe ratio of −1.75 after the paper's costs (t = −3.9) and −2.44
after ours (t = −5.4). It traded five and a half times as much as the daily rule and gained no more. Before costs it had −0.34, against −0.16 for the
daily rule, while the costs grew from 4.1% to 22.9% of the capital a year.

## Who pays

In our data the followers of the rule are the ones who pay. The exchange and the market makers get the costs, 4.1% of the capital a year. The traders
on the other side of the contracts get the funding, which does [not go to the exchange](https://www.binance.com/en/support/faq/360033525031). The
followers paid it in five of six years, 7.0% in 2025 and 8.8% in 2026, while price moves brought them 7.5% and 4.2%. The nine reversal rules among our
151 strategies paid funding too. We found nobody who loses to the followers in turn. All the same, the loss before costs may be chance.

The authors have another loser in mind. They speak of "over-reaction" (pp. 2 and 16): one price is pushed too far away from those of similar shares,
and the trader who takes the other side is paid when it returns. We looked for this loser with one test. If moves on little volume are only pushes
without news, betting against them should pay more. It paid 0.39% more in a week, but with an interval from −1.5% to 2.3% (t = 0.4) this is too
imprecise to say anything. Sometimes the follower loses in shares as well. On the losses of August 2007 the authors follow [Khandani and
Lo](https://ideas.repec.org/p/nbr/nberwo/14465.html): many funds may have held the same positions and closed them at the same time (p. 41). Those
losses belong to the paper's own years and explain nothing about coins.

In US shares the loser is probably in a hurry, such as a fund that must sell today and pays the trader who takes the shares. Nagel
([2012](https://doi.org/10.1093/rfs/hhs066); [abstract](https://ideas.repec.org/p/nbr/nberwo/17653.html)) explains the gain of short-term reversal in
this way and finds that it rises steeply in times of fear. That is evidence from shares. For coins we have only a hypothesis: when one coin moves away
from the others, the cause is often news, attention or a few large holders, and nobody has a reason to bring the price back. Traders may follow the
rule all the same, because it is well known and plausible and its score seems to show a return even where there is none.

Was the published gain luck? Over eleven years luck alone is unlikely, but without the data on shares we can't check it. The authors did choose their
thresholds with data from 2000 to 2004, which are part of their own sample, with industry funds as factors (p. 20), and their number falls to 0.9 from
2003 on. For 2002 to 2016 [Guijarro-Ordonez, Pelger and Zanotti](https://arxiv.org/abs/2106.04028) (Table I) give a similar rule with 15 factors on
large US shares a Sharpe ratio of 0.62 before costs, and some of these years are the paper's own. Investors who learned of the rule may have divided
the gain in US shares among themselves, but our data can't show that. Nor can we separate the market from the years, since we changed both.

## What Lean proves

The paper's model says that the residual is pulled back to a mean. If that is true and the mean is known, the first theorem in
[`ResidualArbitrage.lean`](ResidualArbitrage.lean) says how far away the price must be before a trade pays. After *h* steps the part *b*ʰ of the
distance is left, and buying at a score *s* pays on average if, and only if, *s* is further below zero than the cost divided by the product of the
standard deviation and (1 − *b*ʰ). In real trading there may be no such pull, and the mean is not known, so the score uses an estimate of it.

The other two theorems are about this estimate. The residuals of the regression add up to zero, so their running sum begins and ends at zero. For
*every* such path that moves in between, the slope over all steps shows a pull, whether there is one or not. That is why random walks seem to come
back. (The paper leaves out the first step, so a path with one huge first move could be an exception.)

Half of the score is also old. (By *price* we mean here the price after the common moves are removed.) Because the regression has a constant, the
score does not measure how far today's price is from the average of the window. It measures how far the midpoint between the first and the last price
is from that average (up to 1/120 of the move between them). So the price of sixty days ago counts as much as that of today. The authors note only
that the sum ends at zero (p. 45). (The proof takes the plain average of the window, and their regression gives nearly the same.) None of the three
theorems says that real residuals are pulled back.

[`ResidualArbitrageOutcome.lean`](ResidualArbitrageOutcome.lean) turns to a trader who holds one unit for each unit of distance from a mean. On every
path this trader earns, before costs, half of the following sum: the squared steps plus the squared distance at the start, less the squared distance
at the end. So a price that swings back and forth pays, and a price that moves away for good loses. If neither the first distance nor any step between
decisions is larger than the cost of a round trip, no path leaves a profit, and above that size some path does. These two theorems are not
measurements, because the paper trades at thresholds and our tables do not contain the squared steps.

The last two compare the daily rule with the one in steps of four hours. On average neither gained anything before costs. A version that trades *k*
times as much, at no lower price and without gaining more, ends the year behind the slow one by at least *k* − 1 times the slow one's costs. With *k*
= 5.5 that is at least 18 percentage points a year, and we measured 20.6. This does not show that the true gain is zero or less, or that faster
trading can never gain more.

## Deviations and limits

- Known before the design: in the data of 2020, our study of [151 strategies](../trading-strategies-151) had seen reversal lose and momentum of
  residuals win among the same contracts. For later years nothing was known about residuals. The study of [buying after a
  crash](../intraday-crash-reversal), on the same contracts but over an hour, was opened on the day on which this design was written. We also knew,
  from the literature and from [our own study](../short-term-reversal), that the profits of reversal in US shares had faded.
- Crypto futures are not US stocks. They have one strong common factor instead of industries and trade every day. Our data begin in 2020, and at most
  50 contracts take part at a time. The market for coins has also changed, with 86 contracts in the archive for January 2021 and 906 for November 2026
  ([list](../../catalogue/futures.csv)). We have not shown that this matters.
- The window for the correlations is 60 days, the same as for the residuals. The paper takes a year, but few contracts lived for a year in 2020.
- The hedge is part of the portfolio. The factors are baskets of the same contracts, so we add up all positions in each contract, hold only the net
  sum and adjust it every day, while the paper hedges a position only when it is opened. Each position has a fiftieth of the capital, as in the
  paper's example for "2+2" leverage, two dollars bought and two sold short for each dollar of capital (p. 24).
- A contract whose residual comes back too slowly has no score. The paper opens nothing in it and does not say what happens to a position that is
  open. We close it. Equation 18 subtracts the average of the means of all shares, and we take this average over the contracts that have a score.
- The paper trades once a day and says that such strategies hold "from a few seconds to days, weeks or even longer" (p. 2). Our version in steps of
  four hours keeps every number of the rule but counts steps instead of days.
- We count volume in dollars, the paper in shares. Our test of moves on little volume splits new positions by the volume of the last five days against
  that of the last sixty and follows them for a week.
- Stablecoins, which are always worth about a dollar, are left out. The factors divide by the standard deviation of each contract, and theirs is close
  to zero.
