# Does the part of a price that the market does not explain come back?

Avellaneda and Lee (2010), [Statistical arbitrage in the US equities market](https://doi.org/10.1080/14697680903124632), *Quantitative Finance* 10(7),
761–782. We read the authors' [working paper](https://math.nyu.edu/~avellane/AvellanedaLeeStatArb071108.pdf) of 11 July 2008; tables and pages below are those
of that version. We found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, days used to write the code |
| --- | ---: | ---: |
|  | 1997-01 to 2007-12 | 2020-01 to 2020-12 |
| **Sharpe ratio of the residual strategy (paper: 15 factors; here: factors for 55% of the variance)**, a year | 1.44 | −2.97 (−2.9)\* |
| … the same after trading costs |  | −3.03 (−2.9)\* |
| The same with five factors, a fixed number as in the paper, a year |  | −3.83 (−4.3)\* |
| … the same after trading costs |  | −3.95 (−4.4)\* |
| The same with returns in trading time, a year | 0.80 | −2.58 (−2.4)\* |
| … the same after trading costs |  | −2.66 (−2.5)\* |
| The same every four hours, a year |  | −2.58 (−2.5)\* |
| … the same after trading costs |  | −3.11 (−3.1)\* |
| More gained in a week when the price ran away on little volume, % |  | −6.97 (−7.9)\* |

\* the 95% interval excludes “no effect”.

![Sharpe ratio of the residual strategy (paper: 15 factors; here: factors for 55% of the variance) over time](results/effect.svg)

Data: 46575 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A share moves with the market and its industry, and a part of its move is its own. The authors take out the common moves with a few factors, found by the principal components of
the correlations or given by funds of an industry, and add up what is left. This residual, they say, swings around a middle. When it is 1.25 standard deviations below, they buy the
share and sell the factors against it; when it is above, the opposite; and they close when it is near the middle again. With 15 factors this earned a Sharpe ratio of 1.44 a year after costs
of 0.05% per trade from 1997 to 2007 (abstract, Table 19). It was fading already: 0.9 from 2003 to 2007, and −0.7 in 2007.

## Reproduction

The shares and their history with delisted companies are sold, so the paper's numbers cannot be recomputed: *not testable*. We run the same rule on another market, all
futures that Binance has listed against USDT since 2020, nearly all of them on coins, delisted ones included. The 50 with the largest traded value of the last 30 days take part. The thresholds, the 60 days of
the window and the limit of 30 days for the way back are those of the paper. Orders are filled five minutes after the close that gives the signal.

**How many factors?** The paper takes 15 for some 1400 shares (Figure 7), which explain about half of the variance (p. 6), and in a second version as many as explain 55%. That version had a Sharpe ratio of
0.7 from 2003 to 2007, against 0.9 with 15 factors (Table 27). Only the second can be carried to another market, and in 2020 it meant one factor on most days: coins move together so much
that the first explains more than half. The 1.44 above belongs to the first version, which is the number the paper is known for.

<!-- table versions: Version, Steps, Factors, Invested, Traded a day, Sharpe ratio before, after the paper's costs, after ours -->
| Version | Steps | Factors | Invested | Traded a day | Sharpe ratio before | after the paper's costs | after ours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| as designed | 282 | 1.11 | 0.26 | 0.076 | −2.81 | −2.97 | −3.03 |
| one factor | 282 | 1.00 | 0.24 | 0.071 | −2.86 | −3.02 | −3.08 |
| five factors | 285 | 5.00 | 0.25 | 0.097 | −3.54 | −3.83 | −3.95 |
| 75% of the variance | 282 | 3.51 | 0.25 | 0.096 | −3.71 | −4.01 | −4.13 |
| no constant in the residual | 285 | 1.11 | 0.22 | 0.071 | −2.41 | −2.66 | −2.77 |
| trading time | 227 | 1.00 | 0.20 | 0.065 | −2.38 | −2.58 | −2.66 |
| an hour late | 282 | 1.11 | 0.26 | 0.076 | −2.85 | −3.02 | −3.09 |
| contracts 51 to 100 | 33 | 1.00 | 0.082 | 0.035 |  |  |  |
| every four hours | 1719 | 1.11 | 0.24 | 0.44 | −1.30 | −2.58 | −3.11 |
<!-- /table -->

2020 served to write the code. The rule lost in that year in every version but one, also before costs: its Sharpe ratio was −2.8, and −3.0 after the costs of the paper (t = −2.9). Only the contracts 51 to 100 gained, on 33 days,
too few to say anything. The residuals of the others did not come back, they went on. Contracts with a score above 1.25 rose within 30 days by 7.1% more than the average contract with a score, those below −1.25 fell by 2.4% more ([`reach.csv`](results/reach.csv)). We did not turn the rule round
after seeing this. A second program, written from the article and the raw candles alone, gives the same Sharpe ratio. The test of volume rests on 23 days of 2020 and means little yet.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** They speak of "over-reaction" (pp. 2 and 16): somebody pushes one price too far from its peers, and whoever trades against him is paid when it returns. For the losses of
August 2007 they follow Khandani and Lo: many funds held the same positions and closed them at the same time (p. 41). A reader learns from this that the strategy itself can be the one who pays.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`ResidualArbitrage.lean`](ResidualArbitrage.lean) says what the signal promises and what it cannot show.

