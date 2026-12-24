# Do the 101 formulas of a hedge fund still earn money when everybody can read them?

Kakushadze (2016), [101 Formulaic Alphas](https://doi.org/10.1002/wilm.10525), *Wilmott* 2016(84), 72–80. We read the third version on
[arXiv](https://arxiv.org/abs/1601.00991) of March 2016; pages below are those of its PDF. The formulas are "also computer code" (p. 1), but the
returns behind the tables belong to WorldQuant and are not public.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, days used to write the code |
| --- | ---: | ---: |
|  | 2010-01 to 2013-12 | 2020-01 to 2020-12 |
| **Average Sharpe ratio of the formulas**, a year | 2.27 | −0.47 (−1.6) |
| … the same after trading costs |  | −1.58 (−6.0)\* |
| All formulas in equal parts, % per year |  | −35.7 (−1.8) |
| … the same after trading costs |  | −61.8 (−3.1)\* |
| The ten best of the past year, chosen anew each month, % per year |  |  |
| Average correlation of two formulas, % | 15.9 | 8.35 (5.6)\* |
| Change of the average Sharpe ratio from one year to the next, per year |  | −1.66 (−1.0) |

\* the 95% interval excludes “no effect”.

![Average Sharpe ratio of the formulas over time](results/effect.svg)

Data: 46576 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

WorldQuant, a quantitative fund, allowed the author to print 101 formulas that turn daily prices and volumes into a ranking of stocks, 80 of
them in use when he wrote (p. 7). Most sell what has just risen and buy what has just fallen, some do the opposite, many need a relation
between price and volume. From 2010 to 2013 the average formula had a Sharpe ratio of 2.27 before costs (yearly return over its variability,
Table 1) and held a stock for about two days. The point of the paper is their number: any two of them have a correlation of only 15.9%, so that a mix
of many weak ones is steadier than each. Only the mix is traded (p. 2).

## Reproduction

The returns of the paper cannot be repeated, so there is nothing to compare for its own years. What we can do is run its formulas elsewhere: on all futures of
Binance that are quoted in USDT, delisted ones included, from January 2020 on. Every day of this market lies after the formulas were in print. 2020 served to write the
code; the test begins in 2021.

Every midnight (UTC) a formula ranks the 50 contracts with the largest traded value of the last 30 days. Its portfolio is long the upper and short the lower half,
and is held for a day; orders are filled five minutes later. The result counts funding, the payment between long and short holders of these futures.

In the development year the formulas did not work: their average Sharpe ratio was −0.47 before costs (t = −1.6). Coins that had risen kept rising in 2020, and more than half
of the formulas sell what has just risen. We did not turn any formula round after seeing this. Two things are like the paper: each portfolio trades about as fast (0.77 of the
capital per day against 0.55), and any two of them have little in common (correlation 8% against 15.9%).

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
of one divided by the root of ρ. With the averages of the paper, 101 formulas would reach 5.5 and a million would stay below 5.7. The mix also trades less than its
parts do on average, because what one formula buys is set off against what another one sells; so it can pay when the average formula does not.
Last, the condition for a profit: what a portfolio earns per dollar traded must exceed the cost of trading a dollar. Real formulas are not alike, and nothing here says
that a single one earns anything.

## Deviations and limits

- **Another market.** The paper has US stocks, probably about 2000 of them; we have the 50 most traded futures on coins. They trade day and night, so there
  is no gap between a close and the next open, and the difference between formulas made for the close and for the next morning (p. 4) disappears. A formula
  that worked in stocks may fail here for that reason alone, and the other way round.
- **One formula is left out**, number 56, because it needs market values. Eighteen formulas subtract the average of an industry; coins have none, so we
  subtract the average of all contracts. A table shows the result without them.
- **From a value to a position.** The paper does not say how. We rank the 50 contracts by the value of the formula and hold them in proportion to the distance
  from the middle rank. A formula in dollars, such as the change of a price, would otherwise put everything on the coin with the highest price. A
  table shows positions in proportion to the value itself.
- **Readings of the text.** Volume counts dollars, because the formulas compare it with an average in dollars and a number of coins means nothing across
  coins. A window of 4.9 days is 4 days, as printed. The relation to something that stands still is zero. "Which day" a maximum occurred counts the days since then, as
  on the later platform of the same firm ([copy of its manual](https://polars-ta.readthedocs.io/en/latest/wq/time_series/)); a table shows the opposite reading.
- **The formulas belong to WorldQuant.** Our program reads them from the article on arXiv and holds only the language in which they are written, so nobody has
  copied one by hand and a mistake in a single formula is unlikely. The parser and every operator are tested on small examples.
- **Known when the design was written:** the [reversal](../short-term-reversal) and [momentum](../momentum) studies of stocks here, and that one-day reversal in coins
  is often reported in the literature. No result of any of these formulas on coins was known to us, and none after 2020 was computed.
