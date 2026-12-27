# How far ahead does an order book see?

Lucchese, Pakkanen and Veraart (2024), [The short-term predictability of returns in order book
markets](https://doi.org/10.1016/j.ijforecast.2024.02.001), *International Journal of Forecasting* 40(4), 1587–1621. We read the [third
draft](https://arxiv.org/abs/2211.13777v3) of October 2023, and pages are those of this draft (the first one is from November 2022). We found no code.

> **Summary.** The order books of eight crypto futures beat a forecast of no change up to 72 seconds ahead, on average over 86 days from June 2023 to
> December 2026. That sounds like a lot until you ask how much they see: 5.1% of the squared move of the next second, 3.5% over ten seconds, 1.2% over
> a minute and almost nothing after five minutes. In the paper's ten Nasdaq stocks (2019) it was about 11 seconds on average by our calculation, but
> those data aren't free. We can't show that the next second became harder to predict over the years, while the part of a ten-second move that the
> book predicts fell to about half after 2023. None of this can be traded with market orders, because the signal brings 1.03 basis points and the
> trade costs more than twenty. The losers are owners of orders that wait on the wrong side of the forecast. At the front of the queue they lose 1.12
> basis points more per fill than if the forecast favoured them, while under our three other rules for fills the difference, 0.23 to 0.24, may be
> chance.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2019-01 to 2020-01 | 2023-06 to 2026-12 |
| **Longest horizon at which the book beats a forecast of no change**, average price changes | 3.89 | 28.5 (7.3)\* |
| The same in seconds, seconds | 11.0 | 72.0 (4.6)\* |
| What order flow at ten levels foresees of the next second's move beyond flow at the best price, points of R² |  | 0.37 (7.2)\* |
| What a waiting order loses when the forecast points against it, compared with one that it favours, basis points per fill, ten seconds later |  | 1.12 (6.9)\* |
| Profit of an order at the market 0.1 second after a strong forecast, held for ten seconds, basis points per round trip |  | 1.03 (13.8)\* |
| … the same after trading costs |  | −21.8 (−12.3)\* |
| Change of the share of the next second's move that the book foresees, % per year |  | −4.18 (−0.7) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 731% of the published one (95% interval 495% to 968%). It comes from another market or period, so a difference need not be decay.

![Longest horizon at which the book beats a forecast of no change over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`bbc0532`](https://github.com/SamoraDC/AlphaOnTrial/blob/bbc05322f6/papers/predictable-horizon/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

For how many updates of the book can you still say something about the price? The authors train deep neural networks on the order books of ten Nasdaq
stocks in 2019 and compare them with a forecast without information. For most stocks the networks win up to 50 updates ahead, for one up to 300, and
not beyond (Table 4, p. 19). The input matters too. Changes of the waiting orders (*order flow*) and waiting sizes work better than raw books, and ten
price levels better than one (Table 5, p. 19).

Updates are an awkward clock for a trader, so we converted them with Table 1 (p. 14). The last horizons are then 1.5 to 7.3 average price changes
away, 3.89 on average, or 0.6 to 39 seconds, 11.0 on average. Kolm, Turiel and Westray ([2023](https://doi.org/10.1111/mafi.12413)) found about two
price changes for Nasdaq stocks. The paper itself speaks of "a few milliseconds to nearly half a second" (p. 22), but by its Table 1 a *single* update
already takes 0.02 to 0.47 seconds (`results/paper.csv`).

## Reproduction

In our market the book sees further than in the paper's. The stock data are sold, so we used Bybit's [eight
perpetuals](../../docs/EXCHANGES.md#days-contracts-and-orders), with a book every 0.1 second, and simpler models: ridge regressions on flow, trades,
past moves and waiting sizes, and a small network, all fitted on the four sampled days before. The test is the paper's *model confidence set*. It
throws out the worst model again and again until the rest can't be told apart, and the horizon ends where it no longer throws out the forecast of "no
change" (99% level). When we say that the book explains a part of a move, and when the tables say *foreseen*, we mean the share of the squared moves,
out of sample.

In the first half of 2023, nearly all of it development days, that gave 214 seconds or 17.3 average price changes, against 11.0 and 3.89 in the paper.
The gap is hard to interpret. Our test has 23 hours of a day where theirs has 11 single weeks, and the amount of data alone moves the end of the
horizon (see the second theorem below). At least the test doesn't find what isn't there: when we compared the same forecasts with the moves of half a
day later, the horizon was 0.

A different input works best here. Waiting sizes at five levels are among the best models in 47% of the cases and order flow at ten levels in 8.7%,
while the two nearest models of the paper are about equally good, 84% and 89% ([later days](results/models.csv)). Deeper levels help in both markets.
With flow at ten levels we predict 0.37 points more of the next second than with flow at the best price (0.25 to 0.49). A network adds little: with
all predictors it explains 5.3% of the next second, and a ridge regression 5.1%.

## After the sample

On the 86 later days the book beats "no change" for 72 seconds (35 to 109), or 28.5 price changes (19.3 to 37.6). The verdict *present* says little
here. It only means that the horizon is above zero, and a horizon cannot be negative anyway. Compare it with the 3.89 in the paper instead, and with
the 0 that chance gives.

The forecast is best for one to two seconds and then wears off ([table](results/curve.csv)). It explains 5.1% of the squared moves of the next second,
3.5% of ten seconds, 1.2% of a minute, 0.23% of five minutes and [nothing](results/curve_long.csv) of fifteen. After 28 seconds the share is down to
half of its peak, in Ether after 6 and in ENJ after 104. A minute ahead "no change" is still beaten in 51% of the cases (a case is one contract on one
day), five minutes ahead in 12%. The forecast reaches further where the price step is large, 167 seconds against 59, but that group is mostly ENJ
([table](results/steps.csv)).

Over the years the next second stayed predictable, but the information in the book is used up sooner:

<!-- table calendar -->
| Half-year | Days | Price changes ahead | Seconds ahead | … by chance | Foreseen of 1 s % | of 10 s % | Move after a forecast, bp | After regular fees, bp | Half-life, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023, first half | 11 | 17.3 | 214 | 0 | 4.71 | 6.36 | 1.73 | −17.1 | 80.4 |
| 2023, second half | 13 | 24.4 | 136 | 0 | 4.53 | 6.34 | 1.51 | −17.9 | 62.0 |
| 2024, first half | 12 | 25.2 | 47.2 | 0 | 5.23 | 2.98 | 1.13 | −17.5 | 12.8 |
| 2024, second half | 12 | 36.6 | 62.8 | 0 | 5.93 | 3.34 | 1.11 | −18.3 | 12.9 |
| 2025, first half | 12 | 52.3 | 74.1 | 0 | 6.17 | 3.09 | 1.35 | −20.7 | 9.86 |
| 2025, second half | 12 | 19.2 | 36.8 | 0 | 5.78 | 2.99 | 1.28 | −22.0 | 10.7 |
| 2026, first half | 12 | 23.1 | 67.3 | 0 | 4.65 | 2.78 | 1.00 | −24.4 | 13.8 |
| 2026, second half | 12 | 18.7 | 59.3 | 0 | 3.80 | 2.60 | 1.01 | −32.5 | 18.8 |
<!-- /table -->

*The first line contains the ten development days; the first two of these days have no forecast, the first six no trade. "By chance": the same
forecasts against the moves of half a day later. "Half-life": seconds until the average curve has fallen to half of its peak.*

For the next second the share stays between 3.8% and 6.2%. It is lowest at the end, but we can't show a fall: the change per year is −4.2% of its
average (interval −18.3 to 9.9). Ten seconds are another story. The share was above 6.3% in both halves of 2023 and at most 3.4% in every half-year
since, and the half-life went from 62 seconds in late 2023 to between 10 and 19. Since both halves of 2023 agree, one lucky half-year can't explain
everything. Still, we chose no test of this in advance, so read it as a description.

The horizon shrank as well, but only on the clock. It was 136 seconds in late 2023 and has been between 37 and 74 since. In price changes we see no
such fall. The price changes more often than in 2023, and as far as these wide intervals can tell, the forecast reaches as many price changes ahead as
before.

None of this measures a decay from the paper's 3.89, because that is another market. All our days also come after the first draft of 2022, so there is
no split at publication.

## Can it be traded?

Not with market orders. When the ten-second forecast is in its strongest tenth, a round trip gains 1.03 basis points at mid-prices, pays 11.8 to walk
through the book and then two [fees](../../catalogue/fees.csv) of 5.5 or 6. That leaves −21.8 (interval −26.0 to −17.6), or −14.7 with the best public
fees. The rule is the simplest one. It sends a market order of 10,000 dollars, meets the book 0.1 second after the forecast and closes in the same way
after ten seconds. The paper itself leaves open "whether the predictability identified in this paper is actually tradable" (p. 22).

No single contract comes close, since in each of them the fees alone exceed the move. Bitcoin has the cheapest book, 0.11, but also the smallest move,
0.69, and ends at −10.6 after fees. ROSE and ENJ move more, 1.6 and 2.1, but there 10,000 dollars is a large order and pays 38 and 39 to walk through
the book ([table](results/contracts.csv)). An order that is a full second late gains only 0.59 ([table](results/delay.csv)), and [our study of
delay](../exploratory-latency) shows how little a slower trader catches. Holding longer doesn't help either. After an hour the average move is 1.5
([table](results/horizon.csv)). For Nasdaq stocks Briola, Bartolucci and Aste ([2024](https://arxiv.org/abs/2403.09267), abstract only) also find that
a good forecast is not yet a signal to act on.

This rejects trading with market orders and not every use of the forecast. A faster or better model with fees near zero or a rebate, or a first place
in the queue, could change the answer.

## Who pays

The authors name no loser. They write that the forecast "might still help some market players, such as market makers, to gauge the direction of the
market and adjust their quotes accordingly" (p. 23). If so, the losers are the makers who leave a quote standing against the forecast. We simulated
them: a buy and a sell order wait for a second at the best prices, and we look at the price ten seconds after the fill. The public data don't show the
place in the queue, so we use four rules for the fill and get four answers:

<!-- table waiting -->
| Rule for the fill | Forecast for it, bp | Forecast against it, bp | Difference | t | Filled, for % | Filled, against % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| front | −0.021 | −1.14 | 1.12 | 6.88 | 20.9 | 27.4 |
| middle | −1.61 | −1.84 | 0.23 | 2.14 | 8.28 | 16.4 |
| back | −1.62 | −1.85 | 0.24 | 2.19 | 8.23 | 16.3 |
| through | −1.68 | −1.92 | 0.24 | 2.33 | 8.04 | 15.8 |
<!-- /table -->

*Profit in basis points per fill, before fees. "Front": filled by the first trade at its price; "back": filled after all orders that came before it;
"middle": an estimate between these two; "through": filled only when the price passes it.*

The place in the queue decides. At the front, an order that the forecast points against loses 1.12 basis points more than one that it favours. Under
the other rules the gap is 0.23 to 0.24 and may be chance: the interval of our test still includes zero there, and on the development days the gap had
the opposite sign. The order against the forecast is also filled more often, up to twice as often.

The taker isn't the winner either. A regular client who hits the quote pays 5.5 in fees, more than the trade gains. The exchange earns from both. All
of this comes from simulated orders, but [realized spreads](../realized-spread-term) of real trades on the same days say the same: the side that waits
loses.

We don't see who these makers are, so we can only guess why they go on waiting. For some it may simply cost less. An order that is first in the queue
but against the forecast costs 1.14 and a fee of 2, while a market order costs a fee of 5.5 and the way through the book ([the same
study](../realized-spread-term) measures the saving). Others may not get out in time, because half of the move of the next ten seconds has already
happened after one second ([table](results/horizon.csv)). One thing we did measure: reading the book doesn't make a dealer rich. Even the favoured
order at the front ends at −0.02 before fees. With real orders on Binance, Albers and others ([2025](https://arxiv.org/abs/2502.18625), abstract only)
find that orders which are more likely to be filled earn worse returns afterwards, and our [maker who reads the queues](../imbalance-market-making)
loses at the end of the queue.

The loser is probably still there, since the next second can still be predicted. Only the time for which the information is useful has shrunk, and the
authors named a possible reason in advance: "if many traders exploit the same inefficiencies, this might erode all predictive power above the lowest
tradable latencies" (p. 23). Two changes would fit. The price now changes more often per second, as it would if faster dealers reacted sooner to news.
And the [lowest fee for a market order](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) fell from 3 basis points in March 2023 to 1.8 in August
2024 and 1.25 in December 2026, which makes smaller forecasts worth a trade for the largest traders, who may use them up. Finer price steps are a
weaker candidate. ENJ and ETC got them in late 2023, and in Nasdaq stocks the queues say more about the next move where the step is large (Gould and
Bonart, [2015](https://arxiv.org/abs/1512.03492), abstract only), but Bitcoin's ten-second forecast faded without such a cut. Faster connections came
long after the fall. None of these changes is shown to be the cause.

## What Lean proves

Take a book that tells you something about the next few steps of the price and nothing about the steps after them. If you look further ahead, your
forecast stays as good as it was, but the move that it has to explain keeps growing. So the share that it explains falls like one over the horizon.
[`PredictableHorizon.lean`](PredictableHorizon.lean) proves this for a price that moves in unrelated steps. Between one and five minutes our curve
looks like it: five times the horizon, a fifth of the share (1.2% to 0.23%). At fifteen minutes less is left than the theorem says, but the theorem is
about the best possible forecast, and our fitted model is not that.

The second theorem is a warning about every horizon that is measured with a test. If the forecast is a direction of fixed size, a t-test can be
expected to reject "no change" up to a horizon that grows with the squared forecast and with the number of windows. Real forecasts differ in size (our
rule trades the strongest tenth), so for them this is only a simplified picture. If it holds, Table 4 of the paper shows how far ahead its data could
detect a forecast, not where the forecast ends.

The third is for takers who decide from the present book and hold for a fixed time, at least until the book has nothing more to say. They can earn
money after costs if, and only if, the known part of the move is sometimes larger than the cost of a round trip, and holding longer changes nothing.
None of the three shows that real steps are unrelated and of equal size, or how large the known part is.

[`PredictableHorizonOutcome.lean`](PredictableHorizonOutcome.lean) asks how much of the move a trader must predict, whatever the shape of the
forecast. With the same amount traded in at least a tenth of all moments, they can only gain if the explained share times the average squared move is
larger than a tenth of the squared cost. The book explains 3.5% of our ten seconds, and our cost is the sum of 1.03 and 21.8. So the typical move of
ten seconds (the square root of the average square) would have to be above 38 basis points. Its real size is not in our tables.

A better model would have a long way to go. A forecast that brings twenty times the gain must explain four hundred times as much of the squared move.
So even a book that knew the whole move would bring this rule less than 6 basis points, and for Bitcoin less than 4 against a cost above 11. This
assumes that the stronger forecast has the same shape, and our shares and costs are averages over different contracts. The theorem speaks of the best
possible forecast. Ours comes from a simple model, so the true limit may lie lower.

## Deviations and limits

- Known before the design: the development days, on which the gap had the opposite sign under the three other rules for a fill, and later days of our
  study of [order flow](../order-flow-imbalance), where a forecast was worth far less than two fees.
- One error was found after the opening and not corrected. When we compute the typical size of a move, seconds without a book count as a move of zero.
  On 21 August 2025 the file begins at 02:14, so in its first minutes the size was far too small. This spoils Bitcoin's forecasts on that day and the
  next four sampled ones, one contract in eight on 5 of 86 days. On balance it makes the book look worse.
- The grid of horizons is coarse. After 60 seconds come 300, 900 and 3,600, so a few days with long horizons dominate the average in seconds. On the
  development days another seed of the bootstrap, which redraws the hours at random, moved the main number by up to a sixth. On the later days a
  separate program written in review, with two other seeds, hardly moved it.
- Our clock, models and loss differ from the paper's. Several updates within 0.1 second count as one for us. The paper forecasts the chances of up,
  down and unchanged, while we forecast the move itself and measure squared errors.
- The horizons of the paper are our count. We take the last horizon of the first unbroken run in the dark shade of Table 4 (p below 0.01). XRAY at 50
  updates is printed as 0.01, but in the light shade. Our own runs must begin at one of the first four horizons, as all of theirs do. The first
  version allowed only the first two, which we changed before the opening.
- Some settings are our own choice. Moves and flows are divided by their typical size in the last hour, the bootstrap draws hours in blocks of two,
  predictors are cut at five times their typical size, and the penalty of the regressions comes from leaving out one earlier day at a time.
