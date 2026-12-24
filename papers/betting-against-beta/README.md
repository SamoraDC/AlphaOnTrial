# Does it pay to borrow and buy calm stocks?

Frazzini and Pedersen (2014), [Betting against beta](https://doi.org/10.1016/j.jfineco.2013.10.005), *Journal of Financial Economics* 111(1),
1–25: [open copy of the journal version](https://research-api.cbs.dk/ws/portalfiles/portal/60082899/lasse_heje_pedersen_et_al_betting_against_beta_publishersversion.pdf);
Tables B1 to B9 are in the [authors' version of May 2013](https://pages.stern.nyu.edu/~lpederse/papers/BettingAgainstBeta.pdf). We found no code of
theirs, but we use [the factor that they publish](https://www.aqr.com/Insights/Datasets/Betting-Against-Beta-Equity-Factors-Monthly).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **still positive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1926-01 to 2012-03 | 1930-12 to 2012-03 | 2012-04 to 2026-10 | 2012-04 to 2014-01 | 2014-02 to 2026-10 |
| **Betting against beta, US stocks**, % per month | 0.70 (7.1)\* | 0.68 (3.7)\* | 0.50 (2.9)\* | 1.23 (8.4)\* | 0.39 (2.3)\* |
| … the same after trading costs |  | 0.042 (0.2) | −0.14 (−0.8) | 0.60 (4.1)\* | −0.24 (−1.4) |
| The same, beyond market, size, value and momentum, % per month | 0.55 (5.6)\* | 0.54 (3.4)\* | 0.46 (2.0) |  | 0.38 (1.5) |
| The same outside the US, % per month (data 1987-02 to 2026-10) | 0.64 (4.7)\* | 0.76 (3.1)\* | 0.77 (3.7)\* | 1.12 (4.0)\* | 0.72 (3.2)\* |
| The same in the US with stocks weighted by size, % per month (data 1963-07 to 2026-10) | 0.51 (5.2)\* | 0.34 (2.0) | 0.48 (1.7) | 0.79 (2.5) | 0.44 (1.4) |
| … the same after trading costs |  | 0.22 (1.3) | 0.36 (1.3) | 0.67 (2.2) | 0.32 (1.0) |
| Low-beta stocks leveraged to the risk of the market, minus the market, % per month (data 1963-07 to 2026-10) |  | 0.25 (2.6)\* | 0.23 (1.2) | 0.29 (1.4) | 0.22 (1.0) |
| Loss of the US factor when the TED spread rises by one point, % per month (data 1986-02 to 2021-12) | 1.90 (2.6)\* | 1.88 (1.6) | 6.39 (1.1) |  | 6.30 (1.1) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **74%** of the effect in the sample (95% interval 21% to 193%). The drop is 0.18 (t = 0.71, p = 0.24).
- Half-life, if it decayed exponentially from the end of the sample: 15.6 years (95% interval 2.10 to never).
- What these data can show: an unchanged effect would come out above zero with probability 95%; the smallest effect found with 80% is 0.52. The loss of half of it would show as a drop with probability 37%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 1957-07, from 0.32 to 0.78, p = 0.68 (searched from 1935-10 to 2022-01).

![Betting against beta, US stocks over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, by an agent that surveyed data sources: *Betting against beta, US stocks*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Beta says how much a stock moves when the market moves by one percent. In the textbook model, the CAPM, the expected return rises in
proportion to beta. In the data it hardly rises. This has been known since 1972, and so has a possible reason: many investors
cannot borrow, so they buy wild stocks instead (p. 2). The authors turn it into a trade: buy low-beta stocks with borrowed money until the
position moves as much as the market, and sell high-beta stocks short, scaled down to the same movement. What is left earned 0.70% per
month in the US until March 2012, with a Sharpe ratio (yearly average over volatility) of 0.78, and 0.55% beyond market, size, value and
momentum. It was positive in 18 of 19 other stock markets (Table 5). The [working paper](https://doi.org/10.3386/w16601) is from December 2010.

## Reproduction

The file that came with the paper gives its numbers exactly: 0.70%, t = 7.12, Sharpe ratio 0.78. It ends in March 2012, so the table above
uses the version that the authors' firm keeps updating. Over the same months it earns 0.68% instead of 0.72%, with a correlation of 0.97. Its
t would be 6.3 if the months were independent, as the paper assumes. Good and bad years come in rows, and our t of 3.7 allows for that.

**Abroad the update is another series.** For the same 19 countries and months the average rises from 0.53% to 1.04%. The firm says that it
"reconstructs the full history each time the portfolios are updated". Compare later numbers abroad with our 0.76%, not with the paper's 0.64%.

**Weighted by size, the bet is not clearly above zero even in the sample.** We rebuilt it with equations (15) to (17) of the paper from the ten
portfolios sorted on beta in [Kenneth French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), since July 1963.
It earns 0.34% with stocks weighted by size and 0.55% with equal weights, against 0.88% for the authors, who weight stocks by the rank
of beta and ignore the size of the company. Their version by size earns 0.51%, but half of its money is in companies below the
median; with five groups of size in equal parts we get 0.49%. **Without borrowing there is nothing to earn**: −0.10% here, 0.03% in Table B9.

## After the sample

TODO after opening, with the table `alphas`: what is left of both versions of the bet when more and more known factors are held constant.

## Can it be traded?

The paper does not mention trading costs. Novy-Marx and Velikov ([2022](https://doi.org/10.1016/j.jfineco.2021.05.023), read in the
[version of November 2018](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf)) put them at 0.60% per month from 1968 to 2017, because every
dollar in the factor holds 1.05 dollars of the smallest 1% of the market. That takes nearly everything. The version that can be traded
is the one weighted by size, at 0.08%. In the last ten of those years the costs were 0.26% and 0.05%. We add interest: the factor
borrows 0.70 dollars per dollar invested, and banks paid 0.59 points a year more than the Treasury (Table B6). Fees for borrowing shares are
not included. Patience is needed too: from June 1998 to February 2000 the factor lost 55% while the market gained 37%. TODO after opening

## Who pays

**In the authors' view** it is "investors facing borrowing constraints who take the other side" (p. 21). Individuals, pension funds and mutual
funds want more than the return of the market but cannot borrow, so they buy high-beta stocks and bid up their prices. Mutual funds have
an average beta of 1.08 and individuals of 1.25; buyout funds (0.83) and Berkshire Hathaway (0.91), who can borrow, buy calm stocks (Table 11).

**In the data** we split the version weighted by size. In the sample, calm stocks leveraged to the risk of the market beat it by 0.25% per month
(t = 2.6); wild stocks scaled down to that risk fell short of it by 0.09% (t = 1.1). Most of the gain was missed by people who did not own
calm stocks. When the [TED spread](https://fred.stlouisfed.org/series/TEDRATE), the interest between banks above the Treasury bill, rises by one
point, the factor loses 1.9%, as in the paper. But a few months of crisis decide this number: with an error that allows for it, t is 1.6. TODO after opening

**Why they accept it.** Partly it is a rule: Boguth and Simutin ([2018](https://doi.org/10.1016/j.jfineco.2017.12.002)) cite evidence that mutual
funds often may not borrow and that fewer than 8% do. Partly it is how managers are judged: a mandate to beat an index discourages them from
holding calm stocks (Baker, Bradley and Wurgler, [2011](https://doi.org/10.2469/faj.v67.n1.4)), and funds with much pension money buy more high-beta
stocks (Christoffersen and Simutin, [2017](https://doi.org/10.1093/rfs/hhx022)). *This is evidence from other papers, not from our data.*

**What changed.** TODO after opening

## What Lean proves

[`BettingAgainstBeta.lean`](BettingAgainstBeta.lean) derives Propositions 1 and 2 from what investors choose, for one period and any number of
investors and securities. Everyone holds the best portfolio that his limit on borrowing allows, and together they hold all shares. Then the bet
never loses on average, and it pays exactly when the limit keeps somebody from a portfolio that he would prefer. The third theorem says
who pays. In dollars, the alphas (returns that market risk does not explain) of all investors add up to zero; if betas differ, they are negative for
those whose limit binds more than average and positive for those whose limit binds less. An example shows that the assumptions can hold together.
It does not prove that real investors behave like this: benchmarks or a taste for lottery tickets could flatten the line as well.

## Deviations and limits

- **The factor cannot be checked from outside.** The authors work for the firm that publishes it and rewrites its history, and data on single
  stocks need a licence. Our own versions have correlations of only 0.43 (by size) and 0.52 (equal weights) with it.
- **Profitability and investment explain it**, as Novy-Marx and Velikov say: beyond them, 0.20% per month (t = 1.0) is left in the sample since 1963.
- **Our hedge is rougher.** French's betas come from monthly returns and are renewed once a year; the version by size has a market beta of 0.14.
- **Shorter series.** The update begins in December 1930 instead of April 1929, and the TED spread in January 1986 instead of December 1984; it
  was discontinued in January 2022. Bonds, credit, futures and Propositions 4 and 5 (betas and holdings when borrowing is tight) are not tested.
- **What was known when the design was written.** The test of the main effect is not blind. An AI agent that surveyed data sources had computed the
  later average of the same file, and the author read it: 0.50% per month (t = 2.7) after March 2012, a Sharpe ratio of 0.70 before and after,
  4.8% a year (t = 1.95) from 2014 to October 2026, before costs, and close to nothing without leverage. Novy-Marx and Velikov, whose sample runs to
  2017, find 0.43% (by size) to 0.48% after costs. Our [study of 212 signals](../publication-decay/README.md) lists the bet without leverage after
  2012. The main effect left nothing to choose; the later values of the other effects, as defined here, were not known.
