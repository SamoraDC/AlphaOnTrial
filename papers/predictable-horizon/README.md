# How far ahead does an order book see?

Lucchese, Pakkanen and Veraart (2024), [The short-term predictability of returns in order book markets](https://doi.org/10.1016/j.ijforecast.2024.02.001), *International Journal of Forecasting* 40(4), 1587–1621. We read the [third draft](https://arxiv.org/abs/2211.13777v3) of October 2023; pages are its pages. The first draft is from November 2022. We found no code.

> **Summary.** The paper asks how far ahead an order book helps to forecast the price. In its ten Nasdaq stocks (2019) the answer is about 11 seconds
> on average, by our calculation; those data have to be bought. In eight crypto futures of Bybit, on 86 days from June 2023 to December 2026, the book
> saw further, 72 seconds on average, but it does not see much. It foresees 5.1% of the (squared) move of the next second, 3.5% of the move of ten
> seconds, 1.2% of that of a minute and almost nothing after five minutes. Over the years no fall is shown for the next second, but the foreseen part
> of ten seconds fell to about half after 2023. The forecast cannot be traded with market orders: the signal brings 1.03 basis points (hundredths of
> 1%) and the trade costs more than twenty. The loser is the owner of an order that waits on the wrong side of the forecast. If they are first in the
> queue, they lose 1.12 basis points more per fill than if the forecast favoured them; under our three other rules for fills the difference, 0.23 to
> 0.24, may be chance.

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

\* the 95% interval excludes “no effect”.

- Size against the published number: 731% (95% interval 495% to 968%). Another market or period is used, so a difference may come from the market and not from time.

![Longest horizon at which the book beats a forecast of no change over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `bbc0532` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

The authors train deep neural networks on the order books of ten Nasdaq stocks in 2019. They ask how many updates of the book ahead these networks
still forecast the price better than a forecast without information. For most stocks this holds for 50 updates, for one for 300, and not beyond (Table
4, p. 19). Changes of the waiting orders (*order flow*) and waiting sizes are better inputs than raw books, and ten price levels better than one
(Table 5, p. 19).

**In price changes and seconds.** Table 1 (p. 14) allows us to convert these updates. The last horizons are then 1.5 to 7.3 average price changes
away, 3.89 on average, or 0.6 to 39 seconds, 11.0 on average. Kolm, Turiel and Westray ([2023](https://doi.org/10.1111/mafi.12413)) found about two
price changes for Nasdaq stocks. The paper says "a few milliseconds to nearly half a second" (p. 22), but by its Table 1 a *single* update takes 0.02
to 0.47 seconds (`results/paper.csv`).

## Reproduction

**The claim holds in another market, and the book sees further there.** The paper's data have to be bought. We use eight crypto futures of Bybit,
whose books we see every 0.1 second, and simpler models: ridge regressions (weighted sums whose weights are kept small) on flow, trades, past moves
and waiting sizes, and a small network, fitted on the four sampled days before. The test is the paper's *model confidence set*. It throws out the
worst model again and again until the rest cannot be told apart. The horizon ends where the test no longer throws out the forecast of "no change" (99%
level). "Foreseen" is the share of the squared moves that the forecast explains out of sample.

- **Further:** the first half of 2023 gave 17.3 average price changes and 214 seconds, against 3.89 and 11.0. The windows of the test differ too, 23
  hours of a day here and 11 single weeks there, and the amount of data alone moves the end of the horizon (second theorem below). As a check we
  compared the same forecasts with the moves of half a day later. The horizon is then 0, so the test does not find what is not there.
- **Another input is best.** Waiting sizes at five levels are among the best models in 47% of the cases, order flow at ten levels in 8.7%; in the
  paper the two nearest models are about equally good, 84% and 89% ([later days](results/models.csv)). All predictors together foresee 5.1% of the
  next second in a ridge regression and 5.3% in the network, so nonlinear functions add little.
- **Deeper levels help, as in the paper:** flow at ten levels foresees 0.37 points more of the next second than at the best price (0.25 to 0.49).

## After the sample

**The book beats "no change" for 72 seconds (35 to 109), or 28.5 price changes (19.3 to 37.6), but foresees little.** The verdict *present* only means
that the horizon is above zero, and a horizon cannot be negative. So compare it with the 3.89 in the paper and with the 0 that chance gives. All our
days come after the first draft of 2022, so there is no split at publication. Two kinds of fading must be kept apart.

**Within the day** the forecast is best for one to two seconds and then wears off ([table](results/curve.csv)). The book foresees 5.1% of the squared
moves of the next second, 3.5% of ten seconds, 1.2% of a minute, 0.23% of five minutes and [nothing](results/curve_long.csv) of fifteen. After 28
seconds this share is down to half of its peak, in Ether after 6 and in ENJ after 104. A minute ahead "no change" is still beaten in 51% of the cases
(a case is one contract on one day), five minutes ahead in 12%. Where the price step (the smallest possible price change) is large, the forecast
reaches further, 167 seconds against 59, but that group is mostly ENJ ([table](results/steps.csv)).

**Over the years** the next second stayed predictable, but the information in the book is used up sooner:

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

- **The next second:** 3.8% to 6.2%, lowest at the end. The change per year is −4.2% of its average (interval −18.3 to 9.9): no fall is shown.
- **Ten seconds:** above 6.3% in 2023, at most 3.4% in every half-year since. The half-life went from 62 seconds in late 2023 to between 10 and 19. We
  chose no test of this in advance, so read it as a description.
- **The horizon** fell in seconds, from 136 in late 2023 to 37 to 74, but we see no such fall in price changes. The price changes more often than in
  2023, and as far as these wide intervals can tell, the forecast reaches as many price changes ahead as before.
- **What the numbers can separate.** An effect can fade because the first estimate was lucky, because traders learned of it, because costs changed or
  because the loser left. The paper's market is another one, so we cannot test these explanations against its 3.89. Within our days both halves of
  2023 agree on ten seconds, so one lucky half-year does not explain everything.

## Can it be traded?

**No, and the reason is the size of the gain, not a lack of data.** The paper leaves open "whether the predictability identified in this paper is
actually tradable" (p. 22). We test the simplest rule. When the ten-second forecast is in its strongest tenth, we send a market order of 10,000
dollars, which arrives 0.1 second later, walks through the book and pays the fee of a regular client. The position is closed in the same way after ten
seconds. At mid-prices, halfway between best bid and best ask, a round trip gains 1.03 bp (basis points). It pays 11.8 to walk through the book and
two [fees](../../catalogue/fees.csv) of 5.5 or 6, so −21.8 is left (interval −26.0 to −17.6), and −14.7 with the best public fees. If the order
arrives a second late, the gain is only 0.59 bp ([table](results/delay.csv)).
- **Bitcoin** has the cheapest book, 0.11 bp, and the smallest move, 0.69 bp; after fees −10.6 is left. **ROSE and ENJ** move more, 1.6 and 2.1, but
  there 10,000 dollars is a large order and pays 38 and 39 to walk through the book ([table](results/contracts.csv)). In every single contract the
  fees alone exceed the move.
- **Holding longer does not help.** After an hour the average move is 1.5 bp ([table](results/horizon.csv)). For Nasdaq stocks Briola, Bartolucci and
  Aste ([2024](https://arxiv.org/abs/2403.09267), abstract only) also find that a good forecast is not yet a signal to act on.

## Who pays

**In the authors' view.** They name no loser. The forecast "might still help some market players, such as market makers, to gauge the direction of the
market and adjust their quotes accordingly" (p. 23). If so, the losers are those who leave a quote standing against the forecast.

**In the data** this is shown only for the order that is first in the queue. We simulate a buy and a sell order that wait for a second at the best
prices, and look at the price ten seconds after the fill. The public data do not show the place in the queue, so we use four rules for the fill and
get four answers:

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

An order that the forecast points against loses 1.12 basis points more than one that it favours if it is first in the queue, and 0.23 to 0.24 more
under the other rules. That small gap may be chance: the interval of our test still includes zero there, and on the development days the gap had the
opposite sign. So the place in the queue decides. The order against the forecast is also filled more often, up to twice as often. *Evidence, from
simulated orders.* The other side does not keep this money: a regular client who hits the quote pays 5.5 in fees, more than the trade gains. The
exchange earns from both. [Realized spreads](../realized-spread-term) of real trades on these days say the same: the side that waits loses.

**Why they accept it.**
1. *Waiting is still the cheaper way to trade.* An order that is first in the queue but against the forecast costs 1.14 and a fee of 2; a market order
   costs a fee of 5.5 and the way through the book. *Hypothesis; [the same study](../realized-spread-term) measures the saving.*
2. *They cannot leave in time.* Half of the move of the next ten seconds has already happened after one second ([table](results/horizon.csv)).
   *Hypothesis: we do not see who the traders are.*
3. *Reading the book does not make a dealer rich.* Even the favoured order at the front ends at −0.02 before fees. With real orders on Binance, Albers
   and others ([2025](https://arxiv.org/abs/2502.18625), abstract only) find that orders which are more likely to be filled earn worse returns
   afterwards, and our [maker who reads the queues](../imbalance-market-making) loses at the end of the queue. *Evidence.*

**What changed.** The loser is probably still there, since the next second is still foreseen (*hypothesis*). What shrank is the time for which the
information in the book is useful. The authors named one possible reason: "if many traders exploit the same inefficiencies, this might erode all
predictive power above the lowest tradable latencies" (p. 23). *None of these changes is shown to be the cause.*
- *A busier price.* The price now changes more often per second. Faster dealers who react sooner to news would explain this. *Hypothesis.*
- *Finer price steps.* In our books the step of ENJ was cut between 15 and 30 November 2023, that of ETC in the two weeks after. In Nasdaq stocks the
  queues say more about the next move where the step is large (Gould and Bonart, [2015](https://arxiv.org/abs/1512.03492), abstract only). But
  Bitcoin's ten-second forecast faded without such a cut. *Hypothesis.*
- *Lower fees for the largest traders* ([our list](../../catalogue/fees.csv)): the lowest fee for a market order went from 3 bp in March 2023 to 2.5
  in December 2023, 1.8 in August 2024 and 1.25 in December 2026. With such fees smaller forecasts are worth a trade, so these traders may use them
  up. *Hypothesis.*
- *Speed* came long after the fall. On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced that a message from
  an institution now travels to the exchange and back in 5 milliseconds, down from 30; on [12 November 2026](https://t.me/Bybit_API_Announcements/471)
  its engines had moved to Tokyo. [Our study of delay](../exploratory-latency) shows how little a slower trader catches.

## What Lean proves

[`PredictableHorizon.lean`](PredictableHorizon.lean) describes a price that moves in unrelated steps. The present book says nothing about the steps
after a certain one, its *reach*.
1. **The share falls, the forecast does not.** Beyond the reach the best forecast stays the same, while the squared move grows with every step. So the
   share that is foreseen falls like one over the horizon. Between one and five minutes our curve looks like this: five times the horizon, a fifth of
   the share (1.2% to 0.23%). At fifteen minutes less is left than the theorem says; the theorem is about the best possible forecast, and our fitted
   model is not that.
2. **Noise decides where a test sees the end.** If the forecast is a direction of fixed size, a t-test can be expected to reject "no change" up to a
   horizon that grows with the squared forecast and with the number of windows. Real forecasts differ in size (our rule trades the strongest tenth),
   so for them this is only a simplified picture. If it holds, Table 4 of the paper shows how far ahead its data could detect a forecast, not where
   the forecast ends.
3. **When a taker can gain.** Some rule that decides from the present book and holds for a fixed time, at least to the reach, earns money after costs
   exactly when the known part of the move is sometimes larger than the cost of a round trip. Holding longer changes nothing.

Not shown: that real steps are unrelated and of equal size, or how large the known part is.

**What went wrong.** [`PredictableHorizonOutcome.lean`](PredictableHorizonOutcome.lean) asks how much of the move must be foreseen. First, whoever
trades the same amount in at least a tenth of all moments can only gain if the share foreseen times the average squared move is larger than a tenth of
the squared cost. This holds for any shape of the forecast. The book foresees 3.5% of our ten seconds, and our cost is the sum of 1.03 and 21.8. With
these numbers the typical move of ten seconds (the square root of the average square) would have to be above 38 bp; its real size is not in our
tables. Second, a forecast that brings twenty times the gain must foresee four hundred times as much of the squared move. So even a book that foresaw
the whole move would bring this rule less than 6 bp, and for Bitcoin less than 4 against a cost above 11. It is an assumption that the stronger
forecast has the same shape, and the shares and costs are averages over different contracts. The theorem speaks of the best possible forecast. Ours
comes from a simple model, so the true limit may lie lower.

## Deviations and limits

- **What could overturn the result:** a faster or better model with fees near zero or a rebate, or first places in the queue. We reject trading with
  market orders, not every use of the forecast.
- **Another clock, simpler models, another loss.** Several updates within 0.1 second count as one for us. The paper forecasts the chances of up, down
  and unchanged; we forecast the move itself and measure squared errors.
- **Our count of the paper.** The end is the last horizon of the first unbroken run in the dark shade of Table 4 (p below 0.01); XRAY at 50 updates is
  printed as 0.01, but in the light shade. Our own runs must begin at one of the first four horizons, as all of theirs do. Our first version allowed
  only the first two; we changed this before the opening.
- **A coarse grid.** After 60 seconds the next horizons are 300, 900 and 3,600, so a few days with long horizons dominate the average in seconds. On
  the development days another seed of the bootstrap (the test redraws the hours at random) moved the main number by up to a sixth; on the later days
  a second reader's own program, with two other seeds, hardly moved it.
- **An error found after the opening, not corrected.** When we compute the typical size of a move, seconds without a book count as a move of zero. On
  21 August 2025 the file begins at 02:14, so in its first minutes the size was far too small. This spoils Bitcoin's forecasts on that day and the
  next four sampled ones, that is, one contract in eight on 5 of 86 days. On balance the error makes the book look worse.
- **Chosen by us:** moves and flows divided by their typical size in the last hour; a bootstrap of the hours in blocks of two; predictors cut at five
  times their typical size; the penalty of the regressions, found by leaving out one earlier day at a time.
- **Known when the design was written:** the development days, where the gap had the opposite sign under the three other rules for a fill, and later
  days of our study of [order flow](../order-flow-imbalance), where a forecast was worth far less than two fees.
