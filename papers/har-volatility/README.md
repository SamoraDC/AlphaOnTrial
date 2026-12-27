# Do three averages of past volatility still forecast the days ahead?

Corsi (2009), [A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001), *Journal of Financial
Econometrics* 7(2), 174–196. All published numbers come from this article, which is not free to read. The author's [PhD
thesis](https://susi.usi.ch/usi/documents/317904) (2005, chapter 3) contains the model. We found no code on [the author's
page](https://people.unipi.it/fulvio_corsi/pubblicazioni/).

> **Summary.** Tomorrow's volatility can still be forecast from its own past, and yesterday does most of the work. The model in this paper regresses
> it on three averages of past volatility, those of the last day, the last week and the last month. In the S&P 500 it explained 68.1% of the variation
> until July 2007 (69.6% in the paper) and 72.7% in the 19 years since. But in these later years the last day alone explains 69.6%. The longer
> averages matter more two weeks ahead, where they cut the error by 38.0% in the sample and by 20.4% later, a fall that may be chance. None of this is
> a strategy: the model forecasts the size of a move and not its direction. It helps to size a position or to value an option, but no one loses money
> just because the forecast is right, and we tested no profit.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **holds** | **not a strategy** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1990-01 to 2007-07 | 2000-01 to 2007-07 | 2007-08 to 2026-10 | 2007-08 to 2009-03 | 2009-04 to 2026-10 |
| **Variation of tomorrow's volatility explained, S&P 500**, % | 69.6 | 68.1 (9.7)\* | 72.7 (14.9)\* | 71.4 (22.7)\* | 65.9 (10.4)\* |
| Error saved by the weekly and monthly averages two weeks ahead, S&P 500, % of the AR(1) error | 39.3 | 38.0 (2.8) | 20.4 (2.9)\* | 26.7 (9.5) | 18.7 (2.0) |
| The same saving, Treasury bond futures, % of the AR(1) error (data 2015-11 to 2023-05) | 24.2 |  | 12.5 (1.1) |  | 12.5 (1.1) |
| The same saving, Swiss franc against the dollar, % of the AR(1) error (data 2012-11 to 2023-05) | 36.6 |  | 30.6 (3.4)\* |  | 30.6 (3.4)\* |
| Weight of the weekly average in tomorrow's volatility, S&P 500, points per point (data 1996-02 to 2026-10) | 0.34 (7.3)\* | 0.29 (4.4)\* | 0.34 (4.6)\* | 0.44 (2.5)\* | 0.31 (3.7)\* |
| Weight of the monthly average in tomorrow's volatility, S&P 500, points per point (data 1996-02 to 2026-10) | 0.22 (6.5)\* | 0.26 (5.8)\* | 0.092 (1.8) | 0.074 (0.7) | 0.072 (1.2) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **107%** of the effect is left (95% interval 80% to 149%). The drop is −4.63 (t = −0.54, p = 0.70).
- The estimate did not fall, so there is no half-life (95% interval: 28.1 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 97%. The smallest effect found with a probability of 80% is 15.9.

![Variation of tomorrow's volatility explained, S&P 500 over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/har-volatility/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Volatility lasts. A turbulent day is followed by other turbulent days for weeks, and models with true long memory capture this, but they are hard to
estimate. Corsi replaces them with an ordinary regression on three averages: the volatility of the last day, of the last 5 days and of the last 22
days. This is the heterogeneous autoregressive model, HAR.

For S&P 500 futures it explained 69.6% of the variation of the next day's volatility. Two weeks ahead its average error was 39.3% below that of the
AR(1), a model that knows only yesterday, and as small as that of the ARFIMA, a long-memory model. The Swiss franc and Treasury bonds showed the same
pattern (Table 5).

## Reproduction

The paper uses every trade of the futures from 1990 to 2007, which is not public. We use the S&P 500 fund SPY from 1996, with volatility from
five-minute returns by the [Risk Lab](https://dachxiu.chicagobooth.edu/#risklab) of Dacheng Xiu, University of Chicago. A model needs 1,000 days
before its first forecast, so ours begin in 2000. We land close to the paper all the same: 68.1% explained against 69.6%, and 38.0% of the error saved
against 39.3%.

<!-- table horizons -->
| Forecast | Explained %, paper | Explained %, ours | Explained %, later | Saved %, paper | Saved %, ours | Saved %, later | ARFIMA (HAR = 100), paper | ARFIMA (HAR = 100), ours | ARFIMA (HAR = 100), later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tomorrow | 69.6 | 68.1 | 72.7 | 7.27 | 11.9 | 5.87 | 112 | 100 | 103 |
| Days 5 to 10 | 69.8 | 69.3 | 52.0 | 37.0 | 41.7 | 20.6 | 107 | 93.9 | 101 |
| Days 10 to 20 | 62.7 | 62.9 | 35.7 | 39.3 | 38.0 | 20.4 | 102 | 94.4 | 99.1 |
| Days 1 to 10 |  | 77.4 | 65.6 |  | 42.3 | 21.1 |  | 93.9 | 102 |
<!-- /table -->

*Explained: share of the variation that HAR forecasts (R²). Saved: how much smaller its average error is than the AR(1)'s. ARFIMA: its error in
percent of HAR's, so below 100 is better than HAR. Two weeks ahead means days 10 to 20, by equation (12). [All errors](results/accuracy.csv).*

Most of the first number is plain persistence, since the AR(1) alone explains 63.7% of tomorrow's volatility (64.0% in the paper). The error saved two
weeks ahead is what the longer averages add, and it is uncertain even in the sample. It was 15% until July 2002 and 50% in the five years after, when
volatility fell from 18.8 to 10.9 and the AR(1) kept expecting a return to the old, higher average. With so few independent quarters the t-value would
have to pass 3.2, and it is 2.8. So the program calls this only *partly* reproduced, although the size matches the paper.

Other measures of volatility agree ([table](results/series.csv)). With the futures data of Bollerslev, Patton and Quaedvlieg
([2016](https://doi.org/10.1016/j.jeconom.2015.10.007)) the three weights are 0.37, 0.33 and 0.23, and Table 2 of the paper has 0.372, 0.343 and
0.224.

## After the sample

Since August 2007 the model explains 72.7% of tomorrow's volatility. That is 107% of what it did before (80% to 149%), and a loss of half would have
shown with a probability of 97%. It is also more than in either part of these years, 71.4% before publication and 65.9% after it. Together they join
the panic of 2008 with quiet years, and the more volatility moves, the larger the share that a model can explain. But yesterday alone explains 69.6%.
So it's the persistence of volatility that has held up, and the longer averages add 3 points.

Two weeks ahead they still help, perhaps half as much. The error that they save went from 38.0% in the sample to 20.4%, because HAR itself got worse.
Its average error rose from 2.99 points to 3.85, while that of the AR(1), which expects a quick return to the old average, stayed at 4.83. (The
long-memory model got worse too: it explained 62.2% in the sample and 38.3% later.) The fall of the saving may be chance (p = 0.15), and a loss of
half would have been noticed only 28% of the time.

The verdict for this effect, *nothing to follow*, sounds worse than it is. In our own sample the saving was not clearly above zero, so there is no
reliable size to compare the later one with. The later saving itself is above zero (interval 4% to 37%), though not clearly so in the years after
publication alone (18.7%, interval −5% to 42%). It didn't fade at a steady speed either. In five-year blocks it was 31% and 32% from 2007 to 2017,
nothing from 2017 to 2022, where our file misses a violent week (see the limits), and 12% since ([table](results/years.csv)).

The paper's test gave HAR only a weak rival. A plain 22-day average, which we tried after the opening, is much worse for tomorrow but nearly as good
as HAR two weeks ahead (our own check, not in a table). Of the two other markets, the Swiss franc still shows the saving (30.6%). For Treasury bonds
the 12.5% may be zero or as large as the paper's 24.2%.

Inside the model the weight moved from the last month to the last day. The month's weight fell from 0.26 to 0.09 and the day's rose from 0.39 to 0.50,
while the sum stayed at 0.94. The fall is hard to call chance (p = 0.008, the lowest of four such tests). But crises dominate this regression, and in
logarithms, where they count less, the fall is smaller (our own check). The verdict on the month is *inconclusive*, because its later weight may be
zero, or up to 85% of the old one.

We can't say why the weight moved. The candidates with a date are all hypotheses. The cheap money of central banks is a possible reason why long
surges of volatility were rarer in 2010–2016 than in 1999–2009
([ECB](https://www.ecb.europa.eu/pub/financial-stability/fsr/focus/2016/pdf/ecb~c8d4efa6bf.fsrbox201611_03.pdf)). Funds that must trade volatility
before the close probably amplified the jump of the VIX on 5 February 2018, the largest since 1987
([BIS](https://www.bis.org/publ/qtrpdf/r_qt1803t.htm)). And S&P 500 options have expired on every trading day since May 2022
([Cboe](https://s202.q4cdn.com/174824971/files/doc_news/2022/04/downloadpdf1691634390090.pdf)). But the dates fit badly. The month's weight was
already 0.07 from 2007 to 2009, though uncertain, and the saving was gone before daily expiries came. [Vera-Valdés
(2022)](https://doi.org/10.1016/j.frl.2021.102056) even finds *more* memory in most countries after COVID-19. We can't tell luck in the sample from a
changed market, or from others learning the forecast.

## Who pays

No one, because the paper proposes no trade, and a poor forecast only means larger errors for its user. The paper explains instead where the memory
comes from: "agents with different time horizons perceive, react to, and cause different types of volatility components" (p. 178). Dealers act within
the day, others weekly, pension funds less often.

Funds that hold their risk constant could use the forecast. [Bollerslev and others (2018)](https://doi.org/10.1093/rfs/hhy041) value a model built on
this one at 0.48% of wealth per year against a fixed risk estimate, but at 0.08% against a plain 21-day average. Option traders would need a forecast
better than the one already in the price, and we did not compare the two. Buyers of protection against volatility do lose on average, and "are willing
to suffer a negative average excess return to hedge away upward movements" of variance (Carr and Wu, [2004
draft](https://econwpa.ub.uni-muenchen.de/econ-wp/fin/papers/0409/0409015.pdf), p. 3). Whether a better forecast earns this is open, since we tested
no trading result.

## What Lean proves

Three groups of traders are enough to make a market look as if it had a long memory. Each group reacts to volatility at its own horizon and to what it
expects of the next longer one. If news and errors cannot be foreseen, the expected volatility of tomorrow is a constant plus three weights on the
averages. These are equations (6) to (8) of the paper, and [`Har.lean`](Har.lean) proves them. Suppose further that none of the weights is negative
and that their sum *s* is below one. If volatility was above its mean on each of 22 days, the forecast for *k* days ahead keeps at least the share
*s*<sup>*k*</sup> of the smallest of these distances from the mean and at most *s*<sup>*k*/22</sup>, exponent rounded up, of the largest. But over all
later days its distances from the mean have a finite sum, so this is no true long memory, as the paper says (p. 184). Lean does not show that such
traders exist.

In this model the shift of weight means that a wild month is forgotten sooner, while a single wild day still adds about as much as before.
[`HarOutcome.lean`](HarOutcome.lean) proves that what one wild day adds to all later forecasts depends only on the sum of the weights. It is
*s*/(1 − *s*) times the size of that day, 14.5 times with the weights of the sample and 14.7 times with the later ones. After a wild month it also
matters how old the days are that carry the weight. They became younger, so the total fell from at least 65 to at most 41 days' worth. Twenty days
later at least 70% of the distance from the mean is left with the old weights (with [yesterday alone](results/memory.csv) it would be 0.36%), and at
most 60% with the later ones. This fits the main number, which held, and the smaller two-week saving, which may be chance, but Lean derives neither.
It takes the estimated weights as exact.

## Deviations and limits

- Known before the design: HAR is a common yardstick, so failure was unlikely. Bollerslev, Patton and Quaedvlieg remark that yesterday alone had a
  lower mean squared error in moving-window forecasts of the S&P 500 to 2013. We had seen five values of October 2026 and, in [another
  paper](https://arxiv.org/abs/2602.19732), that the monthly weight is rarely significant in stocks since 2015, so its fall was no surprise. We knew
  of the crises and the end of the franc's cap. None of this guided a choice. The idea itself had been public in a
  [draft](https://doi.org/10.2139/ssrn.626064) since 2004.
- The main number is an R². A crisis raises it, and it does not fall if every forecast is wrong by the same amount. Option prices may forecast better.
- A violent week is missing: the fund's file does not contain 5 to 9 February 2018. The E-mini futures have it, but they end in May 2023 and lack
  other days. They give 75.8% explained and 25.0% saved. Filling the gap from them hardly moves our two shares, but turns the zero of 2017 to 2022
  into a small saving (our own check).
- We use a fund instead of the futures and five-minute returns instead of every trade. The paper's data for bonds and the franc end in 2003, while
  ours begin in 2011 and 2008.
- Errors are added up by quarter, because every forecast rests on the last 1,000 days. In simulated data without any change, errors by day report a
  fall in 12% to 15% of the cases, errors by quarter in 3% ([test](../../tests/papers/test_har_volatility.py)).
- The memory of the ARFIMA is estimated from the whole sample (to July 2007), as in the paper. Unlike the paper, we move a forecast outside the range
  of the last 1,000 days to its edge.
