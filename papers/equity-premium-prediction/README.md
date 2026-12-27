# Can anyone forecast the stock market?

Welch and Goyal (2008), [A Comprehensive Look at The Empirical Performance of Equity Premium Prediction](https://doi.org/10.1093/rfs/hhm014), *Review
of Financial Studies* 21(4), 1455–1508. We used the journal version, which is on [Amit Goyal's page](https://sites.google.com/view/agoyal145) with the
data. The [first version](https://doi.org/10.3386/w10483) dates from May 2004. Welch wrote an [R
script](https://www.ivo-welch.org/professional/goyal-welch/).

> **Summary.** The forecast to beat is a dull one: next year stocks will beat Treasury bills by as much as they have on average so far. Dividends,
> earnings, interest rates and other famous indicators seemed to do better, but when they have to forecast the year ahead they miss by a little more,
> 0.23 percentage points a year in the paper and 0.22 in our data. That gap is too small to be sure of. From 2006 to 2025 it was 0.31, but twenty
> yearly forecasts are too few for a verdict. Nor can we show a profit: the paper's best signal for moving in and out of stocks gained 0.14% a month
> in the sample and lost 0.05% a month afterwards, and neither number is clear. An investor who leaves stocks because they look expensive has missed
> 0.51% a month since 2006, which went to those who stayed. That loss, too, is no longer clear once we count the lower risk.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **142%** of the effect is left (no interval, the effect in the sample is not clearly above zero). The drop is −0.092 (t = −0.28, p = 0.61).
- The estimate did not fall, so there is no half-life.
- Had nothing changed, the effect would have come out above zero with probability 13%. Had half of it gone, that would have shown as a drop with probability 9%. The smallest effect found with a probability of 80% is 0.92.

![Extra forecast error, average of 16 predictors over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/equity-premium-prediction/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Many papers forecast the equity premium, what stocks earn above Treasury bills, from dividends or earnings relative to prices, from interest rates, or
from how many new shares companies issue. Welch and Goyal put them all through the same test. They fit a line through all earlier years, forecast the
next one, and compare the error with that of the past average.

Most predictors fail it. Of the 17 models that we repeat, twelve do not even fit the past significantly, most miss by more than the past average, and
after 1975 none does better. The authors call most models unstable or even spurious. Campbell and Thompson
([2008](https://doi.org/10.1093/rfs/hhm055)) do find a small gain, once negative premiums and other senseless forecasts are ruled out.

## Reproduction

With the workbook behind the paper, our code comes within 0.02 of all 65 printed fits, errors and timing gains that we compared, and it gives the same
stars for significance ([`agreement.csv`](results/agreement.csv), [`predictors.csv`](results/predictors.csv)). The regression on "all" predictors
gives the printed numbers only if we leave out the dividend yield, which is almost a copy of the dividend-price ratio. All other numbers here use
today's workbook, in which a few series were revised.

The verdict is still only *partly*, because our main number, though about as large as in the paper, is not clearly above zero. The paper shows that
predictors do not help, which is less than showing that they hurt. By period the picture is sharper. From 1946 to 1975 two thirds of the predictors
were ahead of the past average, though their average lead was not clear. From 1976 to 2005 none was, and their extra error is just large enough to be
clear. But the authors chose to split the years at 1975 after seeing the data.

<!-- table periods -->
| Years | Error of the past average | Dividend-price ratio | t of the ratio | Average predictor | t of the average predictor | Beat the past average |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 1892–1945 | 21.2 | 0.20 | 1.34 | 0.24 | 2.18 | 1 of 4 |
| 1946–1975 | 17.4 | −0.60 | −0.98 | −0.37 | −1.28 | 10 of 15 |
| 1976–2005 | 14.0 | 0.74 | 0.92 | 0.71 | 3.37 | 0 of 16 |
| 2006–2025 | 17.7 | 0.75 | 1.16 | 0.31 | 1.91 | 5 of 16 |
<!-- /table -->

*Extra error: the typical miss (root mean squared error) of the model minus that of the past average, in points of return per year. Predictors with
forecasts for nine tenths of the years. With 30 forecasts only a t beyond 3.2 is clear, with 20 only one beyond 4.3. The past average shown is the one
compared with the dividend-price ratio.*

## After the sample

The paper's finding is a failure to forecast, and we see no sign that this has faded. In a typical year from 2006 to 2025 the average predictor missed
by 17.8 points and the past average by 17.5. The interval of the difference runs from −0.39 to 1.01, so a small advantage of the predictors is
possible too.

Twenty yearly forecasts are fewer than the 24 that this repository asks for, hence *too few data*. With four more it would be *nothing to follow*,
because the extra error was not clear in the sample either. And the 142% above does not mean that the failure grew. An extra error like that of the
sample would stand out with a probability of only 13%.

Five of the 16 predictors did beat the past average: investment to capital, stock variance, the bill rate, the long-term yield and inflation. The best
of them, investment to capital, has p = 0.02, but this becomes 0.39 once we allow for sixteen tries, and its data are still revised years later.
Prices relative to dividends, earnings or book value were the worst of four kinds, with 0.90 points of extra error, though not clearly bad (t = 1.7,
[`kinds.csv`](results/kinds.csv)).

More years could still overturn this. So could a better use of the predictors: we average the errors of 16 forecasters, while Rapach, Strauss and Zhou
([2010](https://doi.org/10.1093/rfs/hhp063)) average their forecasts and report a gain, which we did not test.

## Can it be traded?

The paper gives 18 signals to a market timer, an investor who moves between the S&P 500 and Treasury bills, and the best of them was the term spread,
long minus short interest rates. It earned 0.14% a month in the sample. After 2005 it lost 0.054% (interval −0.24% to 0.13%), and 0.059% after costs.
So the paper's best signal gives no profit that we can show. The problem is the effect and not its cost, since the signal lost money even before
costs, but twenty years are also too few to rule out a small gain.

The other signals don't change this. After 2005 the average of our 14 timers gained 0.007% before costs and lost 0.003% after them
([`timers.csv`](results/timers.csv)). Nine were ahead of an investor who always expects the past average, but none of them clearly. We charge 0.19% of
what is traded, half of a round trip in large stocks according to Keim and Madhavan (1997), as quoted on p. 1491.

## Who pays

The loser is the market timer who trusts the fit of the past, but the loss is only clear as long as we don't count the risk. The authors put it this
way: "By assuming that the equity premium was 'like it always has been,' an investor would have done just as well" (p. 1504). They do not say who
gains.

We compare two investors from Table 3 of the paper, who both hold more stocks, up to 150% of their money, when they expect more. The *timer* believes
the dividend-price ratio, and the *patient investor* always expects the past average. From 1947 to 2005 the timer held 53% in stocks and the patient
investor 125%. The timer gave up 0.39% of the money per month to the people who held those stocks instead, and got 0.08% back in months with more
stocks than the patient investor. The lower risk was worth 0.21%, which leaves a loss of 0.10%. Since 2006 the timer has held 46% against 116%, and has
given up 0.51% a month (interval 0.08% to 0.93%). The lower risk was worth 0.28%, so the net loss is 0.22%, and that is not clear. The clear part
only says that stocks rose while the timer held few of them. It does not say that the timer chose worse months than chance would.

Who are these timers in real life? The nearest case is funds that shift between stocks and bonds: 28 of 142 earned more than a fixed mix in the 18
months to June 2013 (Morningstar, reported by [CBS News](https://www.cbsnews.com/news/do-tactical-allocation-funds-add-value)). We suspect that they
sell to optimists who follow the trend, because surveyed investors are most optimistic after prices have risen, when such models expect little
(Greenwood and Shleifer, [2014](https://doi.org/10.1093/rfs/hht082)). We can also only guess why the timers go on. The signals seemed to work for a
generation, and failure is hard to see when the average predictor misses by 16.1 points in a typical year of the sample and the past average by 15.9.
The habit is old. Of 237 newsletters that told readers when to hold stocks from 1980 to 1992, few earned more than a fixed mix of the same risk
([Graham and Harvey, 1996](https://doi.org/10.1016/0304-405X%2896%2900878-1)).

The failure is older than the paper: none of 16 predictors beat the past average from 1976 to 2005, so publication in 2008 did not start it. Costs do
not explain it either, because a forecast error contains none. Other papers offer evidence that the economy changed. From 1983 US companies were freer
to buy back shares and did so instead of raising dividends (Grullon and Michaely, [2002](https://doi.org/10.1111/1540-6261.00474)). Price ratios moved
to new average levels, which explains their poor forecasts (Lettau and Van Nieuwerburgh, [2008](https://doi.org/10.1093/rfs/hhm074)). From 1989 to
2017, 40% of the growth in the value of US stocks came from income that moved to shareholders, mostly from wages (Greenwald, Lettau and Ludvigson,
[2025](https://doi.org/10.1086/734089)). This may have made stocks look too expensive by the old ratios, but that's a hypothesis. Luck in the original
searches, investors who learned from earlier papers and risks that changed are also possible, and nothing in our numbers decides between them.

## What Lean proves

A relation can be real and still lose to the past average, because its slope has to be estimated. [`EquityPremium.lean`](EquityPremium.lean) computes,
for any number of years, how much better a fitted line is expected to forecast than the past average if the relation is stable. The answer is a
product. One factor is the squared distance of the predictor from its average. The other is the squared true slope less the sampling variance of the
fitted slope, which measures how uncertain the estimate is.

The paper's diagnosis (p. 1464) follows. With a stable relation more years never turn an expected winner into an expected loser, so a model that is
expected to win early and to lose late has changed. The proof does not show that this happened in the market. It assumes surprises of constant size,
unrelated from year to year, and it takes the path of the predictor as given, although a surprise moves prices and ratios together (Stambaugh,
[1999](https://doi.org/10.1016/S0304-405X%2899%2900041-0)).

[`EquityPremiumOutcome.lean`](EquityPremiumOutcome.lean) is about the timer. Timing earns more than always holding the same share of stocks if, and
only if, the timer's skill exceeds the reward for the stocks that were not held. Skill here is the covariance of the timer's share with the return
that follows. Since 2006 it has fallen short by 0.51% a month, and the lower risk made up for 0.28%. It remains true that the loss is not clear.

## Deviations and limits

- Known before the design: the [authors' update](https://doi.org/10.1093/rfs/hhae044) to 2021, which says that only a few predictors still work, and
  [Welch's page](https://www.ivo-welch.org/research/), which says that stocks beat bills by 9.5 points a year from 2006 to 2025. We checked which
  later columns are filled, not what they say.
- The main number is our average of 16 printed ones, and the t-values are ours. They are only a rough guide here, because the past average is a
  special case of the fitted line (nested forecasts). The p-values in `predictors.csv` allow for that.
- The data make the predictors look slightly better than they are, as in the paper. The earnings of a year are published only in the following spring,
  and timers borrow at the bill rate.
- We left out *cay* (consumption against wealth), which every update rewrites, and also model selection, five-year forecasts and part of Table 3.
