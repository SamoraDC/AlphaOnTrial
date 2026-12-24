# Do the 101 formulas of a hedge fund still earn money when everybody can read them?

Kakushadze (2016), [101 Formulaic Alphas](https://doi.org/10.1002/wilm.10525), *Wilmott* 2016(84), 72–80, July 2016. We read the third version
on [arXiv](https://arxiv.org/abs/1601.00991) of March 2016; pages below are those of its PDF. The first version was public on 5 January 2016. The
formulas are "also computer code" (p. 1), but the returns behind the tables belong to WorldQuant and are not public.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, days used to write the code |
| --- | ---: | ---: |
|  | 2010-01 to 2013-12 | 2020-01 to 2020-12 |
| **Average Sharpe ratio of the formulas**, a year | 2.27 | −0.48 (−1.6) |
| … the same after trading costs |  | −1.60 (−5.9)\* |
| All formulas in equal parts, % per year |  | −38.1 (−1.9) |
| … the same after trading costs |  | −64.1 (−3.2)\* |
| The ten best of the past year, chosen anew each month, % per year |  |  |
| What two formulas do not share: 100 less their average correlation, % | 84.1 | 91.6 (62.0)\* |
| Change of the average Sharpe ratio from one year to the next, per year |  | −1.66 (−1.0) |

\* the 95% interval excludes “no effect”.

![Average Sharpe ratio of the formulas over time](results/effect.svg)

Data: 46576 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

WorldQuant, a quantitative fund, allowed the author to print 101 formulas that turn daily prices and volumes into a ranking of stocks, 80 of
them in use when he wrote (p. 7). Some sell what has just risen and buy what has just fallen, some do the opposite, many mix the two (p. 4) or need a
relation between price and volume. From 2010 to 2013 the average formula had a Sharpe ratio of 2.27 before costs (yearly return over its
variability, Table 1) and held a stock for about two days. The point of the paper is their number: any two of them have a correlation of only 15.9%, so that a mix
of many weak ones is steadier than each. Only the mix is traded (p. 2).

## Reproduction

The returns of the paper cannot be repeated, so there is nothing to compare for its own years. What we can do is run its formulas elsewhere: on all
futures of Binance that are quoted in USDT, delisted ones included, from January 2020 on. Every day of this market lies after the formulas were in
print. 2020 served to write the code; the test begins in 2021.

Every midnight (UTC) a formula ranks the 50 contracts with the largest traded value of the last 30 days that have traded for at least 60. In 2020 there
were not yet so many: 31 on average since the first positions in March. The portfolio is long the upper and short the lower half and is held for a day;
orders are filled five minutes later. All results count funding, the payment between long and short holders of these futures.

In the development year the formulas did not work: their average Sharpe ratio was −0.48 before costs (t = −1.6). The 58 formulas that sell what has
risen in the last five days had −0.89, the 4 that clearly buy it had 1.01 ([`kinds.csv`](results/kinds.csv)). We did not turn any formula round after seeing this. Two
things are like the paper: a portfolio trades about as fast (0.78 of the capital per day against 0.55), and two formulas have little in
common (their correlation is 8.4% against 15.9%).

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the author's view.** He does not say. He calls most such formulas "faint and ephemeral" (p. 2) and sorts them into bets on a return to the
mean and bets on a trend (p. 4), without a word about who is on the other side.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`FormulaicAlphas.lean`](FormulaicAlphas.lean) proves the argument for mixing, for formulas that are alike. Together, *n* formulas with the correlation ρ
have the Sharpe ratio of one of them times the root of *n*/(1 + (*n* − 1)ρ). So the correlation sets a ceiling: a million formulas do not pass the ratio
of one divided by the root of ρ. With the averages of the paper, 101 formulas would reach 5.5 and a million would stay below 5.7. The mix also saves trades, because what one formula
buys is set off against what another one sells: whenever the formulas pay on average after costs, their mix pays too, and an example shows that the reverse
is false. The saving is per dollar earned, not per dollar of capital. Netted positions are small, and once they are scaled up to use the whole capital the
mix trades more than a formula does: 1.01 of the capital per day against 0.78 in 2020. Real formulas are not alike, and nothing here says that a
single one earns anything.

## Deviations and limits

- **Another market.** The paper has US stocks, probably about 2000 of them (p. 7 names that number as an example); we have the 50 most traded futures of
  Binance, until late 2025 all on coins. From December 2025 Binance also lists contracts on shares, metals and oil. They take part like the others, since leaving them out
  would need a list made by hand; the table by year shows 2026 alone.
- **Before or after the close.** Four formulas (42, 48, 53 and 54) were traded at the close whose price they use, the others on the next day (p. 4, note 11). Coins
  trade day and night, so that both mean the same here: all orders are filled five minutes after midnight, never at the price that made the signal.
  Formulas about the gap between a close and the next open lose their meaning.
- **One formula is left out**, number 56, because it needs market values. Eighteen formulas subtract the average of an industry; coins have none, so we
  subtract the average of all contracts.
- **From a value to a position.** The paper does not say how. We rank the 50 contracts by the value of the formula and hold them in proportion to the
  distance from the middle rank. A formula in dollars, such as the change of a price, would otherwise put everything on the coin with the highest
  price. Ranks and averages *inside* a formula compare all contracts of the day, not only the 50. Constants in dollars, such as the 0.001 in number 101, are kept
  although some coins cost less than that.
- **Readings of the text.** Volume counts dollars, because the formulas compare it with an average in dollars. A window of 4.9 days is 4 days, as
  printed. The relation to something that stands still is zero, and a division by zero has no value. "Which day" a maximum occurred counts the days
  since then, as on the later platform of the same firm ([copy of its manual](https://polars-ta.readthedocs.io/en/latest/wq/time_series/)). [`versions.csv`](results/versions.csv)
  shows the other readings: coins, days counted from the far end, positions in proportion to the value, no neutralised formulas.
- **The formulas belong to WorldQuant.** Our program reads them from the article and holds only the language in which they are written, so nobody
  has copied one by hand. A second program, written by the reviewer without this code, gave the same average for 2020 (−0.48).
- **Changed after the design was first published, with the later data still sealed.** Values that are equal on paper were put in order by rounding errors, which moved
  the Sharpe ratio of single formulas by up to 1.1 and the average from −0.47 to −0.48. The correlation was turned round, so that a larger number agrees
  with the paper. Tables on holding longer, entering later, more and less traded contracts and lower fees were added for the mix.
- **Known when the design was written:** the [reversal](../short-term-reversal) and [momentum](../momentum) studies of stocks here, and that one-day reversal in coins
  is often reported in the literature. No result of any of these formulas on coins was known to us, and none after 2020 was computed.
