# Do the 101 formulas of a hedge fund still earn money when everybody can read them?

Kakushadze (2016), [101 Formulaic Alphas](https://doi.org/10.1002/wilm.10525), *Wilmott* 2016(84), 72–80, July 2016. We read the third version on [arXiv](https://arxiv.org/abs/1601.00991) of March 2016; pages below are those of
its PDF. The first version was public on 5 January 2016. The formulas are "also computer code" (p. 1), but the returns behind the tables belong to WorldQuant and are not public.

> **Resumo.** O artigo publicou 101 fórmulas de um fundo que, em ações dos Estados Unidos, tinham em média um índice de Sharpe (ganho por unidade de risco) de 2,27 ao ano, antes de custos. Os dados do fundo são secretos, então não
> dá para refazer a conta; testamos as fórmulas em outro mercado, os 50 futuros mais negociados da Binance. De 2021 a 2026 a fórmula média não rendeu nada nem antes dos custos, e a mistura de todas perdeu 26,2% ao ano depois
> deles: não dá para operar. Misturar muitas fórmulas divide o risco, mas não cria um ganho que não existe. Não vimos ninguém pagando a quem segue as fórmulas; quem paga é o próprio seguidor, em taxas e na diferença entre o preço
> de compra e o de venda, porque gira quase o capital inteiro todo dia.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **absent** | **no** |

| Estimate (t) | Published | Ours, days used to write the code | Ours, all other days |
| --- | ---: | ---: | ---: |
|  | 2010-01 to 2013-12 | 2020-01 to 2020-12 | 2021-01 to 2026-12 |
| **Average Sharpe ratio of the formulas**, a year | 2.27 | −0.48 (−1.6) | −0.0026 (−0.0) |
| … the same after trading costs |  | −1.60 (−5.9)\* | −0.85 (−6.8)\* |
| All formulas in equal parts, % per year |  | −38.1 (−1.9) | −1.52 (−0.1) |
| … the same after trading costs |  | −64.1 (−3.2)\* | −26.2 (−2.4)\* |
| The ten best of the past year, chosen anew each month, % per year |  |  | −9.02 (−0.8) |
| … the same after trading costs |  |  | −28.0 (−2.5)\* |
| What two formulas do not share: 100 less their average correlation, % | 84.1 | 91.6 (62.0)\* | 90.6 (102.3)\* |
| Change of the average Sharpe ratio from one year to the next, per year |  | −1.66 (−1.0) | −0.0010 (−0.0) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 0% (95% interval −11% to 11%). Another market or period is used, so a difference may come from the market and not from time.

![Average Sharpe ratio of the formulas over time](results/effect.svg)

Data: 46576 public files, addresses and hashes in `results/results.json`. The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

WorldQuant, a quantitative fund, allowed the author to print 101 formulas that turn daily prices and volumes into a ranking of stocks, 80 of them in use at the time (p. 7). Some sell what has just risen and buy what has just
fallen, some do the opposite, many mix the two (p. 4) or need a relation between price and volume. From 2010 to 2013 the average formula had a Sharpe ratio of 2.27 before costs (yearly return over its variability, Table 1) and
held a stock for about two days. The point of the paper is their number: any two of them have a correlation of only 15.9%, so that a mix of many weak ones is steadier than each. Only the mix is traded (p. 2).

## Reproduction

The returns of the paper cannot be repeated. So we run its formulas elsewhere: on all futures of Binance that are quoted in USDT, delisted ones included, from January 2020 on. Every day of this market lies after the formulas were
in print. 2020 served to write the code; the test begins in 2021. Every midnight (UTC) a formula ranks the 50 contracts with the largest traded value of the last 30 days that have traded for at least 60; in 2020 there were only 31
on average. The portfolio is long the upper and short the lower half and is held for a day; orders are filled five minutes later. All results count funding, the payment between long and short holders of these futures.

In 2020 the formulas did not work: their average Sharpe ratio was −0.48 before costs (t = −1.6). The 58 formulas that sell what has risen in the last five days had −0.89, the 4 that clearly buy it had 1.01 (the tables of 2020 are
in commit `6f71ab7`). No formula was turned round after this. As in the paper, a portfolio traded fast (0.78 of the capital per day against 0.55) and two formulas had little in common (a correlation of 8.4% against 15.9%).

## After the sample

**No gain, even before costs.** From 2021 to 2026 the average formula had a Sharpe ratio of −0.003 a year (t = 0.0, interval −0.24 to 0.24). The verdict is *absent* and not *inconclusive*, because even the upper end is below half
of the published 2.27. A small gain is not ruled out. After costs it was −0.85 (t = −6.8). There is no split at publication, because all our days come after it. We saw no fading either: the ratio changed by −0.001 from one year to
the next, though the interval, −0.20 to 0.19, leaves room for a slow change. In the figure no quarter is clearly above zero. The gain was not lost here; it was never seen here.

**No way to pick the good ones.** Of the 100 formulas 49 were above zero before costs and 5 after them. The best of these, number 36, had 0.15, and one worthless formula in three looks as good (p = 0.32;
[table](results/formulas.csv)). A good year said nothing about the next: the rank correlation of two years lay between −0.14 and 0.10, where 1 would be the same order and 0 none ([table](results/years.csv)). Whoever took the ten
best of the past year, chosen anew each month, lost 28.0% a year after costs (t = −2.5), and lost in every year from 2022 on. Before costs it was −9.0%, which may be chance (t = −0.8). What the paper says about the formulas
together did hold: two of them share little, 9.4% against 15.9%.

## Can it be traded?

**No. The first reason is the size of the effect, the second the costs.** All formulas in equal parts, the version to trade, lost 26.2% a year after costs (t = −2.4, interval −47.9% to −4.5%). Before costs they earned −1.5%
(interval −23% to 20%), and the costs took 24.7%. So even the upper end would not have paid. The mix buys and sells 0.93 of its capital a day, and we charge about 7 cents for 100 dollars traded.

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

*2021 to 2026; % per year of a capital that is kept constant, and Sharpe ratios.* Entering an hour later is no worse, so between five minutes and an hour speed is not the problem; the first five minutes we did not measure. Holding
for longer saves costs, and with 20 days the mix comes out at zero: a smaller loss, not a gain. The less traded half of the contracts earned 21.4% before costs, but a ratio of 0.56 over six years is still within chance (t about
1.4), and costs took all of it.

Could it have paid? The mix swings by about 29% a year, so its costs asked for a Sharpe ratio of 0.86; it had −0.05. The published 2.27 would have been plenty. In the paper's own market a formula earned 6.0% a year and traded 0.55
of the capital per day on average (Table 1), about 4.4 cents per 100 dollars traded. That is less than our 7 cents: something for a fund that trades cheaply. Our costs are the fee of a regular client on the day
([sources](../../catalogue/fees.csv)), one price step and one basis point (0.01%). Selling a future short needs no borrowed coin. The costs fit orders of some thousand dollars; how much more the strategy could take we did not
measure.

## Who pays

**In the author's view.** The paper does not say. It calls most such formulas "faint and ephemeral" (p. 2) and sorts them into bets on a return to the mean and bets on a trend (p. 4), without a word about who is on the other side.

**In the data** (*evidence*) nobody was seen to pay the formulas, and the follower pays. For the 58 that sell what rose, the bought side earned 7.3% a year, the sold side lost 5.9%, and funding took another 3.2%
([table](results/kinds.csv)). The 24.7% of costs go to the exchange and to those who quote the prices; with the lowest fee they would be 9.8 points less. The fee is public, the rest is an estimate on the safe side. The three
formulas that clearly buy what rose had a ratio of 0.20 before costs, the 58 that sell it −0.07. That gap may be chance, but it points the same way as our study of [151 strategies](../trading-strategies-151) on the same contracts,
where only momentum stands out.

**Why a loser would accept it.** In stocks this was probably someone in a hurry, for whom waiting costs more than a bad price. *Evidence of others:* a daily bet on a return to the mean earned 3.57% a day in the smallest tenth of US
stocks in 1995 and 0.04% in the largest, before costs; by 2007 the smallest tenth gave 0.57% ([Khandani and Lo](http://web.mit.edu/Alo/www/Papers/august07.pdf), pp. 12 and 13). Nagel ([2012](https://doi.org/10.1093/rfs/hhs066),
abstract) reads such returns as pay for supplying liquidity, that is, for standing ready when others must trade. *That such a loser also paid the paper's formulas is our hypothesis;* the paper shows no returns by side or by size.

The loser may be missing here because we trade where buyers are plenty. Among more than 3600 coins yesterday's losers beat yesterday's winners, but among the few largest it was the reverse ([Zaremba and others
2021](https://doi.org/10.1016/j.irfa.2021.101908), abstract); [Bianchi and others (2022)](https://doi.org/10.1016/j.jbankfin.2022.106547) find this pay mostly in pairs with little trading ([working
paper](https://www.riksbank.se/globalassets/media/rapporter/working-papers/2022/no.-413-trading-volume-and-liquidity-provision-in-cryptocurreny-markets.pdf), abstract). Our two halves point that way, 21.4% for the less traded
against −19.1% for the more traded, as they did in 2020. *Still a hypothesis:* neither half is clearly different from zero, and we did not test the difference.

**What changed.** Four things can lie between the paper and us, and our numbers can rule on only one of them.
- *Costs and rules (evidence)* are not why the gain is missing, since it is missing before costs. They set the size of the loss. The fee rose from 0.04% to 0.05% between May 2023 and May 2024 ([sources](../../catalogue/fees.csv)).
- *Luck and choice (hypothesis):* all 101 formulas did well in 2010–2013, the worst with 1.24 (Table 1). The author says that they were picked mainly for being simple (p. 2, note 5), but a list without a failure looks chosen by
  success too, which alone makes such numbers too high.
- *Readers (hypothesis):* everybody could copy the formulas from [5 January 2016](https://arxiv.org/abs/1601.00991). We have no day before that and cannot see what readers took away, only that no further fall shows since 2021.
- *Another market, other losers (hypothesis):* no opening and close, no industries, other clients. Market and years changed together, and we cannot tell them apart.

## What Lean proves

[`FormulaicAlphas.lean`](FormulaicAlphas.lean) proves the argument for mixing, for formulas that are alike. Together, *n* formulas with the correlation ρ have the Sharpe ratio of one of them times the root of *n*/(1 + (*n* − 1)ρ).
So the correlation sets a ceiling: with the averages of the paper, 101 formulas would reach 5.5 and a million would stay below 5.7. The mix also saves trades, because what one formula buys is set off against what another one
sells: whenever the formulas pay on average after costs, their mix pays too, and an example shows that the reverse is false. Nothing here says that a single formula earns anything.

**What went wrong.** [`FormulaicAlphasOutcome.lean`](FormulaicAlphasOutcome.lean) says where the gain of a mix can come from. For any number of formulas, any weights that add up to one, fixed or chosen anew each month, and any
correlation, it is what the average formula earns plus what the weights know, that is, how much more weight the better formulas get. Low correlation is not in that sum: it divides the risk and not the lack of a gain. Here the
average formula was measured at nothing, equal parts know nothing, and the ten best of the past year did not show that they knew. A hundred alike formulas with our correlation would have 3.1 times the ratio of one, but 3.1 times
nothing is nothing. If the true average is zero or below, setting off trades cannot save the mix: it loses as soon as it trades. Nor is bad luck enough: were the average formula better than measured by twice its error, such a mix
would still miss the 0.86 that our costs ask for. In theory mixing also multiplies a loss per unit of risk; here it hardly did (−0.91 against −0.85 for a formula), since trades were set off. *Not shown by the data:* that the true
average is not above zero (our interval goes to 0.24), that formulas are alike, and that 2021 to 2026 tell what to expect. Our mix is also scaled anew each day to the whole capital; the proofs keep the scale fixed. Other weights
may know more: the author combines formulas "in a sophisticated fashion" (p. 2), we tried two simple ways.

## Deviations and limits

- **What could overturn this.** A test on US stocks with the failed ones included (we know of no free file that has them); better weights; less traded coins with orders that wait. And the number of names: a bet spread over 2000
  stocks swings less than one over 50. If they moved independently, the same skill would give a ratio 6.3 times smaller here, 0.36 instead of 2.27, not far above our interval. So the published *size* is ruled out, a weaker skill
  is not.
- **Another market.** The paper has US stocks, probably about 2000 of them (p. 7 names that number as an example); we have futures, until late 2025 all on coins. From December 2025 Binance also lists contracts on shares, metals
  and oil. They take part like the others; [`years.csv`](results/years.csv) shows 2026 alone.
- **Before or after the close.** Four formulas (42, 48, 53 and 54) were traded at the close whose price they use, the others on the next day (p. 4, note 11). Here both mean the same: all orders are filled five minutes after
  midnight, never at the price that made the signal. Formulas about the gap between a close and the next open lose their meaning.
- **Changed formulas and positions.** Number 56 is left out, because it needs market values. Eighteen formulas subtract the average of an industry; coins have none, so we subtract the average of all contracts. The paper does not
  say how a value becomes a position. We hold the 50 contracts in proportion to the distance of their rank from the middle; otherwise a formula in dollars would put everything on the coin with the highest price. Ranks and averages
  *inside* a formula compare all contracts of the day. Constants in dollars, such as the 0.001 in number 101, are kept.
- **Readings of the text.** Volume counts dollars, because the formulas compare it with an average in dollars. A window of 4.9 days is 4 days, as printed. A division by zero has no value. "Which day" a maximum occurred counts the
  days since then, as on the later platform of the same firm ([copy of its manual](https://polars-ta.readthedocs.io/en/latest/wq/time_series/)). Other readings change the average little ([table](results/versions.csv)).
- **Checked and changed while the later data were sealed.** The program reads the formulas from the article, so nobody has copied one by hand. A second program, written by the reviewer without this code, gave the same average for
  2020 (−0.48). Values that are equal on paper were put in order by rounding errors, which moved the average for 2020 from −0.47 to −0.48. The correlation was turned round, so that a larger number agrees with the paper. The table
  of the mix was added after the design was first published. After the opening a third program, by another reader, gave the same average for 2021 to 2026 from the five-minute candles: zero to two decimals.
- **Known when the design was written:** the [reversal](../short-term-reversal) and [momentum](../momentum) studies of stocks here, and reports of one-day reversal in coins. No result of these formulas on coins was known.
