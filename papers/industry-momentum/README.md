# How much of the momentum of stocks is momentum of their industries?

Moskowitz and Grinblatt (1999), [Do Industries Explain Momentum?](https://doi.org/10.1111/0022-1082.00146), *Journal of Finance* 54(4), 1249–1290. We
found no legal open copy, only [a summary by AQR](https://www.aqr.com/Insights/Research/Journal-Article/Do-Industries-Explain-Momentum), and no code
of the authors. We use portfolios of Chen and Zimmermann, who publish [their own version](https://github.com/OpenSourceAP/CrossSection) of the signal.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1963-07 to 1995-07 | 1963-07 to 1995-07 |
| **Best three minus worst three industries**, % per month | 0.43 (4.2)\* | 0.30 (1.7) |
| … the same after trading costs |  | 0.11 (0.6) |
| Best three minus middle three industries, % per month | 0.36 (4.4)\* | 0.23 (2.0) |
| Middle three minus worst three industries, % per month | 0.070 (1.0) | 0.067 (0.6) |
| Best minus worst industries of last month, held for a month, % per month | 1.05 (5.6)\* | 1.09 (5.7)\* |
| … the same after trading costs |  | 0.051 (0.3) |
| Part of stock momentum explained by industry momentum, % per month | 0.30 | 0.29 (1.7) |
| Industry momentum not explained by size, value and stock momentum, % per month | 0.20 (2.3)\* | −0.39 (−3.2)\* |

\* the 95% interval excludes “no effect”.

![Best three minus worst three industries over time](results/effect.svg)

Data: 10 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Best three minus worst three industries*. The later data are still sealed.
<!-- /results -->

## The claim

Stocks that rose in the past six months tend to do better in the next six. Does this belong to the companies or to their industries? The authors buy
the three best and sell the three worst of 20 industries and earn 0.43% per month from July 1963 to July 1995, as much as with single stocks (Table
II). Once the return of its industry is taken off each stock, 0.13% is left. If they are right, who follows momentum holds a few bets on industries.

## Reproduction

**The strategy: weaker here.** With the 17 industries of Kenneth French we find 0.30% per month, not clearly above zero. The pattern is that of the
paper: most of it comes from the winners, and one month ranked and held earns much more. The list of industries matters most. With about 15% of them
on each side, as in the paper, the rule earns between 0.20% (10 industries) and 0.65% (49 industries, t = 3.4). The returns of the paper's 20 groups
are not public. We keep the 17, which the old project had fixed, although 30 industries (0.53%) come closer.

**The precision: perhaps overstated in the paper.** A mean and its t-statistic give away how much the monthly results varied. Ranked on six months and
held for one, the standard deviation is 4.08% in the paper and 3.84% here. Held for six it is 1.98% in the paper but 3.10% here, because six
overlapping rankings are nearly the same portfolio. It is 1.72% if each ranking is averaged over its own six months, but then ordinary t-statistics
are too large. *This is a guess*: the authors write that they avoided it (p. 1258), and for twelve months their 1.56% lies between our two counts,
2.69% and 1.10%.

**The split: one half confirmed, the other not.** Returns of single stocks are not public, so we use regressions. First, the profit of all stocks
sorted into fifths by past return on our industry strategy: 0.29% is explained, against 0.30% in the paper. But these fifths earn 0.80%, not 0.43%, so
0.51% is left and not 0.13%. Second, the industry strategy on the market, size, value and momentum factors of French: nothing is left, −0.39%. The
paper has 0.20% (1973 to 1995) after comparing each stock with stocks of similar size, value and past return.

<!-- table split: Portfolios, Months, Stock momentum %, Explained %, Share explained, Left %, t of what is left, Not explained by stocks %, t of that -->
| Portfolios | Months | Stock momentum % | Explained % | Share explained | Left % | t of what is left | Not explained by stocks % | t of that |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| our strategy, held six months | In the sample | 0.80 | 0.29 | 36.3 | 0.51 | 2.44 | −0.071 | −0.59 |
| fifths by size, monthly | In the sample | 0.80 | 0.063 | 7.85 | 0.74 | 3.56 | −0.33 | −2.07 |
| fifths, equal weights, monthly | In the sample | 0.64 | 0.25 | 39.1 | 0.39 | 1.90 | 0.12 | 0.87 |
| held six months, equal weights | In the sample | 0.54 | 0.32 | 59.9 | 0.22 | 0.96 | 0.11 | 0.95 |
<!-- /table -->

The first row uses our strategy, the others two public sorts, by a stock's own past return and by that of its industry; the last columns compare with
the sort of stocks alone. The second row is no evidence against the paper: these sorts skip a month and are held for one, and there the paper too
finds only 0.08% (t = 0.41) for industries, and −0.20% (t = −1.08) after adjusting (Table III, Panel B). Elsewhere industries explain 36% to 60%,
against 70% in the paper.

## After the sample

TODO after opening

## Can it be traded?

The cost is 0.34% of every dollar bought or sold, from the 1.22% per month that Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063),
Table 3) find for a strategy that replaces 90.1% of both sides every month. It leaves out fees for borrowing shares and the price impact of large
orders. The authors put the break-even cost at about 0.75% (p. 1272). In the sample 0.11% (t = 0.6) is left of the six-month rule, and 0.051% of the
one-month rule, which trades more than five times as much. TODO after opening

## Who pays

**In the authors' view** nobody is named; they offer conjectures. One is fashion: "investors may simply herd toward (away from) these hot (cold)
industries and sectors, causing price pressure that could create return persistence" (p. 1287). Others are investors who change their mind too slowly
about changing industries, and news that travels from leading to smaller companies. Or the risk of an industry really changes, and then nobody pays.

**In the data**, **why they accept it**, **what changed**: TODO after opening

## What Lean proves

[`IndustryMomentum.lean`](IndustryMomentum.lean) follows equations (4) to (6) with one factor, for a strategy that holds each stock in proportion to
its past return minus the average, not for our fifths. First, its profit is in every month exactly the sum of two: industry momentum, and a strategy
that compares stocks only inside an industry. Second, whatever happens to a whole industry cancels in that second part. Its expected profit comes from
expected returns that differ inside industries, from sensitivities to the market that differ there while the market repeats itself, and from company
news that prices absorb slowly. Third, without the first two, all of momentum is momentum of industries exactly when company news is not absorbed
slowly on average. Like the paper, it assumes that news of one company says nothing about the later return of another. This is a model, not evidence.

## Deviations and limits

- **Similar, not the same.** 17 industries instead of 20, and regressions with fixed slopes where the paper takes the return of the industry, or of
  similar stocks, off each stock. The public sorts use five monthly returns, skip the latest and group companies by two digits of their industry code.
- **The split was changed by the second reader**, before its later data were opened but after its results in the sample were seen. It was the second
  row of the table, but the paper's 0.30% and 0.20% belong to six months of holding without a gap.
- **Later data were known.** The old project tested the main effect with the same cost on 2026-12-23, under the protocol of commit
  [`875fbf2`](../../legacy/config/research/protocol.toml), also for the years before the sample. The rest was chosen after that. [Publication
  decay](../publication-decay/README.md) had opened both public sorts, and [Momentum](../momentum/README.md) similar portfolios. Novy-Marx and Velikov
  report the one-month rule until 2013: 0.93% before and −0.29% after costs. Our notes quote George and Hwang
  ([2004](https://doi.org/10.1111/j.1540-6261.2004.00695.x), not opened): 0.45% (t = 3.43) for a related rule, 1963 to 2001.
- **Neighbours.** [Momentum](../momentum/README.md) ranks single stocks on a year, [short-term reversal](../short-term-reversal/README.md) on a month.
