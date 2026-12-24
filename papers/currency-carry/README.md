# Do high interest rates pay for the risk of a currency?

Lustig, Roussanov and Verdelhan (2011), [Common Risk Factors in Currency Markets](https://doi.org/10.1093/rfs/hhr068),
*Review of Financial Studies* 24(11), 3731–3777. All published numbers and pages are those of the accepted manuscript of May 2011
in the [archive of the University of Pennsylvania](https://repository.upenn.edu/handle/20.500.14332/34438); we found no licensed copy
of the typeset article. The authors publish [their data](https://web.mit.edu/adrienv/www/Data.html), but no code that we found.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1983-11 to 2009-12 | 1983-11 to 2009-12 |  | 2010-01 to 2021-05 | 2010-01 to 2011-11 | 2011-12 to 2021-05 |
| **High-rate minus low-rate currencies, after bid-ask spreads**, % per year | 5.08 (2.9)\* | 5.00 (2.9)\* |  | 0.34 (0.2) | −3.68 (−0.7) | 1.15 (0.5) |
| … the same after trading costs |  | 5.00 (2.9)\* |  | 0.34 (0.2) | −3.68 (−0.7) | 1.15 (0.5) |
| High-rate currencies against the dollar, before costs, % per year | 6.20 (3.3)\* | 7.13 (3.1)\* |  | 0.86 (0.5) | 1.87 (0.2) | 0.66 (0.3) |
| The dollar against low-rate currencies, before costs, % per year | 2.33 (1.4) | 1.87 (0.8) |  | 1.10 (0.5) | −3.79 (−0.8) | 2.09 (1.0) |
| Part of the interest gap that exchange rates did not take back, % of the gap (data 1983-12 to 2020-04) | 71.2 | 70.8 (4.7)\* |  | 18.5 (0.5) | −44.0 (−0.4) | 30.4 (0.8) |
| Loss of the spread when stock market volatility rises, % per month and unit of log volatility | 1.18 | 0.85 (1.9) |  | 1.74 (2.2) | 0.098 (0.1) | 2.02 (2.1) |
| Developed currencies ranked on central bank rates, % per year (data 1973-04 to 2026-11) | 5.88 (3.1)\* | 4.73 (2.3)\* | 1.59 (0.6) | 2.58 (2.2)\* | −0.97 (−0.3) | 3.03 (2.5)\* |
| … the same after trading costs |  | 1.93 (0.9) | −2.31 (−0.9) | 1.28 (1.1) | −3.13 (−0.9) | 1.85 (1.6) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **7%** of the effect in the sample (95% interval −120% to 153%). The drop is 4.66 (t = 1.79, p = 0.043).
- Half-life, if it decayed exponentially from the end of the sample: 0.54 years (95% interval 0 to never).
- What these data can show: an unchanged effect would come out above zero with probability 64%; the smallest effect found with 80% is 6.05. The loss of half of it would show as a drop with probability 24%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 2007-07, from 5.81 to −0.20, p = 0.45 (searched from 1987-09 to 2017-08).

![High-rate minus low-rate currencies, after bid-ask spreads over time](results/effect.svg)

Data: 6 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, in a rough check while papers were being chosen, with months up to 2021-05: *High-rate minus low-rate currencies, after bid-ask spreads*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A textbook rule, *uncovered interest parity*, says that a currency that pays 5% more interest should lose 5% a year. The authors
rank up to 35 currencies every month by their interest gap to the dollar, form six groups, lend in the one with the highest rates
and borrow in the one with the lowest: the *carry trade*. They use one-month forwards, whose price contains the gap.

From 1983 to 2009 the gap between the two groups was 12 points a year, and exchange rates took back less than a third of it. The
trade earned 8.53% a year before and 4.54% after the difference between buying and selling prices, with a Sharpe ratio (return
over its variability) of 0.50 after costs (Table I). New was (p. 3) that currencies with high rates fall together: one common
movement explains most of the differences between the six groups (Table IV). So the authors read the return as the price of a
risk that all countries share.

## Reproduction

These are the authors' own portfolios. The trade earns 5.00% a year after costs, against 5.08% in Table IV, both in ordinary returns.
Table I is in logs, so we built the groups again from the authors' file of single currencies. They match the six series to the last
digit and earn 8.49% in logs before costs, against 8.53% in Table I ([all groups](results/table_one.csv)). This needed a rule that
the paper does not state: all groups get the same number of currencies and the last one also takes the remainder.

- **The loss in turbulent months is not confirmed**: 0.85 (t = 1.9) against 1.18 in Table XIII. The authors' volatility series may be
  noisy: it hardly moves with US stocks (correlation 0.16). With these the loss is 2.07 (t = 4.5), a check outside the design.
- **The standard errors printed in Table I are too small.** They divide the yearly deviation by the square root of the number of
  months, not years, a factor of 3.5. All published t-values here are recomputed with years: 2.6 for the 4.54%. One spread that the
  text calls significant is not (p. 11; t = 0.7), nor is the widest in developed currencies after costs (t = 1.6;
  [all nine](results/printed_errors.csv)).
- **Central bank rates can stand in for forwards.** The authors' file ends in May 2021, so for other years we rank the paper's 15
  developed currencies on policy rates from the [BIS](https://data.bis.org/). In the sample this moves with the authors' portfolios
  (correlation 0.93), but its 1.93% after costs is not clearly above zero.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** nobody errs. Whoever holds low-rate currencies gives up return because they "offer insurance, because their
exchange rate appreciates in case of an adverse global shock" (p. 40). They cannot rule out other explanations (p. 40).

**In the data**: TODO after opening

**Why they accept it.** Two papers with data up to 2006 support the idea of insurance. Ranaldo and Söderlind
([2010](https://doi.org/10.1093/rof/rfq007), read in the
[2007 version](https://www.snb.ch/en/publications/research/working-papers/2007/working_paper_2007_17)) find that the franc, the
euro and the yen tend to rise against the dollar when US stocks fall. Brunnermeier, Nagel and Pedersen
([2009](https://doi.org/10.1086/593088)) find that speculators in currency futures hold the high-rate currencies and lose when
expected stock market volatility rises. *That most savers simply keep the money of their own country is our hypothesis.*

**What changed.** TODO after opening

## What Lean proves

[`CurrencyCarry.lean`](CurrencyCarry.lean) proves the argument of section 4 for any number of countries. Each has a *discount
factor*, the value today of money received next month, which is hit by a shock of the country and by a world shock. Exchange rates
move by the difference of two discount factors. Then the premium of the carry trade is the investor's exposure to the world shock,
times how much more exposed the low-rate countries are. Risk of one country alone earns nothing, and what is left of it in the
trade shrinks as the groups grow. If volatility lowers interest rates, a country that is more exposed, through its permanent
loading, its present volatility or both, has the lower rate. When the two pull in opposite directions the theorem is silent. An
example shows that the assumptions can hold together. Not proved is that they hold in the world: complete markets, normal
shocks, and low-rate currencies that really are the ones most exposed to global risk.

## Deviations and limits

- **Known before the design.** The brief for this study gave two rough results from the authors' file: 5.4% after costs
  (t = 3.0) for 1983 to 2008 and 0.9% (t = 0.4) from November 2011 to May 2021. While opening the files we also saw averages up to
  October 2011, 8.35% before costs (5.92% in developed currencies), portfolios of another paper up to 2010, a note on Japan's
  policy rates and which months are missing up to 2026. That the trade did worse after 2008 is well known. The test is not blind.
- **The main number is after costs** because the paper builds its factor that way (p. 13); the row below it repeats it. The costs are
  quotes, charged on every contract every month, which the authors call conservative (p. 8). The version with central bank rates
  pays what their developed currencies paid in that month, or in the nearest five years where their file has no data.
- **Policy rates are not market rates**; in Belgium, Denmark and Switzerland they are discount rates into the 1990s. We start in March
  1973, when the currencies [began to float](https://history.state.gov/milestones/1969-1976/nixon-shock), but did not check who could trade them.
- **Few currencies carry the result.** Turkey alone adds 1.44 of the 8.49 points before costs. The paper's list omits it, but the
  authors' portfolios contain it. Currencies enter when a provider starts to quote forwards: 9 in 1983, 26 in 2009 (p. 9).
