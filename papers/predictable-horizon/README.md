# How far ahead does an order book see?

Lucchese, Pakkanen and Veraart (2024), [The short-term predictability of returns in order book markets](https://doi.org/10.1016/j.ijforecast.2024.02.001),
*International Journal of Forecasting* 40(4), 1587–1621. The publisher's open copy refuses programs, so we read the
[third draft](https://arxiv.org/abs/2211.13777v3) of October 2023; pages are its pages. The first draft is from November 2022. We found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2019-01 to 2020-01 |
| **Longest horizon at which the book beats a forecast of no change**, average price changes | 3.89 |
| The same in seconds, seconds | 11.0 |
| What order flow at ten levels foresees of the next second's move beyond flow at the best price, points of R² |  |
| What a waiting order loses when the forecast points against it, compared with one that it favours, basis points per fill, ten seconds later |  |
| Profit of an order at the market 0.1 second after a strong forecast, held for ten seconds, basis points per round trip |  |
| Change of the share of the next second's move that the book foresees, % per year |  |

\* the 95% interval excludes “no effect”.

![Longest horizon at which the book beats a forecast of no change over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

The authors train deep networks on the order books of ten Nasdaq stocks in 2019 and ask for how many updates of the book these forecast the price better than a
forecast without information. For most stocks this holds for 50 updates, for one for 300, and not beyond (Table 4, p. 19). Changes of the waiting orders (*order
flow*) and waiting sizes are better inputs than raw books, and ten price levels better than one (Table 5, p. 19). The end tells a trader how much time he has.

**In price changes and seconds.** With the updates and price changes per day of Table 1 (p. 14) the last horizons are 1.5 to 7.3 average price changes away, 3.89 on
average. Kolm, Turiel and Westray ([2023](https://doi.org/10.1111/mafi.12413)) found about two for Nasdaq stocks. In seconds they are 0.6 to 39, 11.0 on average. The
paper says "a few milliseconds to nearly half a second" (p. 22), but by its Table 1 a *single* update takes 0.02 to 0.47 seconds on average (`results/paper.csv`).

## Reproduction

The paper's messages are sold. We use eight crypto futures of Bybit, seen every 0.1 second, and simpler models: ridge regressions on flow, trades, past moves and
waiting sizes, and a small network whose first layer is random. They are fitted on the four sampled days before (at the start on two or three). The test is the paper's, a
*model confidence set*: it throws out the worst model until the rest cannot be told apart. The horizon ends where it no longer throws out "no change" (99% level).
The table shows eight development days, February to June 2023. "Foreseen" is the share of the squared moves that the forecast of all predictors explains out of sample.

<!-- table limits -->
| Contract | Price step, bp | Price changes a second | Seconds ahead | Price changes ahead | Foreseen of 1 s % | of 10 s % | Half-life, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BTCUSDT | 0.075 | 0.34 | 208 | 33.1 | 6.64 | 5.80 | 25.4 |
| ETHUSDT | 0.057 | 0.35 | 140 | 27.3 | 6.26 | 5.77 | 27.3 |
| XRPUSDT | 2.31 | 0.090 | 106 | 5.32 | 4.70 | 6.37 | 51.1 |
| DOGEUSDT | 1.23 | 0.30 | 133 | 11.9 | 4.47 | 5.23 | 52.8 |
| LTCUSDT | 1.09 | 0.21 | 90.0 | 17.7 | 5.53 | 6.61 | 35.4 |
| ETCUSDT | 2.46 | 0.12 | 241 | 10.2 | 4.73 | 8.06 | 120 |
| ROSEUSDT | 3.74 | 0.40 | 65.6 | 12.1 | 2.85 | 3.45 | 35.2 |
| ENJUSDT | 12.4 | 0.044 | 690 | 8.23 | 2.86 | 8.73 | 232 |
| Average | 2.92 | 0.23 | 209 | 15.7 | 4.75 | 6.25 | 72.3 |
| Paper, 10 stocks |  |  | 11.0 | 3.89 |  |  |  |
<!-- /table -->

- **On these days the claim holds, and the book sees further:** 15.7 average price changes and 209 seconds, against 3.89 and 11.0 in the paper. But the windows differ too, 23
  hours of a day here and 11 single weeks there. The amount of data alone moves the end (second theorem below); we cannot tell in which direction it does so here.
  Compared with the moves of half a day later, the same forecasts have a horizon of 0: the test does not find what is not there.
- **Another input is best** (`results/curve.csv`). Waiting sizes at five levels foresee 3.9% of the squared moves of the next second, order flow at ten levels 2.9%; in the paper
  order flow was among the best models most often. Flow at one level reaches 2.4%, all predictors together 4.8%, the network 5.0%: curved functions add little.

## After the sample

TODO after opening

## Can it be traded?

The paper leaves open "whether the predictability identified in this paper is actually tradable" (p. 22). We test the simplest rule: when the ten-second forecast is
in its strongest tenth, an order of 10,000 dollars comes 0.1 second later, walks through the book, stays ten seconds and pays the fee of a regular client twice.
TODO after opening

## Who pays

**In the authors' view.** They name no loser. The forecast "might still help some market players, such as market makers, to gauge the direction of the market and
adjust their quotes accordingly" (p. 23). Then those pay who leave a quote standing against the forecast: it should lose more after its fill than one that is favoured.
**In the data.** On the development days this holds for an order that the first trade at its price fills. Under the three other rules for a fill the sign turns, by 0.16
basis points: orders against the forecast are filled three times as often, but lose no more per fill (`results/waiting.csv`). We test the first rule; the others stay visible.
**Why they accept it. What changed.** TODO after opening

## What Lean proves

[`PredictableHorizon.lean`](PredictableHorizon.lean) describes a price that moves in unrelated steps. The book of now says nothing about those after its *reach*.

1. **The share falls, the forecast does not.** Beyond the reach the best forecast stays the same, while the squared move grows with every step. So the share that
   is foreseen falls like one over the horizon. It is never zero if the book knows anything about the move up to its reach.
2. **The end that a test finds is made by noise.** If the forecast is a direction of fixed size, a t-test rejects "no change" up to a horizon that is proportional to the
   squared forecast and grows with the number of windows. So Table 4 of the paper shows how far its data could tell, not where the forecast ends.
3. **When a taker can gain.** Some rule that holds at least to the reach of the book earns money after costs exactly when the known part of the move is sometimes
   larger than the cost of a round trip. Holding longer changes nothing.

Not shown: that real steps are unrelated and of equal size, or how large the known part is. The second theorem also needs unrelated windows and the best forecast.

## Deviations and limits

- **Another clock, other units.** Several updates or price changes inside 0.1 second are one for us. Moves and flows are divided by their typical size in the last hour.
- **Simpler models, another loss.** The paper forecasts the chances of up, down and unchanged, we the move itself with squared errors. A better model could see further.
- **Our count of the paper.** The end is the last horizon of the first unbroken run in the dark shade of Table 4 (p below 0.01); XRAY at 50 updates is printed as 0.01 but light.
  Our own runs must begin at one of the first four horizons, like all of theirs. Our first version allowed only two, which would have given QRTEA a zero; we changed it before the opening.
- **An easy zero and a coarse grid.** A horizon cannot be negative, so "above zero" says little: compare its size with the paper's and with "by chance" in `results/contracts.csv`. From 60
  seconds the next steps are 300, 900 and 3,600, so a few days carry the average in seconds, and another seed of the bootstrap moves the main number by up to a sixth.
- **Chosen by us:** a bootstrap of the hours in blocks of two; predictors cut at five times their typical size; the penalty by leaving out one earlier day at a time.
- **Known when the design was written:** the development days, where the forecast earned 1.6 basis points and the book alone took 6.3; and later days of our study of
  [order flow](../order-flow-imbalance), where a forecast was worth far less than two fees. "Ten levels" was first the count of Table 5, which says little for models that contain each other.
