# Can a slow Bitcoin market be forecast, and does that pay?

Albers, Cucuringu, Howison and Shestopaloff (2021), [Fragmentation, Price Formation and Cross-Impact in Bitcoin
Markets](https://doi.org/10.1080/1350486X.2022.2080083), *Applied Mathematical Finance* 28(5), 395–448, online in June 2022. We read the journal
version, [open at Oxford](https://ora.ox.ac.uk/objects/uuid:c124591c-2dc9-4bbb-90a8-ebc4d7f2caf8), and the appendix of the [first
version](https://arxiv.org/abs/2108.09750) of August 2021. We found no code.

> **Summary.** Suppose you knew exactly where Bybit's inverse Bitcoin future goes in the next half second. In the best tenth of all moments you would
> gain at most 1.85 basis points, and a round trip costs 12.2. So the forecast in this paper can be real and still not be worth a trade. With data
> from 14 markets in 2021 the authors explained 28.9% of the variance of that half second. Their recording is private, but three of the markets have
> free data, and with those we still explain 4.3% from June 2023 to December 2026. The two levels can't be compared, but ours is clearly above zero,
> even if it was less than 2% in 2026. The paper's trading rule, carried out a tenth of a second late, shows no gain before fees (0.06 basis points
> per round trip) and loses 11.0 after them. Owners of resting orders lose a little, the trader who follows the forecast pays for the way through the
> book and two fees, and the exchange earns.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 15% of the published one (95% interval 9% to 20%). It comes from another market or period, so a difference need not be decay.

![Bybit's inverse Bitcoin perpetual: next 0.5 s explained out of sample over time](results/effect.svg)

Data: 2,496 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`9aa16ef`](https://github.com/SamoraDC/AlphaOnTrial/blob/9aa16efe0f/papers/bitcoin-lead-lag/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

For eight days of 2021 the authors recorded the order books and trades of 14 Bitcoin markets. They run a regression on the books, the recent trades
and price moves, and the price gaps between all of these markets, and ask how much it explains of the next half second on days that it has not seen.
In the slow markets that is a lot. For Bybit's inverse perpetual, a future that is settled in Bitcoin, it is 28.9% of the variance. For the leader,
Binance's USDT perpetual, it is 9.4% (Table 4).

Then they trade on it, on paper. A trader who buys at the best price when the forecast is high, and turns the position when it is low, gained 19,811
basis points in two days on the inverse contract before fees and lost 11,509 after them (Table 5). From these sums we compute 4,176 trades that gained
4.74 each, against a fee of 7.5. That fee may be only half of what the rule pays: the paper counts one fee per trade (p. 420), but a trader who turns
from long to short trades two units. The authors conclude that a market is slow *because* its fee is high, so its slowness is not free money.

## Reproduction

Our data show the same pattern at a much lower level. The original result is *not testable*, because the recording is private and free order books of
Bybit begin only in 2023. But three of the 14 markets have free data, Bybit's inverse and USDT perpetuals and Binance's USDT perpetual. Our regression
learns on 18 hours of a day and is tested on the last 6. The code was written on the ten development days, January to June 2023. (The column *Later*
belongs to the next section.)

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

On the development days the rule gained before fees when nothing delayed it, and the trades of Binance helped, as in the paper. But the R² was only a
fifth to a third of the published one. (The rule could be tested on only five of the ten days, because its trading threshold is an average over the
four sampled days before and the first day has no forecast.)

That does not prove a decay, because our test differs from the paper's in too many ways. We see less often. Our steps last 0.1 seconds, theirs 0.05
(p. 400), and it matters: if we knew the trades of Binance 0.1 seconds earlier, the later R² would be 9.2% instead of 4.3%, and Binance would add 5.4
points instead of 0.4 ([table](results/clock.csv)). So we don't see the race itself, only the part of it that remains a tenth of a second later.
Eleven markets are missing too, among them Huobi, which in the paper is a leader beside Binance. And the years are different. The paper's best single
feature compares how thin the two sides of the market's own book are. It explained 16.3% there and 3.6% on our development days
([table](results/single.csv)). We can't separate these three.

## After the sample

The forecast is still there, and it is weak. On 86 days from June 2023 to December 2026 the regression explains 4.25% of the next half second of the
inverse contract (interval 2.6 to 5.9) and 5.41% for the USDT contract (3.5 to 7.4). Both are clearly above zero, which is all that *present* means.
How much of the 28.9 was lost with time we can't say, because our data differ too much from those of 2021. All our days come after publication.

The average hides a rise until 2025 and a fall in 2026. By half-year the R² of the inverse contract climbed from 3.6% in late 2023 to 6.7% in both
halves of 2025 and then dropped to 1.8% and 1.7% ([table](results/years.csv)). The first half of 2023 had 5.1%, but those are nearly all development
days. The USDT contract fell from 6.5% in late 2025 to 4.1% and 1.9%. Our test can't see such a bend, because it fits a straight line, which gives
−10.8% a year with an interval from −44% to 23%. (The last point of the figure mixes the time before and after the fall.) It is open whether the fall
lasts, since on the last four sampled days the inverse contract was back at 3.3 to 5.1 (our own check, not in a table).

Binance still leads, but not by much. Over nine contracts its trades add 0.34 points (0.22 to 0.46) to what Bybit's own books and trades say. And the
forecast is used up quickly. Of the move in the ten seconds after a strong forecast, 39% is over after half a second and 52% after one
([table](results/horizon.csv)).

One number in our tables looks like a finding and isn't. The paper's best single feature, the one about the two sides of the book, explains only 0.4%
on the later days ([table](results/single.csv)). But that pools days with very different books, and day by day the share is far larger (our own check,
not in a table).

## Can it be traded?

No. At the best price and without delay, as in the paper, a round trip gained 1.55 basis points before fees, not 4.74. An order of 10,000 dollars that
arrives 0.1 second late has to walk through several prices of the book, and then 0.058 is left (−0.63 to 0.74, 77 days). Two
[fees](../../catalogue/fees.csv) of a regular client turn this into a loss of 11.0, the best public fee into one of 4.2 ([table](results/rule.csv)).
Before fees the rule made 0.73 in late 2023 and lost 1.19 and 0.77 in the two halves of 2026.

Why does a good forecast not pay? Because the price moves so little in half a second:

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

The usual move of the inverse contract is 0.59 basis points, and the strongest tenth of our forecasts is worth at most 0.38. With perfect knowledge of
the next half second it would be 1.85 at most, against a cost of 12.2. No amount of data closes a gap like that. We can't speak for a trader who
reacts within 0.1 second, or for a maker who withdraws in time and gets a rebate. Either could overturn the answer.

We also asked whether our model is simply too old. The rule trades on a regression that is 15 to 60 days old, learned on the four sampled days before.
On the later days this older model has an average R² of −0.53%, worse than no forecast. But a single day decides that average, 8 May 2025, when at
times hardly anything was offered in the inverse book, and that day is not among the 77 days of the rule. Without it the older model is weaker on
average, but on the median day as good as the fresh one (our own check, not in a table). So we can't show that the age of the model is the reason. We
did not test a rule that learns every day.

## Who pays

In the paper the losers are the market makers of the slow market, whose resting orders are hit before they withdraw them. They stay because "a larger
amount of adverse selection can be compensated for by the maker rebate" (p. 422), which on Bybit was then 2.5 basis points per filled order (p. 435).
The authors also ran bots with real money. For those that never withdrew an order, the price moved 2.28 basis points against them in ten seconds, and
for those that withdrew on the forecast 1.24 (Tables 11 and 12).

In our data the makers do lose, but the forecast doesn't tell which of them lose more ([table](results/payers.csv)). We look at resting orders ten
seconds after the fill and credit them with the half-spread. On the inverse contract they had lost 0.75 basis points if they were hit on the side of a
strong forecast and 0.41 otherwise. Over nine contracts it is the other way round, 0.30 against 0.69. Both differences may be chance (−0.40 over nine
contracts, t = −1.6). So the paper's story, that makers who do not withdraw in time pay more, is not confirmed. And a trader who follows the forecast
doesn't get to keep what the makers lose. This trader pays for the book and two fees, and the exchange earns.

The paper's reason for staying, the rebate, is gone for regular clients. From [18 March 2022](https://myforex.com/ja/news/myf22033101.html) they paid
1 basis point for a filled resting order, and from August 2023 at the latest 2 ([our list](../../catalogue/fees.csv)). By the paper's argument a maker
without a rebate withdraws sooner, so the market lags less. That might explain a part of our lower R², but it is a hypothesis. Makers may stay all the
same because many of them simply have to trade, which is a hypothesis too. In [our simulated orders](../realized-spread-term) waiting costs such a
client 20% to 30% less than hurrying, though resting orders lose on [Binance](../order-flow-imbalance) too.

We don't know what happened in 2026. The [faster connections](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) that Bybit announced in December
2025 fit the date of the fall on the Bitcoin contracts. That doesn't make them the cause, and over nine contracts the fall came later: the half second
after a strong forecast brought 0.45 basis points in late 2025, 0.46 in early 2026 and 0.30 in late 2026 ([table](results/calendar.csv)). New fees are
not the reason, because in 2026 the late rule lost even before any fee, and Bybit's move to Tokyo came too late. We do see thinner books. Over nine
contracts a trade that arrives late lost 17.7 basis points in late 2024 and 30.3 in late 2026, with the same fees, because the books of the smallest
coins became thin. On the inverse contract, too, the way through the book cost more in 2026, and the rule caught less (our own check, not in a table).
Faster rivals remain a hypothesis, although for a [simpler signal](../exploratory-latency) fewer and fewer orders still find the price that they saw.

## What Lean proves

In the paper's picture (section 4.2) a slow price follows the leader only when the two are further apart than a trade costs. So the lag can be
forecast and still isn't worth a trade. [`BitcoinLeadLag.lean`](BitcoinLeadLag.lean) makes a model of this. If the slow price is behind and the leader
can move far enough to pull it along, its next move can be forecast although that of the leader cannot. But no strategy on the slow market that closes
its positions at the end has a positive expected profit after costs. This needs a leader that cannot be forecast at all (in the paper it can be, a
little) and no trader with a lower fee.

The same file sets a bar for the R². Trades can pay only if the best forecast from what the trader knows has an R² larger than the share of the
moments in which one trades, times the square of the ratio of the cost to the usual size of the move.

[`BitcoinLeadLagOutcome.lean`](BitcoinLeadLagOutcome.lean) says what a forecast is worth. The best rule trades only while the forecast exceeds the
cost of a round trip, and it earns the part above this cost. So a forecast can pay if, and only if, it exceeds the cost at some moments. Before costs
it is worth at most the average size of the move, and at most the square root of the best R² that can be reached with the same information, times the
usual size of the move.

With our numbers a better forecast alone is not enough. On none of the nine contracts can a rule that is always in the market, as the paper's is,
earn anything even with a perfect one, unless it holds its position for over 150 half seconds, and ours turned every 12 seconds. Holding longer needs
a forecast that lasts. With an R² of 4.25%, a rule that trades in a tenth of all moments of the inverse contract must hold for over 1,000 half seconds
with a forecast that stays as good, and ours fades within minutes ([table](results/horizon.csv)). If the same rule holds for half a second, a round
trip must cost less than 0.39 basis points, while two fees at the lowest public rate alone take 3 or more. And trading more rarely means very rarely:
at the measured cost and R², trades of half a second can pay in fewer than one of 10,000 moments.

These numbers are a guide and not a bound. The proof takes our averages as true and our R² as the best that can be reached. It also assumes a single
cost, a fixed holding time and unrelated moves of neighbouring half seconds. The last two do not hold in our data: the rule closes a position when the
forecast turns, and after a strong forecast the price goes on for a while.

## Deviations and limits

- Known before the design: the development days, and the design and code of [exploratory-latency](../exploratory-latency), whose later data had been
  opened before on the same days.
- The rule has no result on nine days, all in 2025, because the book was at some moment too thin for the order. Leaving these days out probably makes
  the rule look better.
- Trades of Binance count as known after 35 milliseconds, about half of the 68 from [Tokyo to Singapore and
  back](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/).
- Our prices are mid-prices. With last trades, as in the paper, the later R² is 5.8%.
- The paper measures the depth of the book with an order as large as the median amount of money near the price. We take 10,000 or 400,000 dollars,
  whichever is nearer to it.
- Our first version took the R² from the older model, 4.4% on the development days. We changed this before the opening.
- We did not test the makers' strategy, because the books show no queue, nor the fee as the cause of the slowness, because both perpetuals have the
  same fee.
