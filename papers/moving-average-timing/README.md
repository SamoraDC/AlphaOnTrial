# Is it safer to sell stocks when they fall below their ten-month average?

Faber (2007), [A Quantitative Approach to Tactical Asset Allocation](https://doi.org/10.3905/jwm.2007.674809), *The Journal of Wealth Management*
9(4), 69–79. We read the working paper of July 2006. The author also offers the [2013
edition](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf) online. We found no code.

> **Summary.** Stay out of the stock market three months in ten and your ride gets calmer, even if a coin picks the months. Faber's rule picks them
> with a moving average: it holds the index while it is above the average of its last ten month-ends, and short-term bills while it is below. For US
> stocks from 1900 to 2005 the paper reports smaller swings and smaller losses than buy and hold at a slightly higher return, and our numbers come
> very close. The rule still beats the coin: from 2006 to 2025 it saved 19.3% of the volatility on top of what random exits save. But its Sharpe ratio
> was only 0.057 higher than that of buy and hold, which may be chance, and it earned 9.2% a year against 11.1%. The worst loss was 22% instead of
> 50%, a difference that comes from a single crisis, 2008. So the rule may make losses easier to bear, but we can't show that it earns more, and
> without a gain to show we can't name anyone who pays for it.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **32%** of the effect is left (no interval, the effect in the sample is not clearly above zero). The drop is 0.12 (t = 0.44, p = 0.33).
- If the effect decayed exponentially from the end of the sample, its half-life is 4.63 years.
- Had nothing changed, the effect would have come out above zero with probability 9%. Had half of it gone, that would have shown as a drop with probability 9%. The smallest effect found with a probability of 80% is 0.78.

![Sharpe ratio of the rule minus buy and hold over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: the first with the US market of Kenneth French, the second with five index funds: *Sharpe ratio of the rule minus buy and hold; Sharpe ratio, five asset classes with the rule minus without*. The design was public in commit [`9aa16ef`](https://github.com/SamoraDC/AlphaOnTrial/blob/9aa16efe0f/papers/moving-average-timing/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

At the end of each month, compare an index (dividends included) with the average of its last ten month-ends. If it is above, hold the index for the
next month; if it is below, hold short-term debt. For US stocks from 1900 to 2005 the paper reports a slightly higher return than buy and hold (10.66%
against 9.75% a year) with less volatility, and the largest loss from a peak shrinks from 84% to 50%. The Sharpe ratio rises from 0.29 to 0.43. For
five asset classes in equal parts it rises from 0.75 to 1.20.

In other words, the investor gets less risk without giving up return. But anyone who is out of the market three months in ten sees smaller swings,
skill or no skill. So we added a test of our own: how much volatility does the rule save beyond what random exits would save?

## Reproduction

Measured the way the paper measures, and with the S&P 500 series of Goyal and Welch, US stocks come out within one point of its numbers:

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
index measures how far and how long an investment stays below its last peak.*

Still, this counts only as *partly* reproduced. In monthly returns above the actual bill rate the Sharpe ratio rises by 0.18, against 0.14 in the
paper, but with t = 1.8 even 106 years don't put that clearly above zero.

The calm is easier to see. Most of the random calendars do worse than the rule. Its calm is least unusual in yearly returns, the measure that the
paper uses, where 9.1% of them are as calm. In monthly returns the rule saves 16.0% of the volatility beyond chance. It did so by stepping out of
storms that paid badly: while it was in the market, stocks had a volatility of 14.4% a year, and while it was out they had 23.9% and earned only
0.045% a month above bills. These were wild months, but on average not losing ones.

Most of this calm comes from the 1930s. Without 1929 to 1939, years that we picked after seeing the result, the rule saves 4.9% beyond chance
([table](results/in_and_out.csv)). A rule without skill saves something too: 3.1% in simulated markets that have the average gain of US stocks and in
which storms do not follow falls ([table](results/no_skill.csv)). So "no effect" means 3.1 in this test, not zero. The choice of ten months was not a
lucky one, since averages of 6 to 14 months save between 12.6% and 16.8% ([table](results/lengths.csv)).

The years before 1926 flatter the rule. Their prices are averages of each month, probably in the paper as well, and such averages look as if prices
followed a trend, though it could never have been traded. The gain in Sharpe ratio is 0.43 in those years and 0.12 from 1926 to 2005, and the months
outside the market went from losing 0.57% a month against bills to earning 0.29%.

We got one thing wrong with our own test at first. It was going to be the main effect, and we compared it with a "published" value that the paper
doesn't have. We had computed it ourselves, first as 6.3 and then, after seeing our own 16.0, as 16.5. The review rejected that, before the later data
were opened. The main effect is now the paper's own Sharpe ratio, and our test has no published value.

On five asset classes the paper's result is *not reproduced*. The Sharpe ratio rises by 0.14 (t = 1.3), against 0.45 in the paper. One reason is the
yardstick. The paper counts cash at 4%, while bills paid more in most of these years. Computed in the paper's way for 1976 to 2005, the ratio rises
from 0.89 to 1.24 with the paper's returns and to 1.14 with ours. Against the actual bill rate, the paper's own returns give only 0.68 without the
rule and 0.89 with it ([table](results/portfolio.csv)). Our series also start in 1975 instead of 1972 and come partly from other sources: foreign
stocks from Kenneth French, bonds from the Federal Reserve, commodities from AQR and property from Nareit. But the yearly returns move together, with
a correlation of 0.95 without the rule and 0.91 with it.

## After the sample

The calm is still there. A gain was never clear, and it isn't now. From 2006 to 2025 the rule's Sharpe ratio was 0.057 higher than that of buy and
hold (t = 0.2, interval −0.50 to 0.61). The verdict is *nothing to follow* because the gain wasn't clear in the paper's 106 years either, so there was
nothing for the later years to confirm. Twenty years can't settle it. A gain would have to be about 0.78 to be found four times out of five, and for
the same reason the half-life above means little.

The later years can judge the calm, though:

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

In monthly returns the rule saved 19.3% of the volatility beyond chance (interval 8.4 to 30.1). That is above the 3.1% of a rule without skill, and
the t-value of 3.2 is measured from there. The verdict is *still positive*, although we can't tell whether this is more or less than the 16.0% of the
sample. Stocks had a volatility of 24.2% a year while the rule was out, twice the 11.8% of the months in the market. Across the five classes the rule
saved 14.5% (interval 4.8 to 24.2). In the sample that was only 3.3%, about what a rule without skill saves in US stocks.

The worst loss was 22% instead of 50%, but one crash decides this, that of 2008. Without 2008 and 2009 the worst losses with and without the rule are
about the same (our own check, not in a table). The Sharpe ratio leans on that crash too. In the figure, only the block of years that contains it lies
above zero, and the three after it lie below.

The calm came with a lower return, 9.2% a year against 11.1%. That is the usual price of being out so often: 43% of the random calendars did as well
or better. The months that the rule sat out also paid better than before. Their average went from 0.045% a month above bills until 2005 to 0.99% since
then. At the old average, or at the 0.29% of 1926 to 2005, the gain in Sharpe ratio would not have fallen. But there are only 48 such months, and the
difference may be chance (t = 0.7). Other lengths of the average show no clear gain either, from 0.034 to 0.25 ([table](results/lengths.csv)).

## Can it be traded?

The rule is easy to trade. Since 2006 it has needed 0.75 round trips a year. At 0.05% of the money moved, our assumption for an index fund, that takes
the gain in Sharpe ratio from 0.057 to 0.050, and it would take a cost of 0.38% to remove it. The paper subtracts no costs and calls slippage "near
negligible" (p. 9). So costs are not the problem: the effect is too small and the years are too few for us to show a gain.

Taxes are not counted, and a rule that sells pays them earlier than an investor who holds. If all you want is a smaller loss, the rule delivered it in
2008, but over the twenty years its followers earned two points a year less than investors who held.

## Who pays

We see no loser, because the rule is not shown to earn more than buy and hold. The working paper names nobody. The 2013 edition says that "for someone
to gain, someone else has to lose" (p. 38) and points to habits: people sell winners too early and hold losers too long (p. 63), and they join a
market at its top and leave at the bottom (p. 68).

The data do show what it paid to sit through the storms. From 1926 to 2005, investors who held stocks while the rule was out got 0.29% a month above
bills, against 0.81% in the other months, for almost twice the volatility. That is poor pay for the risk. Since 2006 they have got 0.99%, and the
followers of the rule missed it. These averages are measured, but with errors so large that the step from one to the other is no evidence of a change.

Someone must hold the stocks that others sell in a fall. In 2008 and 2009 the extra sellers were above all the richest and the retired, as US tax
returns show (Hoopes and others [2022](https://doi.org/10.1093/ej/ueab059)). The holders, we guess, are people who need the money only in decades and
can wait until the storm is over. Nothing guarantees that this patience is paid well enough. Moreira and Muir
([2017](https://doi.org/10.1111/jofi.12513)) find that higher volatility does not bring a proportionally higher return, and that the usual stories of
a reward for risk do not explain this.

Was the old gain luck, or did the paper's readers trade it away? Our numbers can't separate the two. The gain was never clear, a quarter of its sample
rests on prices that could not be traded, and a few recoveries decide the 48 later months. Zakamulin ([2018](https://doi.org/10.1111/irfi.12132)) also
finds that moving-average rules, tested without look-ahead, can't be told from buy and hold. All of that fits luck. The other story is a hypothesis:
readers who sell in the same falls could push prices too low, so that staying in the market pays, but we cannot see these readers. The storms
themselves are about as wild as before, costs take almost nothing, and we found no dated change of the market to which these numbers can be tied.

## What Lean proves

Calm alone says nothing about skill. Take a signal that knows nothing about the next month. If stocks beat bills on average, and by less than one
standard deviation, such a rule is calmer than the market and has the lower Sharpe ratio: the ratio is multiplied by the square root of the share of
time invested, and is slightly lower still. [`MovingAverageTiming.lean`](MovingAverageTiming.lean) proves this without any assumption about the shape
of the returns.

Now suppose that the signal forecasts only storms, and that stocks earn the same on average inside and outside the market. Then it raises the Sharpe
ratio if, and only if, the variance of stocks in the months outside is large enough. With 70% of the time invested, it must be more than 2.4 times the
variance in the months inside, plus a little for the average return. US stocks from 1926 to 2005 passed that bar, with 3.14 times the variance where
2.43 was needed, but only because of the 1930s: in the whole sample without 1929 to 1939 it is 1.45 times. From late 1975 to 2005 no asset class
passed, US stocks included, so a gain there had to come from lower returns in the months outside. Since 2006 US stocks have passed again, with 4.20
where 2.33 was needed. No theorem shows that storms follow falls.

In real markets the two averages differ (0.81% and 0.29% a month from 1926 to 2005), which makes that bar only a guide.
[`MovingAverageTimingOutcome.lean`](MovingAverageTimingOutcome.lean) drops the assumption. As long as the rule and the market both earn something on
average, leaving raises the Sharpe ratio exactly when the months outside raise the square of the average return by a smaller share than the average
square of the returns. If they pay nothing or less, leaving always wins, however mild they are. That was so for the averaged prices before 1926, but
since then these months have paid something in both periods. At the 0.99% a month that they paid after 2006, the rule was still on the right side; at
1.4%, buy and hold would have won. The theorem takes these averages as the true ones, which the data don't show: the average outside has an error of
1.3 points a month, so the next twenty years may fall on either side.

## Deviations and limits

- Known before the design: the old project had tested the Sharpe ratio after 2005, on the US market and on five index funds. The 2013 edition tells
  how the rule did until 2012, and a web search showed volatility in and out for 1901 to 2008. We chose the other effects after that. The main effect
  was changed as well, before the later data were opened (see the reproduction).
- We did not read the journal version, because no open copy exists. The numbers come from the working paper of 2006 and the 2013 edition.
- The 3.1% for "no effect" is an estimate and depends on how we simulated the markets. Tested against zero, 20.5% of our intervals would lie above it
  in simulated markets as long as the sample, and 9.5% in markets of 20 years ([table](results/no_skill.csv)), although nothing in these markets
  announces the storms. The test of the five classes still uses zero.
- Trades happen at the price that gives the signal, as in the paper. Our cash earns the rate of Treasury bills, the paper's cash the rate of
  commercial paper.
- Related studies here: [trend following](../time-series-momentum/README.md), [forecasts](../equity-premium-prediction/README.md) of the stock market,
  and [rules in crypto](../trading-strategies-151/README.md).
