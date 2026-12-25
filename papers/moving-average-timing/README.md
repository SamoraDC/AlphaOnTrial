# Does leaving stocks below their ten-month average make them safer?

Faber (2007), [A Quantitative Approach to Tactical Asset Allocation](https://doi.org/10.3905/jwm.2007.674809), *The Journal of Wealth Management* 9(4), 69–79; read in
the working paper of July 2006. The author offers [his edition of 2013](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf) on his own site. He published
no code.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1900-01 to 2005-12 | 1900-01 to 2005-12 |
| **Sharpe ratio of the rule minus buy and hold**, per year | 0.14 | 0.18 (1.8) |
| … the same after trading costs |  | 0.17 (1.8) |
| Volatility saved by the rule beyond what staying out at random saves, % of the volatility of buy and hold |  | 16.0 (2.1)\* |
| What stocks lost against bills while the rule was out, % per month (data 1900-01 to 2004-09) |  | −0.045 (−0.1) |
| Volatility saved beyond chance, average of five asset classes, % of the volatility of buy and hold (data 1975-11 to 2005-12) |  | 3.30 (3.2)\* |
| Sharpe ratio, five asset classes with the rule minus without, per year (data 1975-11 to 2005-12) | 0.45 | 0.14 (1.3) |
| … the same after trading costs |  | 0.13 (1.2) |

\* the 95% interval excludes “no effect”.

![Sharpe ratio of the rule minus buy and hold over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: the first with the US market of Kenneth French, the second with five index funds: *Sharpe ratio of the rule minus buy and hold; Sharpe ratio, five asset classes with the rule minus without*. The later data are still sealed.
<!-- /results -->

## The claim

At the end of each month compare an index, dividends included, with the average of its last ten month-ends. Above it, hold the index for the next month; below it, hold
short-term paper. For US stocks from 1900 to 2005 the paper reports a slightly higher return than buy and hold (10.66% against 9.75% a year), less volatility and a
largest loss of 50% instead of 84%: the Sharpe ratio, the return above cash per unit of volatility, rises from 0.29 to 0.43. On five asset classes in equal parts it
rises from 0.75 to 1.20. A rule that is out in three months of ten is calmer even if a coin decides when. So we add a test of our own: how much volatility does the rule
save **beyond chance**?

## Reproduction

Measured as in the paper, US stocks are reproduced almost to the decimal, with the S&P 500 series of Goyal and Welch. The verdict is *partly* all the same: in monthly returns above
real bills the gain in Sharpe ratio is 0.18 against 0.14, but with t = 1.8 it cannot be told from zero even in 106 years.

<!-- table measures: Measure, Paper hold, Paper rule, Hold, Rule, Rule at random times, Random times as good % -->
| Measure | Paper hold | Paper rule | Hold | Rule | Rule at random times | Random times as good % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Return, % per year | 9.75 | 10.7 | 9.75 | 10.5 | 7.84 | 0.79 |
| Standard deviation of yearly returns, % | 19.9 | 15.4 | 19.9 | 15.4 | 16.5 | 9.13 |
| Sharpe ratio from these two and 4% | 0.29 | 0.43 | 0.29 | 0.42 | 0.23 | 0.71 |
| Largest loss from a peak, % | −83.7 | −50.0 | −84.5 | −50.6 | −75.6 | 3.78 |
| Ulcer index, % | 20.3 | 11.7 | 21.0 | 11.9 | 17.9 | 7.08 |
<!-- /table -->

*US stocks, 1900 to 2005; the paper's columns are its Table 2. "Random times" moves the rule's calendar by every possible number of months.*

The rule beats most of these copies. In yearly returns, which the paper uses, its calm is the least special: 9.1% of the random calendars are as calm. In monthly
returns, which the edition of 2013 uses, it saves 16.0% beyond chance.

- **How.** While the rule was in, stocks moved by 14.4% a year; while it was out, by 23.9%, and then they earned only 0.045% a month above bills. The rule did not avoid
  an average loss; it avoided storms that paid nothing.
- **The 1930s carry this calm.** Without 1929 to 1939, years picked after seeing the result, the rule saves 4.9% beyond chance instead of 16.0%
  ([table](results/in_and_out.csv)). In made-up markets with the average gain of US stocks, where storms do not follow falls, it saves 3.1%
  ([table](results/no_skill.csv)), so 3.1 and not zero counts as "no effect". Later years without such a crash should be compared with these two, not with 16.0.
- **Before 1926 the prices are averages of each month**, probably in the paper too. Such prices look like a trend that nobody could trade. The gain in Sharpe ratio is
  0.43 in these years and 0.12 since (same table).
- **Other lengths** of the average, from 6 to 14 months, save 12.6% to 16.8% beyond chance ([table](results/lengths.csv)): ten is no lucky pick.
- **Five asset classes.** Our series start in 1975 instead of 1972 and are partly from other sources, but our yearly returns move with the paper's Table 7 (correlation
  0.95 without and 0.91 with the rule, [table](results/portfolio.csv)). From 1976 to 2005 the Sharpe ratio rises from 0.89 to 1.24 in its returns and to 1.14 in ours,
  both computed its way. The paper counts cash at 4%, while bills paid more in most of these years. Against real bills its own returns give 0.68 and 0.89.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening. Known before: the paper takes off no costs and calls slippage "near negligible" (p. 9). We charge 0.05% of the money moved, an assumption for an
index fund, without taxes. With 0.66 round trips a year, in the paper 0.67, each change could cost 1.6% before the Sharpe ratio fell to that of buy and hold.

## Who pays

**In the authors' view.** The working paper names nobody. The edition of 2013 says that "for someone to gain, someone else has to lose" (p. 38) and points to habits:
people sell winners too early and hold losers too long (p. 63), and join a market at its top and leave at the bottom (p. 68).

**In the data.** TODO after opening **Why they accept it.** TODO after opening **What changed.** TODO after opening

## What Lean proves

[`MovingAverageTiming.lean`](MovingAverageTiming.lean) asks what the signal must know. It assumes nothing about the shape of the returns.

- **A signal that knows nothing** gives a calmer portfolio with a lower Sharpe ratio, if stocks beat bills on average by less than one standard deviation. The ratio falls
  by the root of the time invested, and slightly more. Less volatility alone is therefore no evidence for a timing rule.
- **A signal that forecasts only storms** raises the Sharpe ratio exactly when the variance outside is large enough: with 70% of the time invested, more than 2.4 times
  the variance inside, plus a little for the average return.
- US stocks since 1926 passed that bar, with 3.14 times where 2.43 were needed, but only through the 1930s: without 1929 to 1939 it is 1.45 in the whole sample. From late
  1975 to 2005 neither they (1.51 of 2.34) nor any other class passed: a gain there had to come from lower returns. No theorem shows that storms follow falls.

## Deviations and limits

- **The journal's text was not read**, since no open copy exists. The numbers are from the working paper of 2006 and the edition of 2013.
- **The main effect was changed before any later data were opened.** At first it was the volatility saved beyond chance, with a published value that we had computed: 6.3 from
  the yearly returns of 2006, then, after seeing our own 16.0, 16.5 from a figure of 2013 that reaches past the sample. That turned *partly* into *reproduced*, and the second reader refused
  it. Now the main effect is the paper's own Sharpe ratio, and our test has no published value.
- **Later results known before the design.** The old project had tested the Sharpe ratio after 2005, on the US market and on five index funds. The edition of 2013 tells
  how the rule did until 2012, and a web search showed volatility in and out for 1901 to 2008. The other effects were chosen after that.
- **Zero would be a generous "no effect" for the calm.** In made-up markets without an average gain, about 5% of our intervals lie above zero. With the gain of US stocks it is 20.5% at the
  length of the sample and 9.5% over 20 years ([table](results/no_skill.csv)): prices then fall below their average mostly in storms, even if falls do not announce them. The test of
  the five classes still uses zero.
- **Trades happen at the price that gives the signal**, as in the paper. Our cash earns the bill rate, the paper's that of commercial paper. Related: [trend
  following](../time-series-momentum/README.md), [forecasts](../equity-premium-prediction/README.md), [rules in crypto](../trading-strategies-151/README.md).
