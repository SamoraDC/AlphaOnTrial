# Can a slow Bitcoin market be forecast, and does that pay?

Albers, Cucuringu, Howison and Shestopaloff (2021), [Fragmentation, Price Formation and Cross-Impact in Bitcoin Markets](https://doi.org/10.1080/1350486X.2022.2080083),
*Applied Mathematical Finance* 28(5), 395–448, online in June 2022. We read the journal version, [open at Oxford](https://ora.ox.ac.uk/objects/uuid:c124591c-2dc9-4bbb-90a8-ebc4d7f2caf8),
and the appendix of the [first version](https://arxiv.org/abs/2108.09750) of August 2021. No code was found.

> **Summary.** For data from 2021 the authors explain 28.9% of the variance of the next half-second price move in a slow Bitcoin future of Bybit,
> using 14 markets. Their data are private. With three of these markets, from June 2023 to December 2026, we still explain 4.3%, which is clearly
> above zero (less than 2% in 2026), but the two levels cannot be compared. The paper's trading rule, carried out a tenth of a second late, shows no
> gain before fees (0.06 basis points, or hundredths of 1%, per round trip) and loses 11.0 after them. So the forecast is real, but it cannot be
> traded, because the move is small: usually 0.59 basis points in half a second, against a cost of 12.2 for buying and selling again. Owners of
> waiting orders lose a little. Whoever follows the forecast pays for the way through the book and two fees, and the exchange earns.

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

Data: 2,496 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `9aa16ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

The authors recorded the order books and trades of 14 Bitcoin markets for eight days of 2021. They use a regression on the order books, the recent
trades and price moves, and the price gaps between all 14 markets. On days that it had not seen, it explains much of the price move of the next half
second in the slow markets: 28.9% of the variance (this share is the R²) for Bybit's inverse perpetual, a future without an expiry date that is
settled in Bitcoin. For the leader, Binance's perpetual settled in the dollar token USDT, it explains 9.4% (Table 4).

**Why it mattered.** A trader who buys at the best price when the forecast is high, and turns the position when it is low, gained 19,811 basis points
(hundredths of a percent) in two days on that contract before fees and lost 11,509 after them (Table 5). From these sums we compute 4,176 trades that
gained 4.74 each, against a fee of 7.5. The authors conclude that a market is slow *because* its fee is high, so its slowness is not free money.

## Reproduction

The authors' recording is private, and free order books of Bybit begin only in 2023. So the original result is *not testable*. Three of the 14 markets
have free data, and we use these: Bybit's inverse and USDT perpetuals and Binance's USDT perpetual. The code was written on ten *development* days,
January to June 2023; *Later* belongs to the next section. The regression learns on 18 hours of a day and is tested on the last 6.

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

On the development days the rule gained before fees when nothing delayed it, and the trades of Binance helped, as in the paper. (The rule could be
tested on only five of the ten days: its trading threshold is an average over the four sampled days before, and the first day has no forecast.) But
the R² was only a fifth to a third of the published one. There are three possible reasons, which we cannot separate, so the lower level does not prove
a decay:
- **Eleven markets are missing**, among them Huobi, which in the paper is a leader beside Binance.
- **We see less often.** Our steps last 0.1 seconds, theirs 0.05 (p. 400). If we knew the trades of Binance 0.1 seconds earlier, the later R² would be
  9.2%, not 4.3%, and Binance would add 5.4 points, not 0.4 ([table](results/clock.csv)). So we do not see the race itself, only what is left of it a
  tenth of a second later.
- **It is another time.** The paper's best single feature compares how thin the two sides of the market's own book are. It explained 16.3% there and
  3.6% on our development days ([table](results/single.csv)).

## After the sample

**The forecast is still there, and it is weak.** On 86 days, June 2023 to December 2026, the regression explains 4.25% of the next half second of the
inverse contract (interval 2.6 to 5.9) and 5.41% of that of the USDT contract (3.5 to 7.4). The verdict *present* says only that this is above zero,
not how much of the 28.9 was lost with time. All days come after publication.

- **It rose until 2025 and fell in 2026.** The R² of the inverse contract by half-year, in percent: 5.1 (nearly all development days), 3.6, 3.8, 5.6,
  6.7, 6.7, 1.8, 1.7 ([table](results/years.csv)). The USDT contract fell from 6.5 in late 2025 to 4.1 and 1.9. The last point of the figure mixes the
  time before and after this fall. On the last four sampled days the inverse contract was back at 3.3 to 5.1 (our check, in no table), so it is open
  whether the fall lasts. Our test fits a straight line and cannot see such a bend: it gives −10.8% a year, with an interval from −44% to 23%.
- **Not a finding:** this comparison of the two sides of the book alone explains only 0.4% later ([table](results/single.csv)). This number pools days
  with very different books; day by day the share is far larger (our check, in no table).
- **Binance still leads, but only by a little.** Over nine contracts its trades add 0.34 points (0.22 to 0.46) to what Bybit's own books and trades
  say.
- **It is used up quickly.** Of the move in the ten seconds after a strong forecast, 39% is over after half a second and 52% after one ([table](results/horizon.csv)).

## Can it be traded?

**No, because the move is small compared with the cost. The reason is not a lack of data.** At the best price and without delay, as in the paper, a
round trip gained 1.55 basis points before fees, not 4.74. An order of 10,000 dollars that arrives 0.1 second late has to walk through several prices
of the book, and then only 0.058 is left (−0.63 to 0.74, 77 days). After two [fees](../../catalogue/fees.csv) of a regular client the round trip loses
11.0, with the best public fee 4.2 ([table](results/rule.csv)). Before fees it made 0.73 in late 2023 and lost 1.19 and 0.77 in the two halves of 2026.

**Why does a good forecast not pay?** Because the price moves little in half a second:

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
*"Usual": root of the mean square. "Strongest tenth": the best average that the tenth of moments with the largest forecasts can bring, with our R² and
with 100%. "Rule caught": the average move at mid-prices that a round trip of the rule caught, 0.1 second late; the rule holds longer than half a
second.*

On the inverse contract the strongest tenth of our forecasts is worth at most 0.38 basis points. Even somebody who knew the next half second would
gain at most 1.85 in the best tenth of all moments, against a cost of 12.2.

**Is the model too old?** The rule trades on a regression 15 to 60 days old, learned on the four sampled days before. On the later days this older
model has an average R² of −0.53%, worse than no forecast. But a single day decides that average: 8 May 2025, when at times hardly anything was
offered in the inverse book. This day is not among the 77 days of the rule. Without it the older model is weaker on average, but on the median day as
good as the fresh one (our check, in no table). So it is not shown that the age of the model is the reason. We did not test a rule that learns every
day.

## Who pays

**In the authors' view** it is the market makers of the slow market, whose resting orders are hit before they withdraw them. They stay in the market
because "a larger amount of adverse selection can be compensated for by the maker rebate" (p. 422). Adverse selection means that an order is filled
just before the price moves against its owner; the rebate, a payment from the exchange, was 2.5 basis points per filled order on Bybit then (p. 435).
The authors also ran bots with real money. For the bots that never withdrew an order, the price moved 2.28 basis points against them in ten seconds;
for those that withdrew on the forecast, 1.24 (Tables 11 and 12).

**In the data** the makers do lose, but the forecast does not tell which of them lose more ([table](results/payers.csv)). We look at resting orders
ten seconds after they were filled and credit them with the half of the spread that they earned. On the inverse contract they had lost 0.75 basis
points if they were hit on the side of a strong forecast and 0.41 otherwise. Over nine contracts it is the other way round, 0.30 against 0.69. Both
differences may be chance (−0.40 over nine contracts, t = −1.6; the t-value is the estimate divided by its standard error). So the paper's story, that
makers who do not withdraw in time pay more, is not confirmed. Whoever follows the forecast does not get to keep what the makers lose, but pays for
the book and two fees, and the exchange earns. *Evidence.*

**Why they accept it.** For somebody who has to trade anyway, waiting costs 20% to 30% less than hurrying in [our simulated
orders](../realized-spread-term), though resting orders lose on [Binance](../order-flow-imbalance) too. *That many makers are such traders is a
hypothesis.* The paper's own reason, the rebate, is gone for regular clients: they now pay 2 basis points per filled order.

**What changed.**
- *Rebates.* From [18 March 2022](https://myforex.com/ja/news/myf22033101.html) a regular client paid 1 basis point for a filled resting order, and
  from August 2023 at the latest 2 ([our list](../../catalogue/fees.csv)). By the paper's argument a maker without a rebate withdraws sooner, so the
  market lags less. *That this explains our lower R² is a hypothesis.*
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced that a message from an institution now
  travels to the exchange and back in 5 milliseconds, down from 30. The date fits the fall of the R² in 2026 on the Bitcoin contracts. *That it is the
  cause is a hypothesis*, and over nine contracts the fall came later: the half second after a strong forecast brought 0.45 basis points in late 2025,
  0.46 in early 2026 and 0.30 in late 2026 ([table](results/calendar.csv)).
- *Books.* Over nine contracts a trade that arrives late lost 17.7 basis points in late 2024 and 30.3 in late 2026, with the same fees, because the
  books of the smallest coins became thin. On the inverse contract, too, the way through the book cost more in 2026, and the rule caught less (our
  check, in no table). *Evidence.*
- *Distance.* Bybit's move to Tokyo, completed on [12 November 2026](https://t.me/Bybit_API_Announcements/471), came too late for the fall.

**Luck, readers, costs or a loser who left?** Our data differ too much from those of 2021 to separate these four explanations. Within our own years
new fees are not the reason: in 2026 the late rule lost even before any fee. *Faster rivals are a hypothesis*; for a [simpler
signal](../exploratory-latency) fewer and fewer orders still find the price that they saw.

## What Lean proves

[The proof](BitcoinLeadLag.lean) makes a model of section 4.2: a slow price follows a leading one only when the two are further apart than a trade
costs. First, if the slow price is behind and the leader can move far enough to pull it along, its next move can be forecast although that of the
leader cannot. Second, no strategy on the slow market that closes its positions at the end has a positive expected profit after costs. Third, trades
can pay only if the best forecast from what the trader knows has an R² larger than a limit: the share of the moments in which one trades, times the
square of the ratio of the cost to the usual size of the move. The second result needs a leader that nobody can forecast (in the paper it can be
forecast a little) and no trader with a lower fee.

**What went wrong.** [The outcome](BitcoinLeadLagOutcome.lean) names the condition. The best rule trades only while the forecast exceeds the cost of a
round trip, and earns the part of the forecast above this cost. So a forecast can pay exactly when it exceeds the cost at some moments. Before costs
it is worth at most the average size of the move, and at most the square root of the best R² that can be reached with the same information, times the
usual size of the move. A trader could change four things:
- *Forecast better.* Not enough: on none of the nine contracts can a rule that is always in the market, as the paper's is, earn anything even with a
  perfect forecast, unless it holds its position for over 150 half seconds. Ours turned its position every 12 seconds.
- *Hold longer.* With an R² of 4.25%, a rule that trades in a tenth of all moments of the inverse contract must hold for over 1,000 half seconds, with a
  forecast that stays as good. Ours fades within minutes ([table](results/horizon.csv)).
- *Trade cheaper.* If the same rule holds for half a second, a round trip must cost less than 0.39 basis points; two fees at the lowest public rate
  alone take 3 or more.
- *Trade more rarely.* At the measured cost and R², trades of half a second can pay in fewer than one of 10,000 moments.

The proof takes our averages as true and our R² as the best that anybody can reach. It also assumes a single cost, a fixed holding time and unrelated
moves of neighbouring half seconds. The last two do not hold in our data: the rule closes a position when the forecast turns, and after a strong
forecast the price goes on for a while. So the numbers are a guide, not a bound.

## Deviations and limits

- **What could overturn the result:** a reaction within 0.1 second, or a maker who withdraws in time and gets a rebate.
- **Nine days without the rule,** all in 2025: on these days the book was at some moment too thin for the order. Leaving them out probably makes the
  rule look better.
- **Prices** are mid-prices, halfway between best bid and best ask. With last trades, as in the paper, the later R² is 5.8%.
- **Features.** The paper measures the depth of the book with an order as large as the median amount of money near the price; we take 10,000 or
  400,000 dollars, whichever is nearer to it.
- **Clocks.** Trades of Binance count as known after 35 milliseconds, about half of the 68 from
  [Tokyo to Singapore and back](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/).
- **Two models.** Our first version took the R² from the older model, 4.4% on the development days. We changed this before the opening.
- **The paper's fees may be half of what its rule pays:** it counts one fee per trade (p. 420), but whoever turns from long to short trades two units.
- **Not tested**: the makers' strategy (the books show no queue) and the fee as the cause of the slowness (both perpetuals have the same fee).
- **Known when the design was written**: the development days, and the design and code of [exploratory-latency](../exploratory-latency), whose later
  data had been opened before on the same days.
