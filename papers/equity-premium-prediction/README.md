# Can anybody forecast the stock market?

Welch and Goyal (2008), [A Comprehensive Look at The Empirical Performance of Equity Premium Prediction](https://doi.org/10.1093/rfs/hhm014), *Review
of Financial Studies* 21(4), 1455–1508. We used the journal version, on [Amit Goyal's page](https://sites.google.com/view/agoyal145) with the data;
the [first version](https://doi.org/10.3386/w10483) dates from May 2004. Welch wrote an [R
script](https://www.ivo-welch.org/professional/goyal-welch/).

> **Summary.** Dividends, earnings, interest rates and other famous indicators seemed to forecast how much stocks would earn above short-term
> interest. The paper shows that these forecasts miss by a little more than the simplest one, which always expects the average of the past. We
> repeated the calculation and found 0.22 percentage points more error a year (0.23 in the paper), a difference too small to be sure of. From 2006 to
> 2025 they again missed by more (0.31), but twenty yearly forecasts are not enough for a verdict. A profit is not shown: the paper's best signal for
> moving in and out of stocks gained 0.14% a month in the sample and lost 0.05% a month afterwards, which is also uncertain. The payers are people who
> leave the stock market because it looks expensive: since 2006 they have missed 0.51% a month, which went to those who kept their stocks. Once we
> count that they also took less risk, the loss is no longer clear.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **too few data** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1872-01 to 2005-12 | 1965-12 to 2005-12 | 2006-12 to 2025-12 |  | 2008-12 to 2025-12 |
| **Extra forecast error, average of 16 predictors**, points per year | 0.23 | 0.22 (0.8) | 0.31 (1.9) |  | 0.30 (1.5) |
| Extra forecast error, dividend-price ratio since 1892, points per year (data 1892-12 to 2025-12) | 0.11 | 0.11 (0.5) | 0.75 (1.2) |  | 0.72 (1.1) |
| Extra forecast error, all predictors in one regression, points per year | 6.19 | 6.25 (2.8)\* | 4.52 (1.2) |  | 4.77 (0.9) |
| Loss of a market timer who follows the dividend-price ratio, % per month (data 1947-12 to 2025-12) | 0.10 | 0.10 (0.6) | 0.22 (0.9) | −0.12 (−0.2) | 0.27 (1.2) |
| … paid by the timer in months with fewer stocks than the patient investor, % per month (data 1947-12 to 2025-12) |  | 0.39 (2.3)\* | 0.51 (2.5)\* | 0.13 (0.2) | 0.56 (2.9)\* |
| Gain of a market timer who follows the term spread, the best of 18, % per month (data 1947-12 to 2025-12) | 0.14 | 0.14 (1.3) | −0.054 (−0.6) | −0.34 (−1.5) | −0.011 (−0.1) |
| … the same after trading costs |  | 0.14 (1.2) | −0.059 (−0.7) | −0.35 (−1.5) | −0.014 (−0.2) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **142%** of the effect in the sample (no interval, the effect in the sample is not clearly above zero). The drop is −0.092 (t = −0.28, p = 0.61).
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall.
- What these data can show: an unchanged effect would come out above zero with probability 13%; the smallest effect that would be found with a probability of 80% is 0.92. If half of the effect were lost, this would show as a drop with probability 9%, and as *decayed* less often, since the effect must then also stay above zero.

![Extra forecast error, average of 16 predictors over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

The equity premium is what stocks earn above Treasury bills. Many papers forecast it from dividends or earnings relative to prices, from interest
rates, or from how many new shares companies issue. Welch and Goyal fit a line through all earlier years, forecast the next one, and compare the error
of this forecast with that of the past average. Of the 17 models that we repeat, twelve do not even fit the past significantly, that is, clearly
better than chance would, and most miss by more than the past average; after 1975 none does better. The authors call most models unstable or even
spurious. Campbell and Thompson ([2008](https://doi.org/10.1093/rfs/hhm055)) find a small gain once negative premiums and other senseless forecasts
are ruled out.

## Reproduction

With the workbook behind the paper our code comes within 0.02 of all 65 printed fits, errors and timing gains we compared, and
gives the same stars for significance ([`agreement.csv`](results/agreement.csv), [`predictors.csv`](results/predictors.csv)). All
other numbers use today's workbook, in which a few series were revised. The regression on "all" predictors gives the printed
numbers only without the dividend yield, almost a copy of the dividend-price ratio.

The verdict is only *partly* because our main number, though about as large as in the paper, cannot be told from zero. The paper shows that predictors
do not help, not that they hurt. The table shows more. From 1946 to 1975 two thirds of them were ahead of the past average, though their average lead
was not clear. From 1976 to 2005 none was, and their extra error is just large enough to be clear. But the authors chose to split the years at 1975
after seeing the data.

<!-- table periods -->
| Years | Error of the past average | Dividend-price ratio | t of the ratio | Average predictor | t of the average predictor | Beat the past average |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1892–1945 | 21.2 | 0.20 | 1.34 | 0.24 | 2.18 | 1 of 4 |
| 1946–1975 | 17.4 | −0.60 | −0.98 | −0.37 | −1.28 | 10 of 15 |
| 1976–2005 | 14.0 | 0.74 | 0.92 | 0.71 | 3.37 | 0 of 16 |
| 2006–2025 | 17.7 | 0.75 | 1.16 | 0.31 | 1.91 | 5 of 16 |
<!-- /table -->

*Extra error: the typical miss (root mean squared error) of the model minus that of the past average, in points of return per year. Predictors with
forecasts for nine tenths of the years. The t is the average extra error divided by its uncertainty. With 30 forecasts only a t beyond 3.2 is clear,
with 20 only one beyond 4.3. The past average shown is the one compared with the dividend-price ratio.*

## After the sample

The effect here is a failure, and we see no sign that it faded. In a typical year from 2006 to 2025 the average predictor missed
by 17.8 points and the past average by 17.5. The interval of the difference runs from −0.39 to 1.01, so a small advantage of the
predictors is possible too. Twenty yearly forecasts are fewer than the 24 this repository asks for: *too few data*. With four more
it would be *nothing to follow*, because the extra error was not clear in the sample either. An extra error like that of the
sample would stand out with a probability of only 13%, so "142% left" does not show that the failure grew.

Five of 16 predictors beat the past average: investment to capital, stock variance, the bill rate, the long-term yield and inflation. The best has p =
0.02, the probability of such a result by luck alone, but this becomes 0.39 once we allow for sixteen tries. Besides, its data are still revised years
later. Prices relative to dividends, earnings or book value were the worst of four kinds, but not clearly bad: 0.90 points of extra error (t = 1.7,
[`kinds.csv`](results/kinds.csv)).

## Can it be traded?

A profit is not shown. The reason is the size of the effect, not its cost; twenty years are also too few to rule out a small gain. The term spread,
long minus short interest rates, was the best of the 18 signals that the paper gives to a market timer, an investor who changes the share of stocks:
it earned 0.14% per month. After 2005 it lost 0.054% (interval −0.24% to 0.13%), and 0.059% after costs. We charge 0.19% of what is traded, half of a
round trip in large stocks according to Keim and Madhavan (1997), as quoted on p. 1491. The average of our 14 timers gained 0.007% before costs and
lost 0.003% after them ([`timers.csv`](results/timers.csv)). Nine were ahead of an investor who always expects the past average, but none of them
clearly. All hold only the S&P 500 and Treasury bills.

## Who pays

**In the authors' view** the loser is the market timer who trusts the fit of the past. "By assuming that the equity premium was
'like it always has been,' an investor would have done just as well" (p. 1504). They do not say who gains.

**In the data** we compare two investors of Table 3, who hold more stocks, up to 150% of their money, when they expect more. The *timer* believes the
dividend-price ratio, the *patient investor* always expects the past average. From 1947 to 2005 the timer held 53% in stocks and the patient investor
125%. The timer gave up 0.39% of the money per month to the people who held those stocks instead, and got 0.08% back in months with more stocks than
the patient investor. The lower risk was worth 0.21%. That leaves a loss of 0.10%. Since 2006 the timer has held 46% against 116%, and has given up
0.51% per month (interval 0.08% to 0.93%). The lower risk was worth 0.28%, so the net loss of 0.22% is not clear. The clear part only says that stocks
rose while the timer held few of them, not that the timer chose worse months than chance would.

**Who they are.** Funds that shift between stocks and bonds are the nearest real case: 28 of 142 earned more than a fixed mix in
the 18 months to June 2013 (Morningstar, reported by [CBS
News](https://www.cbsnews.com/news/do-tactical-allocation-funds-add-value)). Surveyed investors are most optimistic after prices
have risen, when such models expect little (Greenwood and Shleifer, [2014](https://doi.org/10.1093/rfs/hht082)). *So the timer
probably sells to optimists who follow the trend (hypothesis).*

**Why they accept it** *(hypothesis).* The signals seemed to work for a generation, and failure is hard to see: the average
predictor misses by 16.1 points in a typical year of the sample, the past average by 15.9. The habit is old: of 237 newsletters
that told readers when to hold stocks from 1980 to 1992, few earned more than a fixed mix of the same risk ([Graham and Harvey,
1996](https://doi.org/10.1016/0304-405X%2896%2900878-1)).

**What changed.** The failure is older than the paper: none of 16 predictors beat the past average from 1976 to 2005. So its publication in 2008 did
not start it. Costs do not explain it either, since a forecast error contains none. Our numbers cannot separate the other possible causes: luck in the
original searches, investors who learned from earlier papers, or risks or an economy that changed. Other papers offer evidence for the last. From 1983
US companies were freer to buy back shares and did so instead of raising dividends (Grullon and Michaely,
[2002](https://doi.org/10.1111/1540-6261.00474)). Price ratios moved to new average levels, which explains their poor forecasts (Lettau and Van
Nieuwerburgh, [2008](https://doi.org/10.1093/rfs/hhm074)). From 1989 to 2017, 40% of the growth in the value of US stocks came from income that moved
to shareholders, mostly from wages (Greenwald, Lettau and Ludvigson, [2025](https://doi.org/10.1086/734089)). *This may have made stocks look too
expensive by the old ratios (hypothesis).*

## What Lean proves

[`EquityPremium.lean`](EquityPremium.lean) computes, for any number of years, how much better a fitted line is expected to forecast than the past
average if the relation is stable. The answer is a product. Its first factor is the squared distance of the predictor from its average. Its second
factor is the squared true slope less the sampling variance of the fitted slope, which measures how uncertain the estimate is. So a real relation can
still lose. The paper's diagnosis (p. 1464) follows: with a stable relation more years never turn an expected winner into an expected loser, so a
model that is expected to win early and to lose late has changed. The proof does not show that this happened in the market. It assumes surprises of
constant size, unrelated from year to year, and takes the path of the predictor as given, although a surprise moves prices and ratios together
(Stambaugh, [1999](https://doi.org/10.1016/S0304-405X%2899%2900041-0)).

**What the timer lacks.** [`EquityPremiumOutcome.lean`](EquityPremiumOutcome.lean): timing earns more than always holding the same share of stocks
exactly when the skill (the covariance of the timer's share with the return that follows) exceeds the reward for the stocks that were not held. Since
2006 the skill has fallen short by 0.51% per month, and the lower risk made up for 0.28%. It remains true that the loss is not clear.

## Deviations and limits

- **The main number is our average of 16 printed ones.** The t-values are ours. They are only a rough guide here, because the past average is a
  special case of the fitted line (nested forecasts); the p-values in `predictors.csv` allow for that.
- **Left out:** *cay* (consumption against wealth), which every update rewrites; model selection; five-year forecasts; part of Table 3.
- **The data make the predictors look slightly better than they are,** as in the paper: the earnings of a year are published only in the following
  spring, and timers borrow at the bill rate.
- **What was known when the design was written.** The [authors' update](https://doi.org/10.1093/rfs/hhae044) to 2021 says that
  only a few predictors still work, and [Welch's page](https://www.ivo-welch.org/research/) that stocks beat bills by 9.5 points a
  year from 2006 to 2025. We checked which later columns are filled, not what they say.
- **What could overturn this:** more years, or a better use of the predictors. We average the errors of 16 forecasters; Rapach,
  Strauss and Zhou ([2010](https://doi.org/10.1093/rfs/hhp063)) average their forecasts and report a gain (not tested here).
