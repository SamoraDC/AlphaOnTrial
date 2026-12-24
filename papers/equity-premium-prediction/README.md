# Can anybody forecast the stock market?

Welch and Goyal (2008), [A Comprehensive Look at The Empirical Performance of Equity Premium Prediction](https://doi.org/10.1093/rfs/hhm014),
*Review of Financial Studies* 21(4), 1455–1508. We used the journal version, on [Amit Goyal's page](https://sites.google.com/view/agoyal145)
with the data; the [first](https://doi.org/10.3386/w10483) is of May 2004. Welch wrote an [R script](https://www.ivo-welch.org/professional/goyal-welch/).

> **Resumo.** TODO after opening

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
- What these data can show: an unchanged effect would come out above zero with probability 13%; the smallest effect found with 80% is 0.92. The loss of half of it would show as a drop with probability 9%, and as *decayed* less often, since it must also stay above zero.

![Extra forecast error, average of 16 predictors over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

The equity premium is what stocks earn above Treasury bills. Many papers say that it can be forecast from dividends or earnings
relative to prices, from interest rates, or from the shares that companies issue. Welch and Goyal fit a line through all earlier
years, use it to forecast the next one, and compare the miss with that of the average premium so far. Twelve of 17 models do not
even fit the past significantly, nearly all miss by more than the past average, and after 1975 none does better. The authors
conclude that the relations were unstable. In the same issue Campbell and Thompson ([2008](https://doi.org/10.1093/rfs/hhm055))
answer that a small gain is left once senseless forecasts, such as a negative premium, are ruled out. The paper tests that too.

## Reproduction

With the workbook behind the paper our code comes within 0.02 of all 65 printed fits, errors and timing gains we compared, and
gives the same stars for significance ([`agreement.csv`](results/agreement.csv), [`predictors.csv`](results/predictors.csv)). All
other numbers use today's workbook, with a few revised series: the fit of investment to capital rose from 6.6% to 8.7%.

The verdict is only *partly* because our main number, though of the printed size, cannot be told apart from zero. The paper gives
no test of it either: it shows that the predictors do not help, not that they surely hurt. The strong evidence is the pattern over
time: two thirds of the predictors helped for a generation after the war, none in the next.

<!-- table periods -->
| Years | Error of the past average | Dividend-price ratio | t of the ratio | Average predictor | t of the average predictor | Beat the past average |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1892–1945 | 21.2 | 0.20 | 1.34 | 0.24 | 2.18 | 1 of 4 |
| 1946–1975 | 17.4 | −0.60 | −0.98 | −0.37 | −1.28 | 10 of 15 |
| 1976–2005 | 14.0 | 0.74 | 0.92 | 0.71 | 3.37 | 0 of 16 |
| 2006–2025 | 17.7 | 0.75 | 1.16 | 0.31 | 1.91 | 5 of 16 |
<!-- /table -->

*Extra error: the typical miss (root mean squared error) of the model minus that of the past average, in points of return per
year. A predictor counts if it has forecasts for nine tenths of the years. With 30 forecasts only a t beyond 3.2 is clear.*

Two details differ from the text of the paper. The regression on "all" predictors gives the printed numbers only without the
dividend yield, almost a copy of the dividend-price ratio. Table 3 uses data to 2005, not to 2004 as its note says. Welch's later
script takes the ratio, not its logarithm; with his definitions our forecasts equal his in every year.

## After the sample

TODO after opening. Known beforehand: 20 yearly forecasts are fewer than the 24 this repository asks for, so the main verdict will
be *too few data* whatever happens. The interval and the monthly timers have to speak.

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** the loser is the market timer who trusts the fit of the past. "By assuming that the equity premium was
'like it always has been,' an investor would have done just as well" (p. 1504). They do not say who gains.

**In the data** we compare two investors of Table 3. Both hold more stocks, up to 150% of their money, when they expect a higher
premium. The *timer* believes the dividend-price ratio, the *patient investor* always expects the past average. From 1947 to 2005
the timer held 53% in stocks and the patient investor 125%. The timer gave up 0.39% of his money per month to whoever held
those stocks, got 0.08% back when he held more, and his lower risk was worth 0.21%: a loss of 0.10%. TODO after opening

**Why they accept it.** For a generation it paid, and failure is hard to see: the average predictor misses by 16.1 points in a
typical year, the past average by 15.9. Of 237 newsletters that advised how much to hold in stocks, few beat a fixed mix of the
same risk ([Graham and Harvey, 1996](https://doi.org/10.1016/0304-405X%2896%2900878-1)).

**What changed.** TODO after opening

## What Lean proves

[`EquityPremium.lean`](EquityPremium.lean) computes, for any number of years, how much better than the past average a fitted line
is expected to forecast: the squared distance of the predictor from its average, times the squared true slope less the sampling
variance of the fitted slope. So a real relation can still lose. The paper's diagnosis (p. 1464) follows: with a stable relation
more years can only help the line, so a model that is expected to win early and to lose late has changed. It does not show that a
relation changed in the US market. It takes the path of the predictor as given, although a surprise moves prices and price ratios
together (Stambaugh, [1999](https://doi.org/10.1016/S0304-405X%2899%2900041-0)).

## Deviations and limits

- **The main number is our average of 16 printed ones;** the paper prints none, but its claim is about all.
- **The t-statistics are ours,** a rough guide for nested forecasts like these; the p-values in `predictors.csv` allow for that.
- **Left out:** *cay*, whose past every update rewrites; model selection; five-year forecasts; and four rows of
  Table 3: three lack usable monthly data, and the ten-year average of earnings could not be matched.
- **The data flatter the predictors a little,** as in the paper: December earnings are published in spring, and investment is
  revised for years. The timer borrows at the bill rate. The term spread is the best of 18 timers, chosen after the fact.
- **What was known when the design was written.** The [authors' update](https://doi.org/10.1093/rfs/hhae044) to 2021 says that
  only a few predictors still work, and [Welch's page](https://www.ivo-welch.org/research/) that stocks beat bills by 9.5 points a year
  from 2006 to 2025. We checked which later columns are filled, not what they say.
