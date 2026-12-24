# Do three averages of past volatility still forecast the next days?

Corsi (2009), [A Simple Approximate Long-Memory Model of Realized Volatility](https://doi.org/10.1093/jjfinec/nbp001),
*Journal of Financial Econometrics* 7(2), 174–196: the source of all published numbers, not free to read. The author's
[PhD thesis](https://susi.usi.ch/usi/documents/317904) (2005, chapter 3) has the model; [his page](https://people.unipi.it/fulvio_corsi/pubblicazioni/) has no code.

> **Resumo.** TODO after opening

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **107%** of the effect in the sample (95% interval 80% to 149%). The drop is −4.63 (t = −0.54, p = 0.70).
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall (95% interval 28.1 to never).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 15.9. The loss of half of it would show as a drop with probability 97%, and as *decayed* less often, since it must also stay above zero.

![Variation of tomorrow's volatility explained, S&P 500 over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Volatility lasts: a turbulent day is followed by others for weeks and months. Models with true long memory capture this, but they
are hard to estimate. Corsi replaces them by a regression on three averages, the volatility of the last day, the last 5 days and the
last 22 days: the heterogeneous autoregressive model, HAR. For S&P 500 futures it explained 69.6% of the variation of the next
day's volatility. Two weeks ahead its average error was 39.3% below that of a model with yesterday alone, the AR(1), and as small as
that of a long-memory model, the ARFIMA. The Swiss franc and Treasury bonds showed the same pattern (Table 5).

## Reproduction

The paper uses every trade of the futures from 1990 to 2007, which is not public. We use the S&P 500 fund SPY from 1996, with
volatility from five-minute returns by the [Risk Lab](https://dachxiu.chicagobooth.edu/#risklab) of Dacheng Xiu, University of Chicago.
A model needs 1,000 days before its first forecast. We find 68.1% explained against 69.6%, and 38.0% of the error saved against 39.3%.

<!-- table horizons -->
| Forecast | Explained %, paper | Explained %, ours | Explained %, later | Saved %, paper | Saved %, ours | Saved %, later | ARFIMA (HAR = 100), paper | ARFIMA (HAR = 100), ours | ARFIMA (HAR = 100), later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Tomorrow | 69.6 | 68.1 | 72.7 | 7.27 | 11.9 | 5.87 | 112 | 100 | 103 |
| Days 5 to 10 | 69.8 | 69.3 | 52.0 | 37.0 | 41.7 | 20.6 | 107 | 93.9 | 101 |
| Days 10 to 20 | 62.7 | 62.9 | 35.7 | 39.3 | 38.0 | 20.4 | 102 | 94.4 | 99.1 |
| Days 1 to 10 |  | 77.4 | 65.6 |  | 42.3 | 21.1 |  | 93.9 | 102 |
<!-- /table -->

*Explained: share of the variation that HAR forecasts (R2). Saved: how much smaller its average error is than the AR(1)'s. ARFIMA: its
error, below 100 is better than HAR. [All errors](results/accuracy.csv).*

- **Most of the first number is plain persistence.** The AR(1) alone explains 63.7% of tomorrow (64.0% in the paper). So the main
  verdict will mostly say whether volatility still lasts. The test of the paper's own idea is the error saved two weeks ahead.
- **That saving is not certain even in the sample.** It was 15% until July 2002 and 50% in the five years after, when volatility
  fell from 18.8 to 10.9 and the AR(1) kept expecting its old average ([table](results/years.csv)). With so few independent quarters
  its t of 2.8 would have to pass 3.2. So no automatic verdict will call it alive later ("nothing to follow"): read the interval.
- **"Two weeks ahead" means days 10 to 20**, by equation (12): HAR explains 62.9% there, as in the paper, but 77.4% for days 1 to 10.
- **The long-memory model does a little better here** beyond tomorrow, and a little worse in Table 5; the paper calls the two
  comparable. A draw is not an effect that can be there or not, so it is only in the table.
- **Other measures of the same volatility agree** ([table](results/series.csv)). With the futures of Bollerslev, Patton and Quaedvlieg
  ([2016](https://doi.org/10.1016/j.jeconom.2015.10.007)) the three weights are 0.37, 0.33 and 0.23; Table 2 has 0.372, 0.343 and 0.224.

## After the sample

TODO after opening

## Who pays

**In the authors' view** nobody does: the paper proposes no trade. It explains where the memory comes from: "agents with different
time horizons perceive, react to, and cause different types of volatility components" (p. 178). Dealers act within the day, others
rebalance every week, pension funds and insurers less often. The weights of the week and the month measure the two slower groups.

**In the data** TODO after opening

**Why they accept it.** There is no loss to accept: what lasts is the size of the moves, not their direction. *This is our reasoning.*

**What changed** TODO after opening

## What Lean proves

[`Har.lean`](Har.lean) proves equations (6) to (8), the step from the story to the regression. Three groups of traders react to the
volatility seen at their own horizon and to what they expect of the next longer one. If news and measurement errors cannot be
foreseen, the expected volatility of tomorrow, given all that is known today, is a constant plus three weights on the averages.
Let *s* be the sum of the weights, none negative, with *s* below one. If volatility was above its mean for 22 days, the forecast for
*k* days ahead keeps at least the share *s*^*k* of that distance and at most *s*^(*k*/22), exponent rounded up. In the end it returns
to the mean at a geometric rate: no true long memory, as the paper says (p. 184). With our weights 70% of a distance is left after 20
days, against 0.36% when the model knows yesterday alone ([table](results/memory.csv)). The assumptions are possible together: the
file has a market, without any news, that meets them. It does not prove that such traders exist or that the weights stay the same.

## Deviations and limits

- **Other data.** A fund instead of the futures, 1996 instead of 1990, five-minute returns instead of every trade. The paper's
  bonds and franc end in 2003, public data for them begin in 2011 and 2008. As in the chart of the source, zeros are missing days and
  values above 300% a year are cut, which may touch the franc in January 2015. The data are for research use.
- **Errors.** Every forecast rests on the last 1,000 days, so neighbouring days are not separate evidence. Errors are added up by quarter
  before each test. In made-up histories where nothing changes, single days called the later years worse in 12% to 15% of the cases
  instead of 5%; quarters give 3% ([test](../../tests/papers/test_har_volatility.py)), at the price of wide intervals. In short windows
  volatility moves less, so the share explained is lower even if the model is as good as before.
- **The rivals.** One parameter of the ARFIMA comes from the whole sample, as in the paper, so there it knows a little of the future;
  later years do not change it. A forecast outside the range of the last 1,000 days is moved to its edge, which the paper does not do.
- **Known when the design was written.** The model is a common yardstick, so a complete failure was unlikely. Bollerslev, Patton and
  Quaedvlieg remark that from 1997 to 2013 an autoregression had a lower mean squared error than HAR. We saw five daily volatilities
  of October 2026 on the page of the Risk Lab, and in the paper of another [archive](https://arxiv.org/abs/2602.19732) how often HAR
  weights are significant from 2015 to 2026. The crises of 2008 and 2020 and the end of the franc's cap on 15 January 2015 are common
  knowledge. None of this was used for a choice. The idea circulated as a [working paper](https://doi.org/10.2139/ssrn.626064) since 2004.
