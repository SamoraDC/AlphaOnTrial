# How far ahead does an order book see?

Lucchese, Pakkanen and Veraart (2024), [The short-term predictability of returns in order book markets](https://doi.org/10.1016/j.ijforecast.2024.02.001), *International Journal of Forecasting* 40(4), 1587–1621. We read the [third draft](https://arxiv.org/abs/2211.13777v3) of October 2023; pages are its pages. The first draft is from November 2022. We found no code.

> **Resumo.** Em dez ações da Nasdaq (2019), o livro de ofertas previa o preço por cerca de 11 segundos em média, pela nossa conta; esses dados são pagos. Em oito futuros de criptomoedas da Bybit, em 86 dias de junho de 2023 a dezembro de 2026, ele enxergou mais longe, 72 segundos em média, mas pouco: prevê 5,1% do movimento (ao quadrado) do próximo segundo,
> 3,5% de dez segundos, 1,2% de um minuto e quase nada depois de cinco minutos. Com os anos, não se mostra queda no próximo segundo, mas a parte prevista de dez segundos caiu para cerca da metade depois de 2023. Não dá para operar com ordens a mercado: o sinal rende 1,03 ponto-base (centésimo de 1%) e a operação custa mais de vinte.
> Quem perde é o dono da ordem parada do lado errado da previsão: 1,12 ponto-base a mais por execução se for o primeiro da fila; nas outras três regras de execução a diferença, 0,23 a 0,24, pode ser acaso.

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

Data: 1536 public files, addresses and hashes in `results/results.json`. The design was public in commit `bbc0532` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

The authors train deep networks on the order books of ten Nasdaq stocks in 2019 and ask for how many updates of the book these forecast the price better than a forecast without information. For most stocks this holds for 50 updates, for one for 300, and not beyond (Table 4, p. 19). Changes of the waiting orders (*order flow*) and waiting sizes are better inputs than raw books, and ten price levels better than one (Table 5, p. 19).

**In price changes and seconds.** With the updates and price changes per day of Table 1 (p. 14) the last horizons are 1.5 to 7.3 average price changes away, 3.89 on average. Kolm, Turiel and Westray ([2023](https://doi.org/10.1111/mafi.12413)) found about two for Nasdaq stocks. In seconds they are 0.6 to 39, 11.0 on average. The paper says "a few milliseconds to nearly half a
second" (p. 22), but by its Table 1 a *single* update takes 0.02 to 0.47 seconds on average (`results/paper.csv`).

## Reproduction

The paper's messages are sold. We use eight crypto futures of Bybit, seen every 0.1 second, and simpler models: ridge regressions (weighted sums whose weights are kept small) on flow, trades, past moves and waiting sizes, and a small network whose first layer is random. They are fitted on the four sampled days before (at the start on two or three). The test is the paper's, a *model confidence set*: it throws out the worst
model until the rest cannot be told apart. The horizon ends where it no longer throws out "no change" (99% level). "Foreseen" is the share of the squared moves that the forecast of all predictors explains out of sample.

- **The claim holds here, and the book sees further.** The first half of 2023, eight days on which the code was written and one later day, gave 17.3 average price changes and 214 seconds, against 3.89 and 11.0 in the paper. But the windows differ too, 23 hours of a day here and 11 single weeks there. The amount of data alone moves the end (second theorem below); we cannot tell in which direction
  it does so here. Compared with the moves of half a day later, the same forecasts have a horizon of 0: the test does not find what is not there.
- **Another input is best.** Where the book sees anything, waiting sizes at five levels are among the best models in 47% of the cases, order flow at ten levels in 8.7%; our two models with every input push the others out. In the paper the two nearest models are about equally good, 84% and 89% ([later days](results/models.csv)). All predictors together foresee 5.1% of the next second, the network 5.3%: curved functions add little.
- **Deeper levels help, as in the paper:** order flow at ten levels foresees 0.37 points more of the next second than at the best price (interval 0.25 to 0.49).

## After the sample

*Present* only means above zero, and that says little here: a horizon cannot be negative. Compare 28.5 price changes (interval 19.3 to 37.6) with 3.89 and with the 0 that chance gives. In seconds it is 72 (35 to 109). In single half-years the average is less certain: the first and the last interval of the figure include 3.89. All our days come after the first draft of 2022, so there is no split at publication. Two kinds of fading must be kept apart.

**Within the day** the forecast is best for one to two seconds and then wears off ([table](results/curve.csv)). The book foresees 5.1% of the squared moves of the next second, 3.5% of ten seconds, 2.0% of 30, 1.2% of a minute, 0.23% of five minutes and [nothing](results/curve_long.csv) of fifteen. Half is gone after 28 seconds, the average of eight contracts from 6 (Ether) to 104
(ENJ). A minute ahead "no change" is still beaten in 51% of the cases (one contract on one day), five minutes ahead in 12%. With all 86 days in one test, five contracts reach five minutes ([table](results/whole_window.csv)). Where the price step is large the news lasts longer: 167 seconds for steps above 5 basis points (bp, hundredths of a percent), 59 below 1. But that group has only 32 contract-days, most of them of ENJ, so the contract may be the reason and not the step; and its next second is foreseen worse, 3.8% against 5.9% ([table](results/steps.csv)).

**Over the years** the next second stayed visible, but the news is used up sooner:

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
*The first line holds the ten development days; the first two have no forecast, the first six no trade. "By chance": the same forecasts against the moves of half a day later. "Half-life": seconds until the average curve has fallen to half of its peak.*

- **The next second:** 3.8% to 6.2%, last half-year lowest. The change per year is −4.2% of its average (interval −18.3 to 9.9): no fall is shown, and a fall by half within these years lies at the edge of the interval.
- **Ten seconds:** above 6.3% in 2023, at most 3.4% in every half-year since. The half-life went from 62 seconds in late 2023 to between 10 and 19. We chose no test of this in advance, so read it as a description.
- **The horizon in seconds** went from 136 in late 2023 to 37 to 74 later, but no such fall is seen in price changes. The price changes more often than in 2023, and as far as these wide intervals can tell the news lasts as many changes as before.
- **What the numbers can separate.** An effect can shrink because the first estimate was lucky, because others learned of it, because costs or rules changed, or because the loser went away. The paper's market is another one, so none of the four can be tested against its 3.89. Within our days both halves of 2023 agree on ten seconds, so one lucky half-year is not the whole story; we have no test of it, and the other three we cannot tell apart.

## Can it be traded?

The paper leaves open "whether the predictability identified in this paper is actually tradable" (p. 22). We test the simplest rule: when the ten-second forecast is in its strongest tenth, an order of 10,000 dollars comes 0.1 second later, walks through the book, stays ten seconds and pays the fee of a regular client twice.

**No, and the reason is the size of the gain, not a lack of data.** The gain is about a tenth of the two fees alone. The rule gains 1.03 bp at mid-prices, pays 11.8 to walk through the book and two [fees](../../catalogue/fees.csv) of 5.5 or 6: −21.8 is left (interval −26.0 to −17.6), and −14.7 with the best public fees. A second late the gain at mid-prices is only 0.59 bp ([table](results/delay.csv)).
- **Bitcoin** has the cheapest book, 0.11, and the smallest move, 0.69: after fees −10.6. **ROSE and ENJ** move more, 1.6 and 2.1, but there 10,000 dollars is a large order and pays 38 and 39 ([table](results/contracts.csv)). These two make the average cost; in every single contract the fees alone exceed the move.
- **Holding longer does not help.** After an hour the average move is 1.5 bp ([table](results/horizon.csv)). For Nasdaq stocks Briola, Bartolucci and Aste ([2024](https://arxiv.org/abs/2403.09267), abstract) also find that good forecasts are not yet signals to act on.

## Who pays

**In the authors' view.** They name no loser. The forecast "might still help some market players, such as market makers, to gauge the direction of the market and adjust their quotes accordingly" (p. 23). Then those pay who leave a quote standing against the forecast.

**In the data** this is shown for the first in the queue. We let a buy and a sell order wait for a second at the best prices and look ten seconds after the fill. The public data show no queue, so there are four answers:

<!-- table waiting -->
| Rule for the fill | Forecast for it, bp | Forecast against it, bp | Difference | t | Filled, for % | Filled, against % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| front | −0.021 | −1.14 | 1.12 | 6.88 | 20.9 | 27.4 |
| middle | −1.61 | −1.84 | 0.23 | 2.14 | 8.28 | 16.4 |
| back | −1.62 | −1.85 | 0.24 | 2.19 | 8.23 | 16.3 |
| through | −1.68 | −1.92 | 0.24 | 2.33 | 8.04 | 15.8 |
<!-- /table -->
*Basis points per fill, before fees. "Front": filled by the first trade at its price; "middle": an estimate between the two; "back": after all who came before; "through": only when the price passes it.*

An order that the forecast points against loses 1.12 more if it is first in the queue, and 0.23 to 0.24 more under the other rules. That small gap may be chance: under each of them the interval of our test, which allows for days that resemble their neighbours, still includes zero, and on the development days the gap had the other sign. There both orders lose, probably because a fill mostly means that the price is passing. So it is not one number: the place in the queue decides it. The order against the forecast is also filled more often, up to twice as often. *Evidence, from simulated
orders.* The other side does not keep it: a regular client who hits the quote pays 5.5 in fees, more than he wins. The exchange earns from both. [Realized spreads](../realized-spread-term) of real trades on these days say the same: the side that waits loses.

**Why they accept it.**
1. *Waiting is still the cheaper way to trade.* Being against the forecast costs the first in the queue 1.14 and a fee of 2; hurrying costs a fee of 5.5 and the book. Who has to trade anyway may accept that. *Hypothesis; [the same study](../realized-spread-term) measures the saving.*
2. *They cannot leave in time.* Half of what follows within ten seconds has happened after one ([table](results/horizon.csv)). A slow owner finds his order filled before he can withdraw it. *Hypothesis: we see no names.*
3. *Reading the book does not make a dealer rich.* Even the favoured order at the front ends at −0.02 before fees. With real orders on Binance, Albers and others ([2025](https://arxiv.org/abs/2502.18625), abstract) find worse returns after likelier fills. Our study of a [maker who reads the queues](../imbalance-market-making) finds a loss at the end of the queue. *Evidence.*

**What changed.** The loser is probably still there, since the next second is still foreseen (*hypothesis*). What shrank is the time for which the news lasts. The authors named one possible reason: "if many traders exploit the same inefficiencies, this might erode all predictive power above the lowest tradable latencies" (p. 23). *None of these changes is shown to be the cause.*
- *A busier price.* More price changes a second, as above. *Evidence for the pattern, not for a reason;* faster dealers who take in the news sooner would explain it. *Hypothesis.*
- *Finer price steps.* In our books the step of ENJ was cut between 15 and 30 November 2023, that of ETC in the two weeks after; we found no announcement. In Nasdaq stocks the queues also tell more about the next move where the step is large (Gould and Bonart, [2015](https://arxiv.org/abs/1512.03492), abstract). But Bitcoin's ten seconds faded without a cut. *Hypothesis.*
- *Lower fees for the largest* ([our list](../../catalogue/fees.csv)): the lowest for a market order went from 3 bp in March 2023 to 2.5 in December 2023, 1.8 in August 2024 and 1.25 in December 2026. Smaller forecasts pay for them, so they may use them up. *Hypothesis.*
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced 5 milliseconds for a round trip of institutions, down from 30; on [12 November 2026](https://t.me/Bybit_API_Announcements/471) its engines had moved to Tokyo. Both came long after the fall. [Our study of delay](../exploratory-latency) shows how little a slower trader catches.

## What Lean proves

[`PredictableHorizon.lean`](PredictableHorizon.lean) describes a price that moves in unrelated steps. The book of now says nothing about those after its *reach*.
1. **The share falls, the forecast does not.** Beyond the reach the best forecast stays the same, while the squared move grows with every step. So the share that is foreseen falls like one over the horizon. It is never zero if the book knows anything about the move up to its reach. Between one and five minutes our curve looks like this: five times the horizon, a fifth of the share (1.2% to 0.23%). At fifteen minutes almost nothing is left, less than the law says; our fitted model is not the best forecast, and at an hour it does [worse than no change](results/curve_long.csv). Up to 30 seconds the move after a forecast still grows ([table](results/horizon.csv)), so there the reach is not yet passed.
2. **The end that a test finds is made by noise.** If the forecast is a direction of fixed size, a t-test can be expected to reject "no change" up to a horizon that is proportional to the squared forecast and grows with the number of windows. Real forecasts differ in size (our rule trades the strongest tenth), so this is a picture and not a law for them. If it holds, Table 4 of the paper shows how far its data could tell, not where the forecast ends.
3. **When a taker can gain.** Some rule that holds at least to the reach of the book earns money after costs exactly when the known part of the move is sometimes larger than the cost of a round trip. Holding longer changes nothing. This is about positions opened on the book of now and held for a fixed time.

Not shown: that real steps are unrelated and of equal size, or how large the known part is. The second theorem also needs unrelated windows and the best forecast.

**What went wrong.** [`PredictableHorizonOutcome.lean`](PredictableHorizonOutcome.lean) asks how much of the move must be foreseen. Whoever trades the same amount in at least a tenth of all moments can only gain if the share foreseen times the average squared move is larger than a tenth of the squared cost. This holds for any shape of the forecast. With our share of ten seconds, 3.5%, and our cost,
the sum of 1.03 and 21.8, the typical move of ten seconds (root of the average square) would have to be above 38 bp; its real size is not in our tables. Second, a forecast twenty times as strong must foresee four hundred times as much. So even a book that foresaw the whole move would bring this rule less than 6 bp, and for Bitcoin less than 4 against a cost above 11. That the stronger forecast has the same shape is an assumption. The theorem means the share of the best possible forecast; ours is that of a simple model, so the true limit may lie lower. Shares and
costs are averages over different contracts. A rule that acts more seldom needs less; we tested only the strongest tenth.

## Deviations and limits

- **What could overturn the result:** a faster or better model with fees near zero or a rebate; first places in the queue. We reject orders at the market, not every use of the forecast.
- **Another clock, simpler models, another loss.** Several updates or price changes inside 0.1 second are one for us. The paper forecasts the chances of up, down and unchanged, we the move itself with squared errors. A better model could see further.
- **Our count of the paper.** The end is the last horizon of the first unbroken run in the dark shade of Table 4 (p below 0.01); XRAY at 50 updates is printed as 0.01 but light. Our own runs must begin at one of the first four horizons, like all of theirs. Our first version allowed only two, which would have given QRTEA a zero; we changed it before the opening.
- **A coarse grid.** From 60 seconds the next steps are 300, 900 and 3,600, so a few days carry the average in seconds. On the development days another seed of the bootstrap (the test redraws the hours at random) moved the main number by up to a sixth; on the later days a second reader's own program, with two other seeds, hardly moved it.
- **An error found after the opening, not corrected.** In the typical size of a move, seconds without a book count as zero. On 21 August 2025 the file begins at 02:14, so in its first minutes the size was far too small. This spoils Bitcoin's forecasts on that day and the next four sampled ones. It is one contract in eight on 5 of 86 days, and on balance the book looks worse for it.
- **Chosen by us:** moves and flows divided by their typical size in the last hour; a bootstrap of the hours in blocks of two; predictors cut at five times their typical size; the penalty by leaving out one earlier day at a time.
- **Known when the design was written:** the development days, where the three other rules for a fill had the opposite sign, and later days of our study of [order flow](../order-flow-imbalance), where a forecast was worth far less than two fees. "Ten levels" was first the count of Table 5, which says little for models that contain each other.
