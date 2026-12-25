# Do high interest rates pay for the risk of a currency?

Lustig, Roussanov and Verdelhan (2011), [Common Risk Factors in Currency Markets](https://doi.org/10.1093/rfs/hhr068),
*Review of Financial Studies* 24(11), 3731–3777. Numbers and pages: the accepted manuscript of May 2011 in the
[archive of the University of Pennsylvania](https://repository.upenn.edu/handle/20.500.14332/34438).
The authors publish [their data](https://web.mit.edu/adrienv/www/Data.html); we found no code.

> **Summary.** The paper bought currencies with high interest rates and sold those with low ones: exchange rates gave back less than a third of the
> interest gap, and 5.08% a year was left after costs. We reproduce 5.00% with the authors' data. From 2010 to May 2021, where their file ends,
> 0.34% a year was left, with a margin of error of more than 4 points on each side: we can say neither that it is dead nor that it lives. Another
> version, with central bank rates and developed currencies only, runs to November 2026: 1.28% after costs, a profit not shown. The payers were, as
> far as we can tell, those who owed high-rate currencies and those who held low-rate currencies as shelter from crises.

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

Data: 6 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, in a rough check while papers were being chosen, with months up to 2021-05: *High-rate minus low-rate currencies, after bid-ask spreads*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A textbook rule, *uncovered interest parity*, says that a currency that pays 5% more interest should lose 5% a year. Every month the authors rank up
to 34 currencies (p. 9) by their interest gap to the dollar, form six groups, lend in the one with the highest rates and borrow in the one with the
lowest: the *carry trade*. They use one-month forwards, contracts that fix today's price for a later exchange and contain the gap.

From 1983 to 2009 the gap between the two groups was 12 points a year, and exchange rates took back less than a third of it. The trade earned 8.53% a
year before and 4.54% after the difference between buying and selling prices, with a Sharpe ratio (return over its variability) of 0.50 after costs
(Table I). New was (p. 3) that currencies with high rates fall together: one movement explains most of the differences between the groups (Table IV).
So the authors read the return as pay for a shared risk.

## Reproduction

These are the authors' own portfolios. The trade earns 5.00% a year after costs, against 5.08% in Table IV (ordinary returns). Table I is in logs, so
we built the groups again from the authors' file of single currencies. They match the six series to the last digit and earn 8.49% before costs,
against 8.53% ([all groups](results/table_one.csv)).

- **The loss in turbulent months is not confirmed**: 0.85 (t = 1.9) against 1.18 in Table XIII. With US volatility, a check outside the design, it is
  2.07 (t = 4.5). Since 2010 the order is reversed: 1.74 (t = 2.2) and [0.50](results/volatility_measures.csv) (t = 1.1). The test is fragile.
- **The standard errors printed in Table I are too small.** They divide the yearly deviation by the root of months, not years, a factor of 3.5. Our
  published t-values use years: 2.6 for the 4.54%. One spread called significant is not (p. 11; t = 0.7; [all nine](results/printed_errors.csv)).
- **Central bank rates can stand in for forwards.** For other years we rank the paper's 15 developed currencies on policy rates from the
  [BIS](https://data.bis.org/). In the sample it moves with the authors' portfolios (correlation 0.93), but 1.93% after costs may be luck.

## After the sample

**The main series ends in May 2021, with the authors' file.** Up to then 0.34% a year is left, with a 95% interval from −4.0% to 4.7%. The fall is
larger than chance usually makes, but only just (p = 0.04), and half of the effect may still be there. Hence *inconclusive*, neither dead nor alive.
Such data would show an unchanged effect with probability 64%, a loss of half with 24%. The worst stretch, −3.68% a year (t = −0.7), came in the 23
months before the paper was in print; the 114 months after it brought 1.15%. Nothing ties the fall to the paper, and its speed is unknown.

**Is the puzzle still there?** In the sample the trader kept 71% of the interest gap; the textbook rule says 0%. From 2010 to April 2020 it was 18%,
with an interval from −62% to 99%. Neither the rule nor the puzzle can be excluded. Bussière, Chinn, Ferrara and Heipertz
([2022](https://doi.org/10.1057/s41308-022-00161-z), abstract of the [working paper](https://ideas.repec.org/p/nbr/nberwo/24342.html)) find a turn in
eight exchange rates: from the financial crisis on, higher rates go with a falling currency, the direction of the rule.

**The version with central bank rates continues to November 2026** and is *still positive*: 2.58% a year before costs (t = 2.2), against 4.73% in the
sample. *Still positive* means above zero, without proof that it shrank or that more than half is left. It holds only developed currencies and does
not decide the verdict. Its [return moved with the gap](results/policy_rate_years.csv): 4.73% on 6.43 points in the sample, 2.28% on 2.64 up to May
2021, 3.21% on 3.46 since then (t = 1.3).

## Can it be traded?

A profit is not shown. The size is the first reason: from publication to April 2020 the trade made 2.48% a year before costs of 1.51%. The second is
the length of the data, since the return swings by about 7% a year. The costs are the authors' quoted spreads, which they call conservative (p. 8).
The central bank version is above zero before costs, but only 1.28% is left after them (t = 1.1); after May 2021 we assume the average cost of the
five years before. Margin and a broker's charge are not included; without volumes we cannot say how much money fits. Losses are abrupt: 10.7% in July
1986, 6.8% in March 2020.

## Who pays

**In the authors' view** nobody errs. Holders of low-rate currencies give up return because these "offer insurance, because their exchange rate
appreciates in case of an adverse global shock" (p. 40). Other explanations are not ruled out (p. 40).

**In the data** most of the money came from the high-rate side: 7.13% a year against the dollar before costs, and 1.87%, not clearly above zero, from
the low-rate side. So the main loser, *we infer*, was whoever owed or had sold high-rate currencies, and paid more interest than their fall gave back.
Since 2010 the two sides earn 0.86% and 1.10%; a dollar that rises lowers the first and raises the second. Roles can turn: Turkey gave the most of
all [currencies](results/by_currency.csv) in the sample, 1.44 of 8.49 points before costs, and took 0.66 since: the lira lost more than its interest,
and the lender paid. The insurance is only partly visible: in six of the [eight worst months](results/worst_months.csv) low-rate currencies rose
against the dollar, but not in 2008 or 2020.

**Why they accept it.** *Debtors need the money* (evidence from another paper): countries that owe more abroad than they own must pay extra, as their
currencies fall in bad times (Della Corte, Riddiough and Sarno [2016](https://doi.org/10.1093/rfs/hhw038),
[copy](https://openaccess.city.ac.uk/id/eprint/13287/)). *Savers want shelter* (hypothesis): franc and yen do rise when US stocks fall (Ranaldo and
Söderlind [2010](https://doi.org/10.1093/rof/rfq007), abstract), but we have no data on who holds them for that. A large dealer's records for 2001 to
2011 warn against a simple story: long-term investment managers traded against the interest gap (p. 25), yet copying their daily orders earned about
15% a year (p. 3; Menkhoff and others [2016](https://doi.org/10.1111/jofi.12378), [copy](https://openaccess.city.ac.uk/id/eprint/13781/)). Whoever
takes the other side of carry need not lose on all trades.

**What changed.** The gap between the groups fell from 12.0 points in the sample to 6.8 after publication (up to April 2020), and exchange rates took
back 4.7 points instead of 3.5 ([table](results/sources_of_return.csv)). The prize became smaller; *why, we did not test*. Four causes are possible
for the loss:

- **Luck of the sample: possible.** The central bank version earned only 1.59% (t = 0.6) from April 1973 to October 1983, so the paper may have met
  good years. The periods are too short to prove it.
- **Investors who learned: not separable from luck.** Jylhä and Suominen ([2011](https://doi.org/10.1016/j.jfineco.2010.07.006), abstract of the
  [2009 version](https://ideas.repec.org/p/red/sed009/84.html)) find that the return fell as hedge funds grew, before this paper was printed. The
  trade is still popular: yen trades were roughly $250 billion [before August 2024](https://www.bis.org/publ/bisbull90.htm).
- **Costs and rules.** Costs are not the reason: they fell from 4.0% to 1.5%. Bank rules seem to keep forward prices away from the interest gap (Du,
  Tepper and Verdelhan [2018](https://doi.org/10.1111/jofi.12620), abstract); what that did to this trade we did not test.
- **A risk that went away: no sign of it.** When stock market volatility rises (the authors' series) the trade lost 0.68% a month since 2010, against
  0.07% before; when it falls the trade gains 0.66%, as before. Quiet months brought 0.09% instead of 0.68%
  ([table](results/by_volatility.csv)). The groups are small, and Fan and others ([2022](https://doi.org/10.1016/j.intfin.2021.101460), abstract)
  blame the decline on a downside risk that disappeared.

## What Lean proves

[`CurrencyCarry.lean`](CurrencyCarry.lean) proves the argument of section 4. Each country has a *discount factor*, the value today of money received
next month, hit by its own and a world shock. Exchange rates move by their difference. The premium is the investor's exposure to the world shock,
times how much more exposed the countries of the borrowed money are. What the countries' own shocks add to the return has a variance of at most a bound that
shrinks as the groups grow. If volatility lowers interest rates, a country at least as exposed as another, in loading and present volatility, has no
higher rate. Shocks are assumed normal, against the abrupt losses above, and countries alike except in loading and volatility.

**What went wrong.** [`CurrencyCarryOutcome.lean`](CurrencyCarryOutcome.lean): in the model the part of the gap kept between equally volatile countries
is the investor's exposure over the middle of theirs; it must exceed the cost over the gap. It was 75% in the sample, 37% from publication to April
2020 ([ordinary returns](results/sources_of_return.csv)); costs took 22%. If the variances of all shocks fall alike, the gap shrinks but not the part
kept: had the sample's averages been what a trader could expect, 5.1% before costs would be left, not 2.5%. Luck is enough: two independent estimates of one
unchanged part, with our standard errors, have a larger squared distance on average than ours, 71% and 30% in logs. Neither file shows that the model
fits the world, or why less was kept.

## Deviations and limits

- **The years after May 2021 could overturn the result** for all currencies; we have no free forward prices for them. The main number is after costs
  because the paper builds its factor that way (p. 13). Of the paper we read the accepted manuscript, not the printed pages.
- **Not blind.** Before the design we knew two rough results from the authors' file: 5.4% after costs (t = 3.0) for 1983 to March 2008 and 0.9%
  (t = 0.4) from November 2011 to May 2021; and averages up to October 2011: 8.35% before costs, 5.92% in developed currencies.
- **Policy rates are not market rates**; in Belgium, Denmark and Switzerland they are discount rates into the 1990s. We start in March 1973, when
  [fixed rates broke down](https://history.state.gov/milestones/1969-1976/nixon-shock), but did not check who could trade each currency.
- **A few currencies carry much of the result**, above all Turkey, which the paper's list omits but the authors' portfolios contain. Currencies enter
  when forwards are first quoted: 9 in 1983, 26 in 2009 (p. 9).
