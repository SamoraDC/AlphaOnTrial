# Do the losers of many years come back?

De Bondt and Thaler (1985), [Does the Stock Market Overreact?](https://doi.org/10.1111/j.1540-6261.1985.tb05004.x), *Journal of Finance* 40(3), 793–805, read in full
in a scan of the journal version on a [course page of Tulane University](https://breesefine7110.tulane.edu/wp-content/uploads/sites/16/2015/10/Debondt-and-Thaler.pdf).
We found no code of the authors. Portfolios: [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and the replication of [Chen and
Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1933-01 to 1980-12 | 1933-01 to 1980-12 |
| **Long-term losers minus winners**, % per month | 0.68 (2.2)\* | 1.36 (3.1)\* |
| Losers against the average stock in January, % per January | 5.60 (3.1)\* | 6.79 (3.8)\* |
| Losers minus winners, February to December, % per month | 0.12 | 0.59 (1.5) |
| Losers against the average stock, % per month | 0.54 | 0.86 (3.1)\* |
| Average stock against the winners, % per month | 0.14 | 0.50 (2.4)\* |
| Losers minus winners, stocks weighted by size, % per month |  | 0.72 (1.8) |
| … the same after trading costs |  | 0.41 (1.0) |

\* the 95% interval excludes “no effect”.

![Long-term losers minus winners over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Long-term losers minus winners; Losers minus winners, stocks weighted by size*. The later data are still sealed.
<!-- /results -->

## The claim

Every three years from December 1932 to December 1977, rank the stocks of the New York Stock Exchange (NYSE) by their return over the past three years. Buy the 35 worst,
sell the 35 best and wait. After 36 months the losers were 19.6% ahead of the average stock and the winners about 5.0% behind, a gap of 24.6% (t = 2.20, p. 799), most
of it earned in January. To the authors' knowledge it was the first use of a principle of behaviour to predict a new market anomaly (p. 795). Over one month the same bet
is a [study of its own](../short-term-reversal); over one year the sign turns around and it becomes [momentum](../momentum).

## Reproduction

The paper adds up 36 monthly returns. We take the average per month, so 24.6% becomes 0.68%, and no two observations overlap. The main effect earns 1.36%, twice as much,
so the verdict is only *partly*. It has the right sign and is clearly above zero, but it is another sort. Sorts closer to the paper's give its size:

<!-- table constructions -->
| Sort | Sample % | Sample t | Sample, January % | Sample, other months % |
| --- | ---: | ---: | ---: | ---: |
| Paper: NYSE, 3 years, 35 stocks | 0.68 | 2.20 | 6.90 | 0.12 |
| NYSE stocks only, 3 years, fifths | 0.56 | 1.77 | 5.96 | 0.074 |
| All exchanges, 3 years, fifths | 0.69 | 2.17 | 6.52 | 0.16 |
| … only shares above 5 dollars | 0.31 | 1.52 | 3.57 | 0.017 |
| All exchanges, 3 years, tenths | 0.93 | 2.36 | 8.60 | 0.23 |
| All exchanges, 5 years, tenths (main effect) | 1.36 | 3.05 | 9.78 | 0.59 |
| … weighted by size | 0.72 | 1.79 | 6.41 | 0.20 |
<!-- /table -->

*% per month. "3 years" ranks the returns of months 36 to 13 before the holding month, "5 years" those of months 60 to 13.*

With three years and fifths, all stocks and NYSE stocks come close to the paper, in January and in the other months. Tenths are more extreme and earn more, 0.93% against
0.69%, as the paper predicts. The rest, up to 1.36%, comes with five years instead of three and with another builder of the portfolios; we cannot separate the two. The
paper's own five-year sorts did not earn more after 36 months (23.0%, Table I). We keep the five-year sort because the first test of the later data used it.

**January and the two sides.** Three Januaries bring 20.7 of the paper's 24.6 points. Ours bring 9.78% each; the other months earn 0.59% each, not clearly above zero
(t = 1.5). Losers beat the average stock by 0.86% per month and winners trail it by 0.50%. The losers' side is larger, as in the paper, but the winners count for more here.
Losers earn 6.79% beyond the average stock in January and seem to fall behind it just before, by 0.59% per month from October to December (t = −1.4,
[table](results/seasons.csv)), as if people sold them for tax reasons. The authors saw the same and doubted that it is enough (p. 803–804). Their own arithmetic on our
portfolios gives a gap of 48.9% after 36 months, above zero in 13 of 16 periods ([table](results/paper_test.csv)).

**What qualifies this, inside the sample.** The bet needs small and cheap shares. Without those below five dollars the three-year sort falls from 0.69% to 0.31%. In the
largest fifth of companies the bet shows nothing (0.11%, t = 0.5), in the smallest it earns 1.10% ([table](results/sizes.csv)); the authors argue against such a
"small-firm phenomenon" (p. 799). Weighted by size, nothing is left once the [size and value factors](../value-and-size) are held constant (0.012%,
[table](results/factors.csv)): the bet then does what a bet on small and cheap companies does. With equal weights 0.41% is left (t = 1.7), not clearly above zero.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** those who misjudge news pay: "most people tend to 'overreact' to unexpected and dramatic news events" (p. 793). They sell losers too cheaply and
pay too much for winners. That some rational traders exist is not enough to make prices rational; the proof is in another paper (p. 795). Risk does not explain it in their
data, since winners had the higher market beta, 1.369 against 1.026 (p. 801). For the Januaries they have no "adequate explanation" (p. 804).

**In the data**, **Why they accept it.** and **What changed.** TODO after opening

## What Lean proves

[`LongTermReversal.lean`](LongTermReversal.lean) turns the paper's two hypotheses (p. 795) into a model: before the sort, prices move by more than the news is worth; after
it, a share of the error is corrected. Any rule that uses only the past then has an expected profit of exactly two parts: the premium for risk of the stocks it holds, and
a fixed share of the gap that had opened between winners and losers. That share is zero if nobody overreacts. So if losers carry no higher premium for risk, a profit means
overreaction, which is the inference of the paper; the condition shows where it can fail. And if people overreact, of two choices with the same premium for risk the one with
the wider past gap earns more. A fair coin meets all assumptions. Not proved: that people overreact, that losers are as safe as winners, or that the correction should
wait for January. The model has no seasons.

## Deviations and limits

- **The strategy is similar, not identical**: five years of returns without the last, tenths of all exchanges, sorted anew each month. The paper ranks three years, leaves none
  out, and holds 35 stocks a side for three years, chosen among NYSE stocks with 85 months of returns. Its average stock covers all listed stocks, ours those in the sort.
- **Later data were opened before**, on 2026-12-23 in the old project, under the protocol of commit [`875fbf2`](../../legacy/config/research/protocol.toml): the main effect
  and the version by size with its cost. We knew these numbers, and those of a three-year sort in [another study here](../publication-decay/SIGNALS.md), when we wrote this design.
- **The other effects were chosen after that.** They describe who earns and when; they are not tests made in advance.
- **The authors saw 1981 and 1982**: only the three-year sort stops in 1980. The others, also the five-year sort that is closer to ours, run to the end of 1982 (Table I,
  Figure 3). The first two later years are not quite new.
- **The cost is an assumption**, as we found none published for this sort: that of momentum, 0.65% ([Novy-Marx and Velikov 2016](https://doi.org/10.1093/rfs/hhv063), [authors'
  version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3), scaled to the turnover of a slower sort, 0.31%. The spreads of [Chen and Velikov
  (2023)](https://doi.org/10.1017/S0022109022000874) give 0.15% for a three-year sort in our sample ([table](results/costs.csv)). Borrowing fees are not included.
