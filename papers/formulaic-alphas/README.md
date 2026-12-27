# Do a hedge fund's 101 formulas still earn money once everybody can read them?

Kakushadze (2016), [101 Formulaic Alphas](https://doi.org/10.1002/wilm.10525), *Wilmott* 2016(84), 72–80, July 2016. The first version was public on 5
January 2016. We read the third one, of March 2016, on [arXiv](https://arxiv.org/abs/1601.00991) and cite the pages of its PDF. The formulas are "also
computer code" (p. 1), but the returns behind the tables belong to WorldQuant and are not public.

> **Summary.** Mixing a hundred weak signals spreads the risk, but it doesn't create a gain that isn't there. This paper prints 101 trading formulas
> of a fund. In US stocks they had an average Sharpe ratio of 2.27 a year before costs, but the returns behind that number are not public, so we can't
> repeat the calculation. We ran the formulas on another market instead, the 50 most traded futures of Binance. From 2021 to 2026 the average formula
> made nothing there, not even before costs, and the mix of all formulas, the version you would trade, lost 26.2% a year after them. It buys and sells
> almost its whole capital every day, so its followers pay the exchange and the market makers. We saw nobody who pays the followers.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 0% of the published one (95% interval −11% to 11%). It comes from another market or period, so a difference need not be decay.

![Average Sharpe ratio of the formulas over time](results/effect.svg)

Data: 46,576 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`6f71ab7`](https://github.com/SamoraDC/AlphaOnTrial/blob/6f71ab7c4a/papers/formulaic-alphas/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

WorldQuant, a quantitative fund, allowed the author to print 101 of its formulas, 80 of them in use at the time (p. 7). Each one turns daily prices
and volumes into a ranking of stocks. Some sell what has just risen and buy what has just fallen, some do the opposite, and many mix the two (p. 4) or
use a relation between price and volume. From 2010 to 2013 the average formula had a Sharpe ratio of 2.27 before costs and held a stock for about two
days (Table 1).

The paper's argument is about their number, though. It calls most such formulas "faint and ephemeral" (p. 2). But two of them have a correlation of
only 15.9% on average, so a mix of many weak ones is steadier than any single one. The fund trades only the mix (p. 2).

## Reproduction

We can't recompute the paper's returns, so we took the formulas to another market: all futures that Binance quotes in USDT, a digital dollar, delisted
ones included. The program reads the formulas straight from the article, so none was copied by hand. Our data begin in January 2020, when the formulas
were already public. We used that year to write the code, and the test starts in 2021.

Every midnight (UTC) a formula ranks 50 contracts, those with the largest traded value over the last 30 days among all that have traded for at least
60 days (in 2020 there were only 31 on average). The portfolio buys the upper half, sells the lower half short and is held for a day. Orders are
filled five minutes after midnight, and all results include funding.

In 2020 the formulas did not work. Their average Sharpe ratio was −0.48 before costs (t = −1.6). The 58 formulas that sell what has risen in the last
five days had −0.89, while the 4 that clearly buy it had 1.01 (the tables of 2020 are in commit `6f71ab7`). We saw this and did not reverse any
formula. The groups can change a little from one period to another, because we sort the formulas by their correlation with the last five days in the
period that we look at.

The −0.48 was first a −0.47. Rounding errors had put values that should be equal into an arbitrary order, and we corrected this while the later data
were still sealed. A second program, written in review without our code, gave the same −0.48.

Two things did look like the paper. A portfolio traded fast, 0.78 of the capital per day against 0.55 in the paper, and two formulas had little in
common, with a correlation of 8.4% against 15.9%.

## After the sample

The later years brought no gain either, not even before costs. From 2021 to 2026 the average formula had a Sharpe ratio of −0.003 a year (interval
−0.24 to 0.24), and −0.85 after costs (t = −6.8). In the figure no quarter is clearly above zero. After the later data were opened, another review
computed the average again with a third program, from the five-minute prices, and got the same: zero to two decimals.

Even 0.24, the upper end of that interval, is below half of the published 2.27, so the verdict is *absent* and not *inconclusive*. A small gain is not
ruled out, though. We also hold few contracts, and a bet spread over 2000 stocks swings less than one spread over 50. If they moved independently, the
same skill would give a Sharpe ratio 6.3 times smaller here, 0.36 instead of 2.27, and that is not far above our interval. So we can rule out the
published size, but not a weaker skill. A test on US stocks that includes the failed companies could still overturn our answer (we know of no free
file that has them). So could better weights, or less traded coins that are bought and sold with limit orders.

We saw no fading since 2021. The average ratio changed by −0.001 from one year to the next, although the interval (−0.20 to 0.19) leaves room for a
slow change. We can't compare this with the time before publication, because all our days come after it. In this market the gain did not disappear. We
never saw it at all.

Nor did we find a way to pick the good formulas. Of the 100 that we could test, 49 were above zero before costs and 5 after costs. The best of these,
number 36, had 0.15, and one worthless formula in three looks as good by chance (p = 0.32; [table](results/formulas.csv)). A good year said nothing
about the next one either. The rankings of two years in a row had a correlation between −0.14 and 0.10, where 1 would mean the same order and 0 no
relation ([table](results/years.csv)). A trader who used the ten best formulas of the past year, chosen anew each month, lost 28.0% a year after costs
(t = −2.5) and lost in every year from 2022 on. Before costs it was −9.0%, which may be chance (t = −0.8).

The formulas that follow a move did a little better than those that bet against it. The three that clearly buy what rose in these years (there were
four in 2020) had a Sharpe ratio of 0.20 before costs, against −0.07 for the 58 that sell it. This difference may be chance, but it points the same
way as our study of [151 strategies](../trading-strategies-151) on the same contracts, where only momentum stands out.

One statement of the paper did carry over. Two formulas have little in common here as well, with a correlation of 9.4%.

## Can it be traded?

No. The version to trade is the mix of all formulas in equal parts. Before costs it made −1.5% a year (interval −23% to 20%), costs took 24.7%, and
the result was a loss of 26.2% (t = −2.4, interval −47.9% to −4.5%). Even the upper end of the first interval would not have paid the costs. The mix
buys and sells 0.93 of its capital a day, and we charge about 7 cents for 100 dollars traded.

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

*2021 to 2026, in % per year of a capital that is kept constant, and Sharpe ratios.*

Other ways to trade the mix don't help. Entering an hour later is no worse, so speed between five minutes and an hour is not the problem (we did not
measure the first five minutes). Holding for longer saves costs, and with positions averaged over 20 days the mix ends at about zero, but that only
removes the loss. The less traded half of the contracts earned 21.4% before costs. Still, a Sharpe ratio of 0.56 over six years may be chance (t about
1.4), and costs took all of it.

Just to pay for its trades the mix needed a Sharpe ratio of 0.86 before costs, because its yearly return has a standard deviation of about 29%. It had
−0.05. The published 2.27 would have been more than enough. But in the paper's own market a formula earned 6.0% a year and traded 0.55 of the capital
per day on average (Table 1), so it earned about 4.4 cents per 100 dollars traded. That is less than our 7 cents, which means that a formula could
only pay for a fund that trades more cheaply.

Our costs are one price step, one basis point and the fee that a regular client paid on that day, which rose from 0.04% to 0.05% between May 2023 and
May 2024 ([sources](../../catalogue/fees.csv)). They are realistic for orders of a few thousand dollars. We did not measure how much more money the
strategy could take. A future can be sold short without borrowing a coin.

## Who pays

As far as we can see, the followers of the formulas pay, and nobody pays them. The 24.7% of costs go to the exchange and to the market makers who
quote the prices. With the lowest public fee they would be 9.8 percentage points less. (The fee is public, and the rest is a cautious estimate.)
Prices did not make up for it: for the 58 formulas that sell what rose, the long side gained 7.3% a year, but the short side lost 5.9% and funding
took another 3.2% ([table](results/kinds.csv)).

The author sorts the formulas into bets on a return to the mean and bets on a trend (p. 4), but doesn't say who is on the other side. In stocks the
loser was probably a trader in a hurry, for whom waiting costs more than a bad price. [Khandani and
Lo](http://web.mit.edu/Alo/www/Papers/august07.pdf) (pp. 12 and 13) find that a daily bet on a return to the mean earned 3.57% a day in the smallest
tenth of US stocks in 1995 and 0.04% in the largest, before costs, and that by 2007 the smallest tenth gave 0.57%. Nagel
([2012](https://doi.org/10.1093/rfs/hhs066), abstract) sees such returns as the compensation for providing liquidity, which means being ready to trade
when others must. That such a trader also paid the paper's formulas is only our hypothesis, because the paper shows no separate returns for stocks
bought and sold or for large and small stocks.

This loser may be missing here because we trade the contracts that have the most buyers and sellers. Among more than 3600 coins yesterday's losers
beat yesterday's winners, but among the few largest it was the other way round ([Zaremba and others 2021](https://doi.org/10.1016/j.irfa.2021.101908),
abstract). [Bianchi and others (2022)](https://doi.org/10.1016/j.jbankfin.2022.106547) find this compensation mostly in coins with little trading
([working
paper](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf),
abstract). Our two halves point that way too, as they did in 2020: from 2021 on the less traded one earned 21.4% before costs and the more traded one
−19.1%. But neither half is clearly different from zero, and we did not test the difference, so this also stays a hypothesis.

Why is our number so far from the paper's? Costs are not the reason, since the gain is missing before them. They only determine how large the loss is.
The published number itself may be too high. All 101 formulas did well in 2010–2013, the worst with a Sharpe ratio of 1.24 (Table 1). The author says
that they were picked mainly for being simple (p. 2, note 5), but a list without a single failure looks as if success had also played a role, and this
alone would push the numbers up. Readers may have taken a part of the gain, since everybody could copy the formulas from [5 January
2016](https://arxiv.org/abs/1601.00991) on. Our data begin later, so we can't see how much; we only see no further decline since 2021. And our market
is a different one, with other clients and without an opening, a close or industries. We changed the market and the years together, so we can't
separate their effects.

## What Lean proves

The argument for mixing is easiest to state for formulas that are alike: the same average return, the same risk and the same correlation ρ between any
two. If ρ is not below zero, *n* of them in equal parts have the Sharpe ratio of a single one times the square root of *n*/(1 + (*n* − 1)ρ)
([`FormulaicAlphas.lean`](FormulaicAlphas.lean)). The correlation therefore sets a ceiling. With the averages of the paper, 101 formulas would reach
5.5, and a million would still stay below 5.7. The mix also saves trades, because what one formula buys is netted against what another one sells.
Whenever the formulas pay on average after costs, their mix pays too. (The reverse is false, as an example shows.) Nothing here says that a single
formula earns anything.

Where can the gain of a mix come from, then? [`FormulaicAlphasOutcome.lean`](FormulaicAlphasOutcome.lean) answers this for any number of formulas, any
correlation and any weights that add up to one, fixed or chosen anew each month. The gain is what the average formula earns plus what the weights
*know*, that is, how much more weight the better formulas get. Low correlation is not in that sum. It reduces the risk, but it cannot replace a
missing gain. In our data the average formula earned nothing, equal weights know nothing by definition, and choosing the ten best formulas of the past
year did not show any such knowledge. A hundred formulas that are alike and have our correlation would have 3.1 times the Sharpe ratio of one, but 3.1
times nothing is nothing.

If the true average is zero or below, netting cannot save the mix either: it loses as soon as it trades. And bad luck is not enough to explain the
result. If the average formula were better than measured by twice its standard error, a mix of a hundred that are alike would still not reach the 0.86
that our costs require. In theory mixing also multiplies a loss per unit of risk. Here it hardly did (−0.91 for the mix, −0.85 for a single formula),
since trades were netted.

Some of this rests on things that our data don't show: that the true average is not above zero (our interval goes up to 0.24), that the formulas are
alike, and that 2021 to 2026 tell us what to expect in the future. Our mix is also scaled every day to use the whole capital, while the proofs keep
the scale fixed. And other weights may know more. The author combines formulas "in a sophisticated fashion" (p. 2), and we tried only two simple ways.

## Deviations and limits

- Known before the design: our studies of [reversal](../short-term-reversal) and [momentum](../momentum) in stocks, and reports of one-day reversal in
  coins. We knew no result of these formulas on coins.
- The paper trades US stocks, probably about 2000 of them (p. 7 names that number as an example). We trade 50 futures at a time, until late 2025 all
  on coins. From December 2025 Binance also lists contracts on shares, metals and oil. We treat them like the others, and
  [`years.csv`](results/years.csv) shows 2026 separately.
- The paper does not say how a value becomes a position. We hold the 50 contracts in proportion to the distance of their rank from the middle.
  Otherwise a formula whose values are in dollars would invest everything in the coin with the highest price.
- Number 56 is left out, because it needs the market value of each company. Eighteen formulas subtract the average of an industry. Coins have no
  industries, so we subtract the average of all contracts.
- Four formulas (42, 48, 53 and 54) were traded at the close whose price they use, the others on the next day (p. 4, note 11). We don't make this
  distinction: all orders are filled five minutes after midnight, never at the price that gave the signal. Formulas about the gap between a close and
  the next opening price lose their meaning, because this market never closes.
- Some points of the text can be read in more than one way. We measure volume in dollars, because the formulas compare it with an average in dollars.
  A window of 4.9 days means 4 days, as the paper says, and a division by zero gives no value. For "which day" a maximum occurred, we count the days
  since then, as on the later platform of the same firm ([copy of its manual](https://polars-ta.readthedocs.io/en/latest/wq/time_series/)). Ranks and
  averages *inside* a formula compare all contracts of the day, and constants in dollars, such as the 0.001 in number 101, are kept. Other ways to
  read these points change the average only a little ([table](results/versions.csv)).
- Two things changed after the first design, while the later data were sealed. We report 100 less the correlation instead of the correlation itself,
  so that a larger number supports the paper, and we added the table of the mix.
