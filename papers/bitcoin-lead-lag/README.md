# Can a slow Bitcoin market be forecast, and does that pay?

Albers, Cucuringu, Howison and Shestopaloff (2021), [Fragmentation, Price Formation and Cross-Impact in Bitcoin Markets](https://doi.org/10.1080/1350486X.2022.2080083),
*Applied Mathematical Finance* 28(5), 395–448, online in June 2022. We read the journal version, [open at Oxford](https://ora.ox.ac.uk/objects/uuid:c124591c-2dc9-4bbb-90a8-ebc4d7f2caf8),
and the appendix of the [first version](https://arxiv.org/abs/2108.09750) of August 2021. No code was found.

> **Resumo.** Em 2021 os autores previram 28,9% da variância do meio segundo seguinte num futuro lento de Bitcoin da Bybit, a partir de 14 mercados.
> Os dados são privados; com três desses mercados, de junho de 2023 a dezembro de 2026, ainda prevemos 4,3%, claramente acima de zero
> (menos de 2% em 2026), mas os dois níveis não se comparam.
> A regra do artigo, com um décimo de segundo de atraso, não mostra ganho antes das taxas (0,06 ponto-base, ou centésimo de 1%, por ida e volta) e perde 11,0 depois delas.
> A previsão existe, mas o movimento é pequeno: 0,59 ponto-base em meio segundo, contra 12,2 de custo.
> Quem deixa ordens paradas perde um pouco; quem segue a previsão paga o livro e duas taxas, e a bolsa ganha.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2021-02-22 to 2021-03-01 | 2023-06 to 2026-12 |
| **Bybit's inverse Bitcoin perpetual: next 0.5 s explained out of sample**, R² in % | 28.9 | 4.25 (6.1)\* |
| Bybit's USDT Bitcoin perpetual: the same, R² in % | 21.9 | 5.41 (6.6)\* |
| Nine contracts: what the trades of Binance add to the books and trades of Bybit, points of R² |  | 0.34 (6.7)\* |
| The paper's rule on the inverse contract, 0.1 s late, 10,000 dollars through the book, before fees (paper: best price, no delay), basis points per round trip | 4.74 | 0.058 (0.2) |
| … the same after trading costs |  | −11.0 (−42.7)\* |
| Nine contracts: loss in 10 s of resting orders hit on the side of a strong forecast, beyond that of all others, basis points |  | −0.40 (−1.6) |
| Change of the main R² per year, % of its average |  | −10.8 (−0.8) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 15% (95% interval 9% to 20%). Another market or period is used, so a difference may come from the market and not from time.

![Bybit's inverse Bitcoin perpetual: next 0.5 s explained out of sample over time](results/effect.svg)

Data: 2496 public files, addresses and hashes in `results/results.json`. The design was public in commit `9aa16ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

The authors recorded the order books and trades of 14 Bitcoin markets for eight days of 2021. A regression on the books, the recent trades and price moves and the price gaps of all 14
explains much of the next half second of the slow markets, on days that it had not seen: 28.9% of the variance (the R²) for Bybit's inverse
perpetual, a future without an end that is settled in Bitcoin, and 9.4% for the leader, Binance's USDT perpetual (Table 4).

**Why it mattered.** A trader who buys at the best price when the forecast is high, and turns the position when it is low, gained 19,811 basis points
(hundredths of a percent) in two days on that contract before fees and lost 11,509 after them (Table 5): by these sums 4,176 trades of 4.74 against
a fee of 7.5. The authors conclude that a market is slow *because* its fee is high, so that its slowness is no gift.

## Reproduction

The recording is private and free books of Bybit begin in 2023: *not testable*. We use the three of the 14 markets with free data, Bybit's inverse and
USDT perpetuals and Binance's USDT perpetual. The code was written on ten *development* days, January to June 2023; *Later* belongs to the next
section. The regression learns on 18 hours of a day and is tested on the last 6.

<!-- table paper -->
| Out of sample | Paper | Development | Later |
| --- | ---: | ---: | ---: |
| Inverse, next 0.5 s % | 28.9 | 5.39 | 4.25 |
| Inverse, next 1 s % | 32.0 | 7.07 | 5.00 |
| USDT, next 0.5 s % | 21.9 | 7.26 | 5.41 |
| USDT, next 1 s % | 28.0 | 8.89 | 5.80 |
| Inverse, last trades for prices % | 28.9 | 5.53 | 5.85 |
| Inverse, model of the four sampled days before % |  | 4.35 | −0.53 |
| Inverse, 0.5 s that begin 0.1 s later % |  | 3.95 | 2.89 |
| Inverse, without Binance % |  | 4.62 | 3.87 |
| Rule on the inverse: round trips a day | 2,088 | 4,602 | 7,514 |
| … gain of each at the best price, no delay, bp | 4.74 | 2.04 | 1.55 |
<!-- /table -->

On the development days the rule gained before fees when nothing delayed it (five of the ten days, as it needs earlier ones), and the trades of Binance
helped, as in the paper. But the R² was only a fifth to a third of the published one, for three reasons that we cannot separate. So its level proves no decay:
- **Eleven markets are missing**, among them Huobi's, in the paper a leader beside Binance.
- **We see less often.** Our steps last 0.1 seconds, theirs 0.05 (p. 400). If we knew the trades of Binance 0.1 seconds earlier, the later R² would be 9.2%, not 4.3%,
  and Binance would add 5.4 points, not 0.4 ([table](results/clock.csv)). So we see what is left a tenth of a second late, not the race itself.
- **It is another time.** The thin side of the own book, the paper's best single feature, explained 16.3% there and 3.6% on our development days ([table](results/single.csv)).

## After the sample

**The forecast is still there, and it is weak.** On 86 days, June 2023 to December 2026, the next half second of the inverse contract is explained to 4.25% (interval 2.6 to 5.9),
that of the USDT contract to 5.41% (3.5 to 7.4). *Present* says only that this is above zero, not how much of the 28.9 was lost to time. All days come after publication.

- **It rose until 2025 and fell in 2026.** The half-years of the inverse contract: 5.1 (nearly all development days), 3.6, 3.8, 5.6, 6.7, 6.7, 1.8, 1.7
  ([table](results/years.csv)). The USDT contract fell from 6.5 in late 2025 to 4.1 and 1.9. The last point of the figure mixes both sides of this fall, and on
  the last four sampled days the inverse contract was back at 3.3 to 5.1 (our check, in no table), so whether it lasts is open. Our straight-line test
  cannot see such a bend: −10.8% a year, anything from −44% to 23%.
- **Not a finding:** the thin side explains only 0.4% later ([table](results/single.csv)). That pools days with very different books; day by day it is far more (our check, in no table).
- **Binance still leads, by little.** Over nine contracts its trades add 0.34 points (0.22 to 0.46) to what Bybit's own books and trades say.
- **It is used up quickly.** Of the move in the ten seconds after a strong forecast, 39% is over after half a second and 52% after one ([table](results/horizon.csv)).

## Can it be traded?

**No, because the move is small against the cost, not for lack of data.** At the best price and without delay, as in the paper, a round trip gained 1.55 before fees, not 4.74.
With an order of 10,000 dollars 0.1 second late 0.058 is left after the walk through the book (−0.63 to 0.74, 77 days). After two [fees](../../catalogue/fees.csv) of a
regular client it loses 11.0, with the best public fee 4.2 ([table](results/rule.csv)). Before fees it made 0.73 in late 2023 and lost 1.19 and 0.77 in the halves of 2026.

**Why does a good forecast not pay?** Because half a second is short:

<!-- table worth -->
| Contract | Price step, bp | Usual move in 0.5 s, bp | R² % | Added by Binance, points | Usual forecast, bp | Strongest tenth at most, bp | … if the forecast were perfect, bp | Rule caught, bp | Cost of a round trip, bp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BTCUSDT | 0.016 | 0.58 | 5.41 | 0.41 | 0.14 | 0.43 | 1.84 | 1.11 | 11.2 |
| ETHUSDT | 0.042 | 0.80 | 4.75 | 0.23 | 0.17 | 0.55 | 2.52 | 0.98 | 11.6 |
| BTCUSD | 0.057 | 0.59 | 4.25 | 0.39 | 0.12 | 0.38 | 1.85 | 1.29 | 12.2 |
| DOGEUSDT | 0.92 | 1.14 | 3.51 | 0.19 | 0.21 | 0.68 | 3.61 | 1.38 | 14.1 |
| ETCUSDT | 1.06 | 0.93 | 1.73 | 0.52 | 0.12 | 0.39 | 2.95 | 1.77 | 19.8 |
| XRPUSDT | 1.09 | 1.00 | 3.61 | 0.27 | 0.19 | 0.60 | 3.15 | 1.37 | 13.2 |
| LTCUSDT | 1.41 | 0.91 | 2.58 | 0.25 | 0.15 | 0.46 | 2.89 | 1.63 | 15.8 |
| ROSEUSDT | 2.02 | 1.29 | 1.50 | 0.43 | 0.16 | 0.50 | 4.07 | 2.12 | 50.5 |
| ENJUSDT | 5.30 | 1.42 | 0.97 | 0.39 | 0.14 | 0.44 | 4.48 | 2.92 | 51.1 |
<!-- /table -->
*"Usual": root of the mean square. "Strongest tenth": the best average that the tenth of moments with the largest forecasts can bring, with our R² and with 100%.
"Rule caught": at mid-prices, 0.1 second late, over the longer time that it holds.*

On the inverse contract the strongest tenth of our forecasts is worth at most 0.38. Even somebody who knew the next half second would gain at most 1.85 in the best tenth of all moments,
against a cost of 12.2.

**Is the model too old?** The rule trades on a regression 15 to 60 days old, learned on the four sampled days before. Later it explains −0.53% on average, worse than no
forecast. But one day makes that average, 8 May 2025, when at times hardly anything was offered in the inverse book; it is not among the 77. Without it the old
model is weaker on average, but as good as the fresh one on the middle day (our check, in no table). So age is not shown to be the reason. Daily
learning was not tested.

## Who pays

**In the authors' view** it is the market makers of the slow market, whose resting orders are hit before they withdraw them. They stay: "a larger amount of
adverse selection can be compensated for by the maker rebate" (p. 422), 2.5 basis points per filled order on Bybit then (p. 435). With real
money their bots that never withdrew an order saw the price move 2.28 against them in ten seconds, those that did 1.24 (Tables 11 and 12).

**In the data** the makers do lose, but the forecast does not say which ([table](results/payers.csv)). Ten seconds after a fill, half of the spread counted in, a resting dollar
on the inverse contract had lost 0.75 if it was hit on the side of a strong forecast and 0.41 otherwise. Over nine contracts it is the other way round, 0.30 against
0.69. Both differences may be chance (−0.40 over nine contracts, t = −1.6). So the paper's story, that makers who do not withdraw in time pay more, is not confirmed.
Whoever follows the forecast does not keep their loss, but pays the book and two fees, and the exchange earns. *Evidence.*

**Why they accept it.** For somebody who has to trade anyway, waiting costs 20% to 30% less than hurrying in [our simulated orders](../realized-spread-term), though resting orders lose on
[Binance](../order-flow-imbalance) too. *That many makers are such traders is a hypothesis.* The paper's own reason is gone for regular clients: they now pay 2 per filled order.

**What changed.**
- *Rebates.* From [18 March 2022](https://myforex.com/ja/news/myf22033101.html) a regular client paid 1 for a filled resting order, from August 2023 at the latest 2
  ([our list](../../catalogue/fees.csv)). By the paper's argument a maker without rebate withdraws sooner and the market lags less. *That this explains our lower R² is a hypothesis.*
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced 5 milliseconds for a round trip of institutions, down from 30. The date fits the
  fall of 2026 on the Bitcoin contracts. *As its cause this is a hypothesis*, and over nine contracts the fall came later: the half second after a strong forecast
  brought 0.45 in late 2025, 0.46 in early and 0.30 in late 2026 ([table](results/calendar.csv)).
- *Books.* Over nine contracts a late trade lost 17.7 in late 2024 and 30.3 in late 2026, with the same fees: the books of the smallest coins became thin.
  On the inverse contract too the book took more in 2026, and the rule caught less (our check, in no table). *Evidence.*
- *Distance.* The move to Tokyo, completed on [12 November 2026](https://t.me/Bybit_API_Announcements/471), came too late for the fall.

**Luck, readers, costs or a loser who left?** Against 2021 our data differ too much to separate the four. Within our own years new fees are not
the reason: in 2026 the late rule lost before any fee. *Faster rivals are a hypothesis*; for a [simpler signal](../exploratory-latency) fewer and fewer orders find the price that they saw.

## What Lean proves

[The proof](BitcoinLeadLag.lean) makes a model of section 4.2: a slow price follows a leading one only when the two are further apart than a trade costs. First,
the next move of the slow price can then be forecast although that of the leader cannot. Second, no strategy on the slow market has a positive expected profit
after costs. Third, trades on any forecast can pay only if its R² is larger than the share of the moments in which one trades, times the square of the cost over
the usual size of the move. The second needs a leader that nobody can forecast (in the paper it can be, a little) and no trader with a lower fee.

**What went wrong.** [The outcome](BitcoinLeadLagOutcome.lean) names the condition. The best rule trades only while the forecast exceeds the cost of a round trip, and
earns what is left above it. So a forecast can pay exactly when it exceeds the cost at some moments. Before costs it is worth at most the average size of the
move, and at most the root of its R² times the usual size of the move. A trader could change four things:
- *Forecast better.* Not enough: on none of the nine contracts can a rule that is always in the market, as the paper's is, earn anything even with a perfect
  forecast, unless it holds for over 150 half seconds. Ours turned every 12 seconds.
- *Hold longer.* With an R² of 4.25%, a rule that trades in a tenth of all moments of the inverse contract must hold for over 1,000 half seconds, with a
  forecast that stays as good. Ours fades within minutes ([table](results/horizon.csv)).
- *Trade cheaper.* If the same rule holds for half a second, a round trip must cost less than 0.39; the lowest public fee alone takes 3 or more.
- *Choose.* At the measured cost and R², trades of half a second can pay in fewer than one of 10,000 moments.

Lean takes our averages as true, our R² as the best to be had, one cost, a fixed holding time and unrelated moves of neighbouring half seconds. Our data do not
show the last two: the rule leaves when the forecast turns, and after a strong one the price goes on for a while. So the numbers are a guide, not a bound.

## Deviations and limits

- **What could overturn the result:** a reaction within 0.1 second, or a maker who withdraws in time and gets a rebate.
- **Nine days without the rule,** all in 2025: the book was at some moment too thin for the order. This probably helps the rule.
- **Prices** are mid-prices, halfway between best bid and best ask. With last trades, as in the paper, the later R² is 5.8%.
- **Features.** The paper measures the book with an order of the median money near the price; we take the nearer of 10,000 and 400,000 dollars.
- **Clocks.** Trades of Binance count as known after 35 milliseconds, about half of the 68 from
  [Tokyo to Singapore and back](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/).
- **Two models.** Our first version took the R² from the older model, 4.4% on the development days; changed before the opening.
- **The paper's fees may be half of what its rule pays:** one per trade (p. 420), but who turns from long to short trades two units.
- **Not tested**: the makers' strategy (the books show no queue) and the fee as the cause (both perpetuals have the same).
- **Known when the design was written**: the development days, and design and code of [exploratory-latency](../exploratory-latency), opened before on the same days.
