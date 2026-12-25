# Do the 101 formulas of a hedge fund still earn money when everybody can read them?

Kakushadze (2016), [101 Formulaic Alphas](https://doi.org/10.1002/wilm.10525), *Wilmott* 2016(84), 72–80, July 2016. We read the third version on
[arXiv](https://arxiv.org/abs/1601.00991) of March 2016; the pages cited below are those of its PDF. The first version was public on 5 January 2016.
The formulas are "also computer code" (p. 1), but the returns behind the tables belong to WorldQuant and are not public.

> **Summary.** The paper prints 101 trading formulas of a fund. In US stocks these formulas had an average Sharpe ratio (gain per unit of risk) of
> 2.27 a year before costs. The fund's data are secret, so the calculation cannot be repeated; we tested the formulas in another market, the 50 most
> traded futures of Binance. From 2021 to 2026 the average formula earned nothing even before costs, and the mix of all formulas lost 26.2% a year
> after costs, so it cannot be traded. Mixing many formulas divides the risk but does not create a gain that is not there. We saw nobody who pays the
> followers of the formulas. The followers themselves pay, in fees and in the gap between buying and selling prices, because they trade almost their
> whole capital every day.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **absent** | **no** |

| Estimate (t) | Published | Ours, days used to write the code | Ours, all other days |
| --- | ---: | ---: | ---: |
|  | 2010-01 to 2013-12 | 2020-01 to 2020-12 | 2021-01 to 2026-12 |
| **Average Sharpe ratio of the formulas**, a year | 2.27 | −0.48 (−1.6) | −0.0026 (0.0) |
| … the same after trading costs |  | −1.60 (−5.9)\* | −0.85 (−6.8)\* |
| All formulas in equal parts, % per year |  | −38.1 (−1.9) | −1.52 (−0.1) |
| … the same after trading costs |  | −64.1 (−3.2)\* | −26.2 (−2.4)\* |
| The ten best of the past year, chosen anew each month, % per year |  |  | −9.02 (−0.8) |
| … the same after trading costs |  |  | −28.0 (−2.5)\* |
| What two formulas do not share: 100 less their average correlation, % | 84.1 | 91.6 (62.0)\* | 90.6 (102.3)\* |
| Change of the average Sharpe ratio from one year to the next, per year |  | −1.66 (−1.0) | −0.0010 (0.0) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 0% (95% interval −11% to 11%). Another market or period is used, so a difference may come from the market and not from time.

![Average Sharpe ratio of the formulas over time](results/effect.svg)

Data: 46,576 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

WorldQuant, a quantitative fund, allowed the author to print 101 formulas that turn daily prices and volumes into a ranking of stocks, 80 of them in
use at the time (p. 7). Some formulas sell what has just risen and buy what has just fallen, some do the opposite, and many mix the two (p. 4) or use
a relation between price and volume. From 2010 to 2013 the average formula had a Sharpe ratio of 2.27 before costs (yearly return divided by its
standard deviation, Table 1) and held a stock for about two days. What matters in the paper is how many formulas there are: two of them have a
correlation of only 15.9% on average, so a mix of many weak formulas is steadier than each single one. The fund trades only the mix (p. 2).

## Reproduction

We cannot recompute the returns of the paper, so we run its formulas in another market: on all futures of Binance that are quoted in USDT, a digital
dollar, delisted ones included, from January 2020 on. All these data are later than the publication of the formulas. We used 2020 to write the code;
the test begins in 2021. Every midnight (UTC) a formula ranks the 50 contracts with the largest traded value over the last 30 days, among those that
have traded for at least 60 days; in 2020 there were only 31 on average. The portfolio buys the upper half, sells the lower half short and is held for
a day; orders are filled five minutes after midnight. All results include funding, the payment between the buyers and the sellers of these futures.

In 2020 the formulas did not work: their average Sharpe ratio was −0.48 before costs (t = −1.6; the t-value is the estimate divided by its standard
error). The 58 formulas that sell what has risen in the last five days had −0.89, and the 4 that clearly buy it had 1.01 (the tables of 2020 are in
commit `6f71ab7`). We sort the formulas by their correlation with the last five days in the period that we look at, so the groups can change a little
from one period to another. We did not reverse any formula after seeing this. As in the paper, a portfolio traded fast (0.78 of the capital per day,
against 0.55 in the paper) and two formulas had little in common (a correlation of 8.4%, against 15.9%).

## After the sample

**No gain, even before costs.** From 2021 to 2026 the average formula had a Sharpe ratio of −0.003 a year (t = 0.0, interval −0.24 to 0.24). The
verdict is *absent* and not *inconclusive*, because even the upper end is below half of the published 2.27. A small gain is not ruled out. After costs
the ratio was −0.85 (t = −6.8). We cannot compare the time before and after publication, because all our days come after it. We saw no fading either:
the ratio changed by −0.001 from one year to the next, though the interval, −0.20 to 0.19, leaves room for a slow change. In the figure no quarter is
clearly above zero. In this market the gain did not disappear; we never saw it at all.

**We found no way to pick the good ones.** Of the 100 formulas that we could test, 49 were above zero before costs and 5 after costs. The best of
these, number 36, had 0.15, and one worthless formula in three looks as good by chance (p = 0.32; [table](results/formulas.csv)). A good year said
nothing about the next: the correlation between the rankings of two years in a row lay between −0.14 and 0.10, where 1 would mean the same order and 0
no relation ([table](results/years.csv)). Whoever used the ten best formulas of the past year, chosen anew each month, lost 28.0% a year after costs
(t = −2.5), and lost in every year from 2022 on. Before costs the result was −9.0%, which may be chance (t = −0.8). One statement of the paper did
hold: two formulas have little in common, with a correlation of 9.4% against 15.9%.

## Can it be traded?

**No. The first reason is the size of the effect, the second is the costs.** The mix of all formulas in equal parts, which is the version one would
trade, lost 26.2% a year after costs (t = −2.4, interval −47.9% to −4.5%). Before costs it earned −1.5% (interval −23% to 20%), and the costs took
24.7%. So even the upper end of the interval would not have paid the costs. The mix buys and sells 0.93 of its capital a day, and we charge about 7
cents for 100 dollars traded.

<!-- table mix -->
| The mix | Traded per day | Before costs % | After costs % | Sharpe ratio before | Sharpe ratio after |
| --- | ---: | ---: | ---: | ---: | ---: |
| as designed | 0.93 | −1.52 | −26.2 | −0.053 | −0.91 |
| an hour after the close | 0.93 | 2.12 | −22.6 | 0.073 | −0.78 |
| positions averaged over 5 days | 0.35 | 2.14 | −7.16 | 0.086 | −0.29 |
| positions averaged over 20 days | 0.16 | 4.56 | 0.22 | 0.20 | 0.0094 |
| only the more traded half | 0.94 | −19.1 | −42.3 | −0.53 | −1.17 |
| only the less traded half | 0.96 | 21.4 | −6.08 | 0.56 | −0.16 |
| with the lowest public fee | 0.93 | −1.52 | −16.4 | −0.053 | −0.57 |
<!-- /table -->

*2021 to 2026; % per year of a capital that is kept constant, and Sharpe ratios.* Entering an hour later is no worse, so speed between five minutes
and an hour is not the problem; we did not measure the first five minutes. Holding for longer saves costs, and with 20 days the mix ends at about
zero: this removes the loss but does not make a gain. The less traded half of the contracts earned 21.4% before costs, but a Sharpe ratio of 0.56 over
six years may still be chance (t about 1.4), and costs took all of it.

Could it have paid? The yearly return of the mix has a standard deviation of about 29%, so it needed a Sharpe ratio of 0.86 before costs just to pay
for its trades; it had −0.05. The published 2.27 would have been more than enough. In the paper's own market a formula earned 6.0% a year and traded
0.55 of the capital per day on average (Table 1), about 4.4 cents per 100 dollars traded. That is less than the 7 cents that we charge, so it could
only pay for a fund that trades more cheaply. Our costs are the fee that a regular client paid on that day ([sources](../../catalogue/fees.csv)), one
price step and one basis point (0.01%). One can sell a future short without borrowing a coin. These costs are realistic for orders of a few thousand
dollars; we did not measure how much more money the strategy could take.

## Who pays

**In the author's view.** The paper does not say. It calls most such formulas "faint and ephemeral" (p. 2) and sorts them into bets on a return to the
mean and bets on a trend (p. 4), but it does not say who is on the other side.

**In the data** (*evidence*) we saw nobody who pays the followers of the formulas; the followers themselves pay. For the 58 formulas that sell what
rose, the contracts bought brought a gain of 7.3% a year, the contracts sold short brought a loss of 5.9%, and funding took another 3.2%
([table](results/kinds.csv)). The 24.7% of costs go to the exchange and to those who quote the prices; with the lowest fee they would be 9.8
percentage points less. The fee is public; the rest is a cautious estimate. The three formulas that clearly buy what rose in these years (there were
four in 2020) had a Sharpe ratio of 0.20 before costs, the 58 that sell it −0.07. This difference may be chance, but it points the same way as our
study of [151 strategies](../trading-strategies-151) on the same contracts, where only momentum stands out.

**Why a loser would accept it.** In stocks this was probably someone in a hurry, for whom waiting costs more than a bad price. *Evidence of others:* a
daily bet on a return to the mean earned 3.57% a day in the smallest tenth of US stocks in 1995 and 0.04% in the largest, before costs; by 2007 the
smallest tenth gave 0.57% ([Khandani and Lo](http://web.mit.edu/Alo/www/Papers/august07.pdf), pp. 12 and 13). Nagel
([2012](https://doi.org/10.1093/rfs/hhs066), abstract) sees such returns as the pay for supplying liquidity, that is, for being ready to trade when
others must. *That such a loser also paid the paper's formulas is our hypothesis;* the paper does not show separate returns for stocks bought and sold
or for large and small stocks.

This loser may be missing here because we trade the contracts that have the most buyers and sellers. Among more than 3600 coins yesterday's losers
beat yesterday's winners, but among the few largest it was the reverse ([Zaremba and others 2021](https://doi.org/10.1016/j.irfa.2021.101908),
abstract); [Bianchi and others (2022)](https://doi.org/10.1016/j.jbankfin.2022.106547) find this pay mostly in coins with little trading ([working
paper](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf),
abstract). Our two halves point that way, 21.4% for the less traded against −19.1% for the more traded, as they did in 2020. *Still a hypothesis:*
neither half is clearly different from zero, and we did not test the difference.

**What changed.** There are four possible reasons for the difference between the paper and our result, and our numbers can decide only about the
first.
- *Costs and rules (evidence)* are not why the gain is missing, since it is missing before costs. They determine the size of the loss. The fee rose
  from 0.04% to 0.05% between May 2023 and May 2024 ([sources](../../catalogue/fees.csv)).
- *Luck and choice (hypothesis):* all 101 formulas did well in 2010–2013, the worst with 1.24 (Table 1). The author says that they were picked mainly
  for being simple (p. 2, note 5), but a list without a single failure looks as if success had also played a role, and this alone would make the
  numbers too high.
- *Readers (hypothesis):* everybody could copy the formulas from [5 January 2016](https://arxiv.org/abs/1601.00991). Our data begin later, so we
  cannot see how much of the gain readers took away. We only see no further decline since 2021.
- *Another market, other losers (hypothesis):* our market has no opening, no close and no industries, and its clients are different. We changed the
  market and the years together, so we cannot separate their effects.

## What Lean proves

[`FormulaicAlphas.lean`](FormulaicAlphas.lean) proves the argument for mixing, for formulas that are alike (the same average return, the same risk and
the same correlation between any two). Mixed in equal parts, *n* formulas with a correlation ρ that is not below zero have the Sharpe ratio of one of
them times the square root of *n*/(1 + (*n* − 1)ρ). So the correlation sets a ceiling: with the averages of the paper, 101 formulas would reach 5.5
and a million would stay below 5.7. The mix also saves trades, because what one formula buys is set off against what another one sells. So whenever
the formulas pay on average after costs, their mix pays too; an example shows that the reverse is false. Nothing here says that a single formula earns
anything.

**What went wrong.** [`FormulaicAlphasOutcome.lean`](FormulaicAlphasOutcome.lean) says where the gain of a mix can come from. The result holds for any
number of formulas, any correlation and any weights that add up to one, fixed or chosen anew each month. The gain is what the average formula earns
plus what the weights *know*, that is, how much more weight the better formulas get. Low correlation is not in that sum: it reduces the risk, but it
cannot replace a missing gain. In our data the average formula earned nothing, equal weights know nothing by definition, and the choice of the ten
best formulas of the past year did not show any such knowledge. A hundred alike formulas with our correlation would have 3.1 times the Sharpe ratio of
one, but 3.1 times nothing is nothing. If the true average is zero or below, setting off trades cannot save the mix: it loses as soon as it trades.
Bad luck is not enough to explain the result either: if the average formula were better than measured by twice its standard error, such a mix would
still not reach the 0.86 that our costs require. In theory mixing also multiplies a loss per unit of risk; here it hardly did (−0.91 against −0.85 for
a single formula), since trades were set off. *Not shown by the data:* that the true average is not above zero (our interval goes up to 0.24), that
the formulas are alike, and that 2021 to 2026 tell us what to expect in the future. Our mix is also scaled every day to use the whole capital, while
the proofs keep the scale fixed. Other weights may know more: the author combines formulas "in a sophisticated fashion" (p. 2), and we tried only two
simple ways.

## Deviations and limits

- **What could overturn this.** A test on US stocks that includes the failed companies (we know of no free file that has them); better weights; or
  less traded coins, bought and sold with waiting orders. The number of contracts also matters: a bet spread over 2000 stocks swings less than one
  spread over 50. If they moved independently, the same skill would give a Sharpe ratio 6.3 times smaller here, 0.36 instead of 2.27, not far above
  our interval. So we can rule out the published *size*, but not a weaker skill.
- **Another market.** The paper has US stocks, probably about 2000 of them (p. 7 names that number as an example); we have futures, until late 2025
  all on coins. From December 2025 Binance also lists contracts on shares, metals and oil. We treat them like the others;
  [`years.csv`](results/years.csv) shows 2026 separately.
- **Before or after the close.** Four formulas (42, 48, 53 and 54) were traded at the close whose price they use, the others on the next day (p. 4,
  note 11). Here there is no such difference: all orders are filled five minutes after midnight, never at the price that gave the signal. Formulas
  about the gap between a close and the next opening price lose their meaning, because this market never closes.
- **Changed formulas and positions.** Number 56 is left out, because it needs the market value of each company. Eighteen formulas subtract the average
  of an industry; coins have none, so we subtract the average of all contracts. The paper does not say how a value becomes a position. We hold the 50
  contracts in proportion to the distance of their rank from the middle; otherwise a formula whose values are in dollars would invest everything in
  the coin with the highest price. Ranks and averages *inside* a formula compare all contracts of the day. Constants in dollars, such as the 0.001 in
  number 101, are kept.
- **How we read the text.** We measure volume in dollars, because the formulas compare it with an average in dollars. A window of 4.9 days means 4
  days, as the paper says. A division by zero gives no value. For "which day" a maximum occurred, we count the days since then, as on the later
  platform of the same firm ([copy of its manual](https://polars-ta.readthedocs.io/en/latest/wq/time_series/)). Other ways to read these points change
  the average only a little ([table](results/versions.csv)).
- **Checked and changed while the later data were sealed.** The program reads the formulas directly from the article, so none was copied by hand. A
  second program, written by the reviewer without this code, gave the same average for 2020 (−0.48). Rounding errors had put values that should be
  equal into an arbitrary order; the correction moved the average for 2020 from −0.47 to −0.48. We now report 100 less the correlation instead of the
  correlation itself, so that a larger number supports the paper. We added the table of the mix after the design was first published. After the
  opening a third program, by another reader, computed the average for 2021 to 2026 from the five-minute prices and found the same: zero to two
  decimals.
- **Known when the design was written:** our studies of [reversal](../short-term-reversal) and [momentum](../momentum) in stocks, and reports of
  one-day reversal in coins. No result of these formulas on coins was known.