1. If the residual really is pulled back, so that after *h* steps the part *b*ʰ of its distance is left, buying at a score *s* pays on average exactly when *s* is further below zero than the cost divided by the deviation times
   (1 − *b*ʰ). A quick return and a large deviation can carry costs, a slow one hardly.
2. The estimate shows a pull even where there is none. The residuals of the regression add up to zero, so their sum begins and ends at zero; and for *every* path that does so and moves in between, the slope over
   all steps shows a pull. The paper leaves out the first step, so a path with one huge first move could escape. The file also proves that on a random walk every rule loses its costs on average.
   How strong is the false pull? In [made-up random walks](../../tests/papers/test_pca_statistical_arbitrage.py) of 60 steps the time to come back has quartiles of 5, 8 and 12 steps. The paper's Table 3 has 4.9, 7.5 and 11 days for shares in 2007: that table alone is no evidence of a pull.
3. Half of the score is old. Because the regression has a constant, the score does not measure how far today's price is from the average of the window, but how far the middle between the first and the last
   price is from it. The price of sixty days ago counts as much as that of today. The authors note that the sum ends at zero (p. 45), not this consequence.

None of this says that residuals of coins or shares are pulled back. Statement 3 is exact for the average of the window; the paper estimates the middle by a regression, which gives nearly the same.

## Deviations and limits

- **Another market**, with one strong common factor instead of industries, open every day, with data since 2020 and at most 50 contracts at a time. Coins worth a dollar are left out: a factor divides by the deviation, and theirs is close to zero.
- **The window of the correlations** is the same 60 days as that of the residuals; the paper takes a year. Few contracts lived for a year in 2020. The paper has six times more shares than days in its window, we have fewer
  contracts than days.
- **The hedge is part of the portfolio.** The factors are baskets of the same contracts, so we hold the netted sum, renewed every day with the estimates of the day; the paper adjusts only new positions. Each position has a fiftieth of the capital, as in the paper's example for "2+2" leverage (p. 24). With few signals little is invested; a constant leverage would not change a Sharpe ratio.
- **A contract whose residual comes back too slowly** has no score. The paper opens nothing in it and does not say what happens to a position that is open; we close it. The average middle of equation 18 is taken over the contracts that have a score, because the middle of a residual that hardly comes back is hardly known.
- **Costs.** The main number carries the paper's 0.05% per trade, so that it can be compared. The number after costs has the fee of the day, a price step and one basis point. Funding, the payment between longs and shorts, is in both.
- **Four hours.** The paper trades once a day and says that such strategies hold "from a few seconds to days, weeks or even longer" (p. 2). The version in steps of four hours keeps every number of the rule and counts steps instead of days.
- **Quiet and loud moves.** Volume is counted in dollars, in the paper in shares. The paper is less ready to bet against a move on much volume (pp. 4 and 37). Our test compares new positions by the volume of the five days before over the sixty days before, and follows them for a week.
- **Known when the design was written:** in 2020 this library's study of [151 strategies](../trading-strategies-151) had seen reversal lose and momentum of residuals win among the same contracts; nothing later was known for
  residuals. The study of [buying after a crash](../intraday-crash-reversal), on the same contracts but over an hour, was opened on the day this design was written. That contrarian profits in US shares fell further after 2007 is well known from the literature.
