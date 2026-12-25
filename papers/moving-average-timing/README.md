# Does leaving stocks below their ten-month average make them safer?

Faber (2007), [A Quantitative Approach to Tactical Asset Allocation](https://doi.org/10.3905/jwm.2007.674809), *The Journal of Wealth Management* 9(4), 69–79; read in
the working paper of July 2006. The author offers [the edition of 2013](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf) online. We found no
code.

> **Summary.** The rule is simple: stay in the index while it is above the average of its last ten month-ends; while it is below, stay in short-term
> bills. The paper reports a slightly higher return than for buying and holding, with smaller swings and smaller losses. For US stocks from 1900 to
> 2005 our numbers came very close to those of the paper. From 2006 to 2025 the return per unit of risk (Sharpe ratio) was only 0.057 higher than that
> of buying and holding, which may be chance. The rule still made the swings smaller. The worst loss was 22% instead of 50%, but this difference comes
> from a single crisis, that of 2008. Over the period the rule earned 9.2% a year, against 11.1% for holding. It may make losses easier to bear, but
> we cannot show that it earns more. Because no gain is shown, we cannot name anybody who pays.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **nothing to follow** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1900-01 to 2005-12 | 1900-01 to 2005-12 | 1871-12 to 1899-12 | 2006-01 to 2025-12 | 2006-01 to 2007-01 | 2007-02 to 2025-12 |
| **Sharpe ratio of the rule minus buy and hold**, per year | 0.14 | 0.18 (1.8) | 0.24 (2.1) | 0.057 (0.2) | 0.00 (0.0) | 0.045 (0.2) |
| … the same after trading costs |  | 0.17 (1.8) | 0.23 (2.0) | 0.050 (0.2) | 0.00 (0.0) | 0.038 (0.1) |
| Volatility saved by the rule beyond what staying out at random saves, % of the volatility of buy and hold |  | 16.0 (2.1)\* | 10.5 (1.7) | 19.3 (3.2)\* |  | 18.9 (3.2)\* |
| What stocks lost against bills while the rule was out, % per month (data 1873-10 to 2025-05) |  | −0.045 (−0.1) | 0.35 (0.9) | −0.99 (−0.7) |  | −0.99 (−0.7) |
| Volatility saved beyond chance, average of five asset classes, % of the volatility of buy and hold (data 1975-11 to 2025-05) |  | 3.30 (3.2)\* |  | 14.5 (3.2)\* |  | 14.5 (3.3)\* |
| Sharpe ratio, five asset classes with the rule minus without, per year (data 1975-11 to 2025-05) | 0.45 | 0.14 (1.3) |  | 0.24 (1.2) | 0.073 (0.7) | 0.21 (1.1) |
| … the same after trading costs |  | 0.13 (1.2) |  | 0.23 (1.1) | 0.068 (0.7) | 0.20 (1.0) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **32%** of the effect in the sample (no interval, the effect in the sample is not clearly above zero). The drop is 0.12 (t = 0.44, p = 0.33).
- Half-life, if it decayed exponentially from the end of the sample: 4.63 years.
- What these data can show: an unchanged effect would come out above zero with probability 9%; the smallest effect that would be found with a probability of 80% is 0.78. If half of the effect were lost, this would show as a drop with probability 9%, and as *decayed* less often, since the effect must then also stay above zero.

![Sharpe ratio of the rule minus buy and hold over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: the first with the US market of Kenneth French, the second with five index funds: *Sharpe ratio of the rule minus buy and hold; Sharpe ratio, five asset classes with the rule minus without*. The design was public in commit `9aa16ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

At the end of each month compare an index, dividends included, with the average of its last ten month-ends. If it is above, hold the index for the
next month; if it is below, hold short-term debt. For US stocks from 1900 to 2005 the paper reports a slightly higher return than buy and hold (10.66%
against 9.75% a year), less volatility and a largest loss of 50% instead of 84%: the Sharpe ratio, the return above cash per unit of volatility, rises
from 0.29 to 0.43. On five asset classes in equal parts it rises from 0.75 to 1.20. A rule that is out of the market in three months of ten is calmer
even if a coin decides when to leave. So we add a test of our own: how much volatility does the rule save **beyond chance**?

## Reproduction

Measured as in the paper, US stocks come out within one point of its numbers, with the S&P 500 series of Goyal and Welch. The verdict is still only
*partly*: measured in monthly returns above the actual bill rate, the gain in Sharpe ratio is 0.18 against 0.14 in the paper, but with t = 1.8 it
cannot be told from zero even in 106 years. (The t-value is an estimate divided by its uncertainty; above about two, luck alone is an unlikely
explanation.)

<!-- table measures: Measure, Paper hold, Paper rule, Hold, Rule, Rule at random times, Random times as good % -->
| Measure | Paper hold | Paper rule | Hold | Rule | Rule at random times | Random times as good % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Return, % per year | 9.75 | 10.7 | 9.75 | 10.5 | 7.84 | 0.79 |
| Standard deviation of yearly returns, % | 19.9 | 15.4 | 19.9 | 15.4 | 16.5 | 9.13 |
| Sharpe ratio from these two and 4% | 0.29 | 0.43 | 0.29 | 0.42 | 0.23 | 0.71 |
| Largest loss from a peak, % | −83.7 | −50.0 | −84.5 | −50.6 | −75.6 | 3.78 |
| Ulcer index, % | 20.3 | 11.7 | 21.0 | 11.9 | 17.9 | 7.08 |
<!-- /table -->

*US stocks, 1900 to 2005; the paper's columns are its Table 2. "Random times" moves the rule's calendar by every possible number of months. The ulcer
index measures how far and how long an investment stays below its last peak.* The rule beats most of these copies. Its calm is least unusual in yearly
returns, which the paper uses: 9.1% of the random calendars are as calm. In monthly returns the rule saves 16.0% of the volatility beyond chance.

- **How the rule worked.** While it was in the market, the volatility of stocks was 14.4% a year. While it was out, the volatility was 23.9%, and
  stocks earned only 0.045% a month above bills. The rule avoided storms, that is months of high volatility, that were poorly paid; it did not avoid
  months that lost on average.
- **Before 1926 the prices are averages of each month**, probably in the paper too. Averages of this kind look as if prices followed a trend, but
  nobody could have traded it. The gain in Sharpe ratio is 0.43 in these years and 0.12 since. The months outside the market lost 0.57% a month
  against bills before 1926 and earned 0.29% since ([table](results/in_and_out.csv)).
- **Most of the calm comes from the 1930s.** Without 1929 to 1939, years that we picked after seeing the result, the rule saves 4.9% beyond chance
  instead of 16.0% (same table). In simulated markets with the average gain of US stocks, where storms do not follow falls, it still saves 3.1%
  ([table](results/no_skill.csv)). So "no effect" means 3.1 here, not zero.
- **Other lengths** of the average, from 6 to 14 months, save 12.6% to 16.8% beyond chance ([table](results/lengths.csv)), so ten was not a lucky
  choice.
- **Five asset classes: not reproduced.** Above the actual bill rate the gain in Sharpe ratio is 0.14 (t = 1.3) against 0.45 in the paper. One reason
  is the measure: the paper counts cash at 4%, while bills paid more in most of these years. If we compute the ratio in the paper's way for 1976 to
  2005, the rule raises it from 0.89 to 1.24 with the paper's returns and to 1.14 with ours. Against the actual bill rate, the paper's own returns
  give only 0.68 without the rule and 0.89 with it ([table](results/portfolio.csv)). Our series start in 1975 instead of 1972 and are partly from
  other sources (foreign stocks: Kenneth French; bonds: Federal Reserve; commodities: AQR; property: Nareit), but the yearly returns move together
  (correlation 0.95 without and 0.91 with the rule).

## After the sample

***Nothing to follow*** is the verdict on the main number: in the paper's 106 years the gain in Sharpe ratio could not be told from zero, so later
years have nothing to confirm. From 2006 to 2025 it is 0.057 a year (t = 0.2, interval −0.50 to 0.61). Twenty years cannot say more: a gain would have
to be about 0.78 to be found four times out of five. For the same reason the half-life above means little.

**The calm is still there.** This is the part of the claim that the later years can judge:

<!-- table measures: Measure, Later: Hold, Later: Rule, Later: Rule at random times, Later: Random times as good % -->
| Measure | Later: Hold | Later: Rule | Later: Rule at random times | Later: Random times as good % |
| --- | ---: | ---: | ---: | ---: |
| Return, % per year | 11.1 | 9.15 | 8.86 | 42.7 |
| Standard deviation of yearly returns, % | 17.3 | 13.0 | 15.6 | 6.28 |
| Sharpe ratio from these two and 4% | 0.41 | 0.40 | 0.31 | 25.1 |
| Largest loss from a peak, % | −50.2 | −21.8 | −46.4 | 5.44 |
| Ulcer index, % | 12.0 | 7.42 | 11.6 | 13.8 |
<!-- /table -->

*US stocks, 2006 to 2025, with the same columns as above.*

- **Volatility.** In monthly returns the rule saved 19.3% beyond chance (interval 8.4 to 30.1). That is above the 3.1% of a rule without skill; t =
  3.2 measures this distance. The verdict is *still positive*, but we cannot tell whether this is less or more than the 16.0% of the sample. While the
  rule was out, the volatility of stocks was 24.2% a year, twice the 11.8% of the months in the market.
- **Five classes.** They saved 14.5% (interval 4.8 to 24.2), after only 3.3% in the sample, which is about what a rule without skill saves in US
  stocks.
- **The largest loss** was 22% instead of 50%, but one crash decides this, that of 2008. In the figure only the block of years with that crash lies
  above zero; the three after it lie below. In a check of the raw data without 2008 and 2009, the largest losses with and without the rule are about
  the same.

**The return was lower.** The rule earned 9.2% a year, buy and hold 11.1%. That is the usual price of being out so often: 43% of the random calendars
did as well or better. The months outside earned 0.045% a month above bills until 2005; since then they have earned 0.99%. If they had still earned
the old average, or the 0.29% of 1926 to 2005, the gain in Sharpe ratio would not have fallen. But there are only 48 such months, and the difference
may be chance (t = 0.7). Other lengths of the average show no clear gain either, from 0.034 to 0.25 ([table](results/lengths.csv)).

## Can it be traded?

The rule is easy to trade, but a gain is *not shown*, and costs are not the reason. The paper subtracts none and calls slippage, the loss from trading
at a worse price than expected, "near negligible" (p. 9). We charge 0.05% of the money moved, an assumption for an index fund. With 0.75 round trips a
year since 2006 the gain is 0.050 after costs instead of 0.057; it would take a cost of 0.38% to remove it. The effect is too small and the years are
too few. Taxes are not counted; a rule that sells pays them earlier than somebody who holds. As a way to a smaller loss the rule worked in 2008. Over
the twenty years, somebody who followed it earned two points a year less than somebody who held.

## Who pays

**In the authors' view.** The working paper names nobody. The edition of 2013 says that "for someone to gain, someone else has to lose" (p. 38) and
points to habits: people sell winners too early and hold losers too long (p. 63), and join a market at its top and leave at the bottom (p. 68).

**In the data** we see no loser, because the rule is not shown to earn more. We see only who sat through the storms. From 1926 to 2005 people who held
stocks while the rule was out got 0.29% a month above bills, against 0.81% in the other months, for almost twice the volatility: poor pay for the
risk. Since 2006 they have got 0.99%, and those who followed the rule missed it. *The averages are evidence; their errors are so large that the change
from one to the other is not.*

**Why they accept it.** Somebody must hold the stocks that others sell in a fall. In 2008 and 2009 the extra sellers were above all the richest and
the retired, as US tax returns show (Hoopes and others [2022](https://doi.org/10.1093/ej/ueab059)). People who need the money only in decades can wait
until the storm is over. But there is no rule that the reward for this is high enough: Moreira and Muir ([2017](https://doi.org/10.1111/jofi.12513))
find that higher volatility does not bring a proportionally higher return, and that the usual stories of a reward for risk do not explain this. *That
the people who hold stocks while the rule is out are so patient is a hypothesis.*

**What changed.** The storms did not change: they are about as wild as before, so the risk did not go away. The costs are not the reason either: they
take almost nothing. That leaves two explanations that our numbers cannot separate. *Luck*: the old gain was never clear, a quarter of its sample
rests on prices that nobody could trade, and a few recoveries decide the 48 later months. Zakamulin ([2018](https://doi.org/10.1111/irfi.12132)) also
finds that rules with moving averages, when they are tested without looking ahead, cannot be told from buy and hold. *Readers* of the paper who sell
in the same falls could push prices too low, so that staying in the market pays; that is a hypothesis, and we cannot see these readers. We found no
dated change of the market to which these numbers can be tied.

## What Lean proves

[`MovingAverageTiming.lean`](MovingAverageTiming.lean) asks what the signal must know. It assumes nothing about the shape of the returns.

- **A signal that knows nothing** gives a calmer portfolio with a lower Sharpe ratio. This holds if stocks beat bills on average, and by less than one
  standard deviation. The ratio is multiplied by the square root of the share of time invested, and is slightly lower still. Less volatility alone is
  therefore no evidence for a timing rule.
- **A signal that forecasts only storms** raises the Sharpe ratio exactly when the variance of stocks in the months outside the market is large
  enough. With 70% of the time invested, it must be more than 2.4 times the variance in the months inside, plus a little for the average return.
- US stocks from 1926 to 2005 passed that bar, with 3.14 times the variance where 2.43 times was needed, but only because of the 1930s: in the whole
  sample without 1929 to 1939 it is 1.45 times. From late 1975 to 2005 neither US stocks (1.51 where 2.34 was needed) nor any other asset class
  passed, so a gain there had to come from lower returns in the months outside. The bar assumes that stocks earn the same inside and outside; from
  1926 to 2005 they did not (0.81% and 0.29% a month), so it is only a guide there, and the second file drops the assumption. Since 2006 US stocks
  have passed again (4.20 where 2.33 was needed). No theorem shows that storms follow falls.

**Why no gain is shown.** [`MovingAverageTimingOutcome.lean`](MovingAverageTimingOutcome.lean) drops the assumption that stocks earn the same inside
and outside. Leaving raises the Sharpe ratio exactly when the months outside raise the square of the average return by a smaller share than the
average square of the returns. If they pay nothing or less, leaving always wins, however mild they are. That was so for the averaged prices before
1926; since then they paid something in both periods. After 2006 they paid 0.99% a month and the rule was still on the right side; with 1.4% buy and
hold would have won. The theorem takes these averages as the true ones, and the data do not show that: the average outside has an error of 1.3 points
a month, so the next twenty years may fall on either side.

## Deviations and limits

- **The journal version was not read**, because no open copy exists. The numbers are from the working paper of 2006 and the edition of 2013.
- **The main effect was changed before the later data were opened.** At first it was the volatility saved beyond chance, and we compared it with a
  "published" value that we had computed ourselves: first 6.3 and, after we had seen our own 16.0, another one, 16.5. The second reader of this study
  rejected that. Now it is the paper's own Sharpe ratio, and our test has no published value.
- **Later results known before the design.** The old project had tested the Sharpe ratio after 2005, on the US market and on five index funds. The
  edition of 2013 tells how the rule did until 2012, and a web search showed volatility in and out for 1901 to 2008. The other effects were chosen
  after that.
- **"No effect" for the calm is an estimate.** The 3.1% depends on how we simulated the markets. If we tested against zero, 20.5% of our intervals
  would lie above it in simulated markets as long as the sample, and 9.5% in markets of 20 years ([table](results/no_skill.csv)), although in these
  markets nothing announces the storms. The test of the five classes still uses zero.
- **Trades happen at the price that gives the signal**, as in the paper. Our cash earns the rate of Treasury bills, the paper's cash the rate of
  commercial paper (short-term debt of companies). Related: [trend following](../time-series-momentum/README.md),
  [forecasts](../equity-premium-prediction/README.md), [rules in crypto](../trading-strategies-151/README.md).
