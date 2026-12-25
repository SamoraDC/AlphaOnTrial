# Does leaving stocks below their ten-month average make them safer?

Faber (2007), [A Quantitative Approach to Tactical Asset Allocation](https://doi.org/10.3905/jwm.2007.674809), *The Journal of Wealth Management* 9(4), 69–79; read in
the working paper of July 2006. The author offers [his edition of 2013](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf) on his own site. We found no code
of his.

> **Resumo.** A regra é simples: fique no índice enquanto ele estiver acima da média dos últimos dez fins de mês; abaixo dela, fique em títulos de curto prazo. Para as ações dos
> EUA de 1900 a 2005, nossos números ficaram muito perto dos do artigo. De 2006 a 2025, o retorno por unidade de risco (índice de Sharpe) foi só 0,057 maior que o de quem comprou e
> segurou, o que pode ser acaso. A calma continuou: a maior perda foi de 22% em vez de 50%, mas essa diferença vem de uma única crise, a de 2008. No período, a regra rendeu 9,2% ao
> ano, contra 11,1% de quem segurou. Ela pode ajudar a dormir melhor; que ajude a ganhar mais não está demonstrado.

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
- What these data can show: an unchanged effect would come out above zero with probability 9%; the smallest effect found with 80% is 0.78. The loss of half of it would show as a drop with probability 9%, and as *decayed* less often, since it must also stay above zero.

![Sharpe ratio of the rule minus buy and hold over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: the first with the US market of Kenneth French, the second with five index funds: *Sharpe ratio of the rule minus buy and hold; Sharpe ratio, five asset classes with the rule minus without*. The design was public in commit `9aa16ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

At the end of each month compare an index, dividends included, with the average of its last ten month-ends. Above it, hold the index for the next month; below it, hold
short-term paper. For US stocks from 1900 to 2005 the paper reports a slightly higher return than buy and hold (10.66% against 9.75% a year), less volatility and a
largest loss of 50% instead of 84%: the Sharpe ratio, the return above cash per unit of volatility, rises from 0.29 to 0.43. On five asset classes in equal parts it
rises from 0.75 to 1.20. A rule that is out in three months of ten is calmer even if a coin decides when. So we add a test of our own: how much volatility does the rule
save **beyond chance**?

## Reproduction

Measured as in the paper, US stocks come out within one point of its numbers, with the S&P 500 series of Goyal and Welch. The verdict is *partly* all the same: in monthly returns above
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

*US stocks, 1900 to 2005; the paper's columns are its Table 2. "Random times" moves the rule's calendar by every possible number of months.* The rule beats most of these copies. Its calm is the
least special in yearly returns, as in the paper: 9.1% of the random calendars are as calm. In monthly returns it saves 16.0% beyond chance.

- **How.** While the rule was in, stocks moved by 14.4% a year; while it was out, by 23.9%, and then they earned only 0.045% a month above bills. The rule avoided storms
  that were poorly paid, not months that lost on average.
- **Before 1926 the prices are averages of each month**, probably in the paper too. Such prices look like a trend that nobody could trade. The gain in Sharpe ratio is
  0.43 in these years and 0.12 since. The months outside lost 0.57% a month against bills before 1926 and earned 0.29% since ([table](results/in_and_out.csv)).
- **The 1930s carry the calm.** Without 1929 to 1939, years picked after seeing the result, the rule saves 4.9% beyond chance instead of 16.0% (same table).
  In made-up markets with the average gain of US stocks, where storms do not follow falls, it still saves 3.1% ([table](results/no_skill.csv)). So 3.1 and not zero counts as
  "no effect".
- **Other lengths** of the average, from 6 to 14 months, save 12.6% to 16.8% beyond chance ([table](results/lengths.csv)): ten is no lucky pick.
- **Five asset classes: not reproduced.** Above real bills the gain in Sharpe ratio is 0.14 (t = 1.3) against 0.45. One reason is the measure: the paper counts cash at 4%, while bills
  paid more in most of these years. Computed its way for 1976 to 2005, the ratio rises from 0.89 to 1.24 in its returns and to 1.14 in ours; against real bills its own returns
  give only 0.68 and 0.89 ([table](results/portfolio.csv)). Our series start in 1975 instead of 1972 and are partly from other sources, but the yearly returns
  move together (correlation 0.95 without and 0.91 with the rule).

## After the sample

***Nothing to follow*** is the word for the main number: in the paper's 106 years the gain in Sharpe ratio could not be told from zero, so later years have nothing to confirm. From 2006 to 2025 it
is 0.057 a year (t = 0.2, interval −0.50 to 0.61). Twenty years cannot say more: only a gain of about 0.78 would be found four times out of five. For the same reason the half-life above means little.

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

- **Volatility.** In monthly returns the rule saved 19.3% beyond chance (interval 8.4 to 30.1). That is above the 3.1% of a rule without skill; t = 3.2 measures this distance. The verdict
  is *still positive*: whether less or more is left than the 16.0% of the sample cannot be told. While the rule was out, stocks moved by 24.2% a year, twice the 11.8% inside.
- **Five classes.** They saved 14.5% (interval 4.8 to 24.2), after only 3.3% in the sample, which is about what no skill gives in US stocks.
- **The largest loss** was 22% instead of 50%, but one crash decides this, that of 2008. In the figure only the block of years with that crash lies above zero; the three after it lie below. In a check of the
  raw data without 2008 and 2009, the largest losses with and without the rule are about the same.

**The return was lower.** The rule earned 9.2% a year, buy and hold 11.1%. That is the usual price of being out so often: 43% of the random calendars did as well or better. The months outside had earned 0.045% a month above bills
until 2005; since then they earned 0.99%. If they had still earned the old average, or the 0.29% of 1926 to 2005, the gain in Sharpe ratio would not have fallen. But these are 48 months, and the difference may be chance
(t = 0.7). Other lengths of the average show no clear gain either, from 0.034 to 0.25 ([table](results/lengths.csv)).

## Can it be traded?

Easily, but a gain is *not shown*, and costs are not the reason. The paper takes off none and calls slippage "near negligible" (p. 9). We charge 0.05% of the money moved, an assumption for an index
fund. With 0.75 round trips a year since 2006 the gain is 0.050 after them instead of 0.057; it would take a cost of 0.38% to remove it. The effect is too small and the years are too few. Taxes are not counted; a
rule that sells pays them earlier than somebody who holds. As a way to a smaller loss the rule worked in 2008. Over the twenty years its owner ended with two points of return a year less.

## Who pays

**In the authors' view.** The working paper names nobody. The edition of 2013 says that "for someone to gain, someone else has to lose" (p. 38) and points to habits:
people sell winners too early and hold losers too long (p. 63), and join a market at its top and leave at the bottom (p. 68).

**In the data** no loser is seen, because the rule is not shown to earn more. We see only who sat through the storms. From 1926 to 2005 whoever held stocks while the rule was out got 0.29% a month above bills, against
0.81% in the other months, for almost twice the volatility: poor pay for the risk. Since 2006 he got 0.99%, and the follower went without it. *The averages are evidence; their errors are so large that the
change from one to the other is not.*

**Why they accept it.** Somebody must hold the shares that others sell in a fall. In 2008 and 2009 the extra sellers were above all the richest and the retired, as US tax returns show (Hoopes and others
[2022](https://doi.org/10.1093/ej/ueab059)). A holder who needs the money only in decades can sit through it. That he is paid enough for it is not a rule: Moreira and Muir
([2017](https://doi.org/10.1111/jofi.12513)) find that higher volatility does not bring a proportionally higher return, and that the usual stories of a reward for risk do not explain this. *That the holders outside are such
patient people is a hypothesis.*

**What changed.** Not the storms: they are about as wild as before, so the risk did not go away. Not the costs: they take almost nothing. That leaves two sources that our numbers cannot separate. *Luck*: the old gain was
never clear, a quarter of its sample rests on prices that nobody could trade, and a few recoveries decide the 48 later months. Zakamulin ([2018](https://doi.org/10.1111/irfi.12132)) also finds that moving averages, tested without looking
ahead, cannot be told from buy and hold. *Readers* of the paper who sell in the same falls could push prices too low and make staying pay; that is a hypothesis, and we cannot see them. We found no dated change
of the market that these numbers can be tied to.

## What Lean proves

[`MovingAverageTiming.lean`](MovingAverageTiming.lean) asks what the signal must know. It assumes nothing about the shape of the returns.

- **A signal that knows nothing** gives a calmer portfolio with a lower Sharpe ratio, if stocks beat bills on average, by less than one standard deviation. The ratio is multiplied
  by the root of the share of time invested, and is slightly lower still. Less volatility alone is therefore no evidence for a timing rule.
- **A signal that forecasts only storms** raises the Sharpe ratio exactly when the variance outside is large enough: with 70% of the time invested, more than 2.4 times
  the variance inside, plus a little for the average return.
- US stocks from 1926 to 2005 passed that bar, with 3.14 times where 2.43 were needed, but only through the 1930s: without 1929 to 1939 it is 1.45 in the whole sample. From late
  1975 to 2005 neither they (1.51 of 2.34) nor any other class passed: a gain there had to come from lower returns.
  The bar assumes that stocks earn the same inside and outside; from 1926 to 2005 they did not (0.81% and 0.29% a month), so it is only a guide there, and the second file drops the assumption. Since 2006 US stocks passed again (4.20 of 2.33). No theorem shows that storms follow falls.

**Why no gain is shown.** [`MovingAverageTimingOutcome.lean`](MovingAverageTimingOutcome.lean) drops the assumption that stocks earn the same inside and outside. Leaving raises the Sharpe ratio exactly when the months outside raise the
square of the average return by a smaller share than the average square of the returns. If they pay nothing or less, leaving always wins, however mild they are. That was so for the averaged prices before 1926; since then they paid something in both
periods. After 2006 they paid 0.99% a month and the rule was still on the right side; with 1.4% buy and hold would have won. The theorem takes these averages as the true ones, and the data do
not show that: the average outside has an error of 1.3 points a month, so the next twenty years can fall on either side.

## Deviations and limits

- **The journal's text was not read**, since no open copy exists. The numbers are from the working paper of 2006 and the edition of 2013.
- **The main effect was changed before the later data were opened.** At first it was the volatility saved beyond chance, with a published value that we had computed ourselves: 6.3, and after
  seeing our own 16.0 another one, 16.5. The second reader refused that. Now it is the paper's own Sharpe ratio, and our test has no published value.
- **Later results known before the design.** The old project had tested the Sharpe ratio after 2005, on the US market and on five index funds. The edition of 2013 tells
  how the rule did until 2012, and a web search showed volatility in and out for 1901 to 2008. The other effects were chosen after that.
- **"No effect" for the calm is an estimate.** The 3.1% depend on how we made up the markets. Against zero, 20.5% of our intervals would lie above it at the length of the sample and 9.5% over
  20 years ([table](results/no_skill.csv)), although nothing announces the storms. The test of the five classes still uses zero.
- **Trades happen at the price that gives the signal**, as in the paper. Our cash earns the bill rate, the paper's that of commercial paper. Related: [trend
  following](../time-series-momentum/README.md), [forecasts](../equity-premium-prediction/README.md), [rules in crypto](../trading-strategies-151/README.md).
