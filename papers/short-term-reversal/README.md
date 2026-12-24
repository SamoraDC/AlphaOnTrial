# Do last month's losers bounce back?

Jegadeesh (1990), [Evidence of Predictable Behavior of Security Returns](https://doi.org/10.1111/j.1540-6261.1990.tb05110.x),
*Journal of Finance* 45(3), 881–898; the author links a scan of the journal version on [his page](https://sites.google.com/view/njegadeesh/home).
We found no code of his. Portfolios: [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and the replication of [Chen and Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1934-01 to 1987-12 | 1934-01 to 1987-12 |
| **Last month's losers minus winners**, % per month | 1.99 (12.6)\* | 2.38 (7.3)\* |
| The same, bought one trading day later, % per month (data 1963-01 to 1987-12) | 1.08 (5.4)\* | 2.05 (5.7)\* |
| Losers against the average stock, % per month | 0.96 (10.2)\* | 1.10 (5.2)\* |
| Average stock against the winners, % per month | 1.02 (12.0)\* | 1.28 (9.1)\* |
| Losers minus winners, stocks weighted by size, % per month |  | 1.00 (4.0)\* |
| … the same after trading costs |  | −0.65 (−2.6)\* |
| Winners minus losers of the same month a year before, % per month | 0.93 (6.9)\* | 1.12 (8.0)\* |

\* the 95% interval excludes “no effect”.

![Last month's losers minus winners over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Last month's losers minus winners; Losers minus winners, stocks weighted by size*. The later data are still sealed.
<!-- /results -->

## The claim

Each month, buy the tenth of all stocks that fell most in the month before and sell the tenth that rose most. From 1934 to 1987 this earned 1.99% per
month beyond what the market explains. The 2.49% of the abstract belong to a sort on a forecast from 14 past months.

The author also asked whether the profit is real. A closing price is recorded at the bid or at the ask, the prices at which a dealer buys and sells. A
stock that closes the month at the bid looks like a loser and then seems to recover. Without the last day of the month, the profit from 1963 to 1987 fell
from 1.53% to 1.08% (Table VI). After costs of 0.9% per month he kept 13.9% per year and called it "economically significant" (p. 889).

## Reproduction

The numbers are intercepts, as in the paper: what is left, in percent per month, when the return of the average stock is held constant (for the version by
size, the return of the market). Our main effect uses French's portfolios and is a fifth larger than the published one, because it holds other stocks:

<!-- table constructions -->
| Stocks | 1934–1962 % | 1934–1962 t | 1963–1987 % | 1963–1987 t | Sample % | Sample t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Paper |  |  | 1.53 | 7.41 | 1.99 | 12.6 |
| NYSE stocks only | 2.49 | 4.89 | 1.48 | 5.12 | 2.02 | 6.09 |
| All exchanges, tenths cut at NYSE stocks (main effect) | 2.48 | 4.97 | 2.24 | 6.75 | 2.38 | 7.30 |
| All exchanges, tenths of all stocks | 2.49 | 4.89 | 2.74 | 7.00 | 2.62 | 7.58 |
<!-- /table -->

With stocks of the New York Stock Exchange (NYSE) only, we match the paper: 2.02% against 1.99%, and 1.48% against 1.53% since 1963. The article only says
that it uses the monthly file of CRSP (p. 883); the match suggests that most of his stocks were listed in New York. We keep French's portfolios because the
first test of the later data used them. Our t is smaller because we allow for related months.

**One day later.** We leave out the first day after the sort, not the last day before it. This too removes the shared closing price, and it costs a similar
share of the profit: 0.74 points here, 0.45 in the paper. Our 2.05% is almost twice the published 1.08% because these portfolios hold stocks of all
exchanges, for which the full month gives 2.79%. A bounce between bid and ask would be over after the first day, but the second to fifth trading days alone
earn 0.96%. The second finding holds too: among NYSE and AMEX stocks, winners of the same month a year before beat its losers by 1.12% (paper: 0.93%).

## After the sample

TODO after opening

## Can it be traded?

In the sample, already doubtful. The author replaced 91% of the stocks each month and assumed a cost of 0.5% for each exchange of one stock for another.
Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063), read in the [authors'
version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3) find the same turnover but a cost of 1.65% per month (average of 1963 to
2013) for tenths weighted by size. These earned only 1.00% in our sample: a loss of 0.65%, before fees for borrowing shares. The profit is largest where
trading is most expensive: 2.86% per month before costs in the smallest fifth of companies, 0.75% in the largest.
TODO after opening

## Who pays

**In the author's view** nobody is named. He finds that changing risk does not explain the profit and leaves open "market inefficiency" or "systematic
changes in expected stock returns" (p. 897). Five years later Jegadeesh and Titman ([1995](https://doi.org/10.1006/jfin.1995.1006), [open
copy](https://escholarship.org/content/qt8gn9j2cr/qt8gn9j2cr.pdf)) concluded that such profits "are compensation for bearing inventory risk and cannot be
realized by traders transacting at bid and ask prices" (p. 130). The seller in a hurry pays: a dealer buys from him below the true price, because he must
hold it for days.

**In the data** TODO after opening
**Why they accept it.** TODO after opening
**What changed.** TODO after opening

## What Lean proves

[`ShortTermReversal.lean`](ShortTermReversal.lean) describes two months in which every closing price is the true price plus or minus half the spread, as in
Roll's model, which the paper cites. The measured profit then has exactly three parts: a quarter of the squared spread (footnote 21; times 1 − 1/n for n
stocks), the reversal of true prices, and, against the strategy, the differences between expected returns (Section I.A). Without the last day the spread
drops out, so a profit that survives is a reversal of true prices: the author's argument. And if true prices cannot be predicted, a trader who pays the
spread does not gain on average, however large the measured profit is. A market of fair coins shows that the assumptions can hold together.

It does not prove that markets follow this model, in which trades at the bid and at the ask are independent from day to day. Jegadeesh and Titman (1995)
object to just this: a dealer with too many shares keeps his prices low for days. And the strategy of the theorem holds every stock in proportion to its
past return, not only the two extreme tenths.

## Deviations and limits

- **Later data were opened before**, on 2026-12-23 in the old project, under the protocol of commit
  [`875fbf2`](../../legacy/config/research/protocol.toml): the main effect and the version by size, before and after costs. It compared a plain average
  with 2.49%; the article says an intercept of 1.99%.
- **The other effects were chosen after that.** We also knew later averages of the same sort by Chen and Zimmermann, of French's reversal factor and, up to
  2013, of Novy-Marx and Velikov. Those of the two sides, the delayed purchase and the month a year before were not looked at, but [another study
  here](../publication-decay) had published the last one. The idea is older than the article, which cites a thesis of 1987 (footnote 3).
- **Not covered:** the forecast from 14 months, January (twice as much in the paper) and the regressions of Table I. Trades are assumed at the closing
  price that defines the sort. One cost serves all years; it probably overstates the cost of recent ones.
