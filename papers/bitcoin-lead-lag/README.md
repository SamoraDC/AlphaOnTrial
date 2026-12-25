# Can a slow Bitcoin market be forecast, and does that pay?

Albers, Cucuringu, Howison and Shestopaloff (2021), [Fragmentation, Price Formation and Cross-Impact in Bitcoin Markets](https://doi.org/10.1080/1350486X.2022.2080083),
*Applied Mathematical Finance* 28(5), 395–448, online in June 2022. We read the journal version, [open at Oxford](https://ora.ox.ac.uk/objects/uuid:c124591c-2dc9-4bbb-90a8-ebc4d7f2caf8),
and the appendix of the [first version](https://arxiv.org/abs/2108.09750) of August 2021. We searched the web and GitHub and found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2021-02-22 to 2021-03-01 |
| **Bybit's inverse Bitcoin perpetual: next 0.5 s explained out of sample**, R² in % | 28.9 |
| Bybit's USDT Bitcoin perpetual: the same, R² in % | 21.9 |
| Nine contracts: what the trades of Binance add to the books and trades of Bybit, points of R² |  |
| The paper's rule on the inverse contract, 0.1 s late, 10,000 dollars through the book, before fees (paper: best price, no delay), basis points per round trip | 4.74 |
| Nine contracts: loss in 10 s of resting orders hit on the side of a strong forecast, beyond that of all others, basis points |  |
| Change of the main R² per year, % of its average |  |

\* the 95% interval excludes “no effect”.

![Bybit's inverse Bitcoin perpetual: next 0.5 s explained out of sample over time](results/effect.svg)

Data: 260 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Bitcoin trades on many exchanges at once. The authors recorded the order books and trades of 14 markets for eight days of 2021. A regression on the book,
the recent trades, the recent price moves and the price gaps of all 14 explains much of the next half second of the slow markets, on days that it had not seen: 28.9% of the variance
(the R²) for Bybit's inverse perpetual, a future without an end that is settled in Bitcoin, and 9.4% for the leader, Binance's USDT perpetual (Table 4).

**Why it mattered.** A trader who buys at the best price when the forecast is high, and turns his position when it is low, gained 19,811 basis points
(hundredths of a percent) in two days on that contract before fees and lost 11,509 after them (Table 5). The two sums imply 4,176 trades of 4.74 basis
points against a fee of 7.5. With the usual fee the rule lost on all 14 markets, with the lowest one it gained on four. The authors conclude that a market
is slow *because* its fee is high, so that its slowness is no gift. The simulation has no delay, and the best price often holds under 1,000 dollars (p. 419).

## Reproduction

The recording is private and free books of Bybit begin in 2023: *not testable*. We run the model on the three of the 14 markets with free data on every
shared day, Bybit's inverse and USDT perpetuals and Binance's USDT perpetual, on ten days from January to June 2023. The regression learns on the first 18
hours of a day and is tested on the 6 that follow, in the proportion of the paper: six days and the next two.

<!-- table paper -->
| Out of sample | Paper | Development |
| --- | ---: | ---: |
| Inverse, next 0.5 s % | 28.9 | 5.39 |
| Inverse, next 1 s % | 32.0 | 7.07 |
| USDT, next 0.5 s % | 21.9 | 7.26 |
| USDT, next 1 s % | 28.0 | 8.89 |
| Inverse, last trades for prices % | 28.9 | 5.53 |
| Inverse, model of the four sampled days before % |  | 4.35 |
| Inverse, 0.5 s that begin 0.1 s later % |  | 3.95 |
| Inverse, without Binance % |  | 4.62 |
| Rule on the inverse: round trips a day | 2,088 | 4,602 |
| … gain of each at the best price, no delay, bp | 4.74 | 2.04 |
<!-- /table -->

The direction is the paper's: a whole second is easier to forecast than half of one, the trades of Binance help, and the rule gains before fees when
nothing delays it. But the R² is only a fifth to a third of the published one. We see three reasons and cannot separate them, so only the course of our R²
over the years, not its level, can show a decay:
- **Eleven markets are missing**, among them those of Huobi, which the paper counts with Binance as leaders.
- **We see less often.** Our steps last 0.1 seconds, theirs 0.05 (p. 400). If the trades of Binance were known 0.1 seconds earlier than we assume,
  the R² would be 8.8% instead of 5.4%, and Binance would add 4.2 points to it instead of 0.8. Much of the lag is over before our next book.
- **It is another time.** The thin side of the contract's own book alone explains 3.6%, in the paper 16.3% (Table 2; ours in `results/single.csv`).

## After the sample
TODO after opening

## Can it be traded?
TODO after opening

## Who pays

**In the authors' view** it is the market makers of the slow market, whose resting orders are hit before they withdraw them. They stay because the exchange pays
them: "a larger amount of adverse selection can be compensated for by the maker rebate" (p. 422), 2.5 basis points per filled order on Bybit then (p. 435). In a
test with real money in July 2021 the authors' own resting orders on this contract lost 4.47 basis points per round trip and got 5 back (p. 443). Bots that
never withdrew an order saw the price move 2.28 against them in ten seconds, those that did 1.24 (Tables 11 and 12).

**In the data. Why they accept it. What changed.** TODO after opening

## What Lean proves

[The proof](BitcoinLeadLag.lean) makes a model of section 4.2: a slow price follows a leading one only when the two are further apart than a trade costs. First,
the next move of the slow price can then be forecast although that of the leader cannot. Second, no strategy on the slow market has a positive expected profit
after costs: on every path it earns at most what the same positions earn on the leading market for free, and that is nothing on average if nobody can forecast the
leader. Third, trades on any forecast, in this model or not, can pay only if the R² for the move until they are closed is larger than the share of the moments
in which one trades, times the square of the cost over the usual size of that move. So a high R² and a loss after fees belong together. Our R² is for half a
second; the rule holds longer, so the two must not be mixed. The proof does not show that real arbitrageurs stop exactly at their cost or that the leader cannot
be forecast (the paper finds that it can, a little). Traders whose fee is lower than the one that sets the gap are outside the second theorem.

## Deviations and limits

- **Prices** are mid-prices, halfway between best bid and best ask. The paper takes last trades; an old one is easy to "forecast". Our R² would be 5.5%.
- **Features.** The paper measures each side of the book with an order as large as the median money within five basis points. We take the nearer of 10,000 and
  400,000 dollars, on the main contract two to six times too little, and add the classical imbalance (equation 2). A logarithm bends the trade flow where the
  paper fits steps. Windows are fixed: 0.5 seconds for flows and past moves, 19 for the usual gap.
- **Clocks.** Trades of Binance count as known after 35 milliseconds, half of the 68 from [Tokyo to Singapore and back](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/).
  The authors received all data in Singapore too (p. 400). The two clocks may differ, and 0.1 seconds matter, as shown above.
- **Two models.** The rule trades on a regression on the four sampled days before, 15 to 60 days old. Our first version took the R² from it too: 4.4% on
  the development days. We changed that before any later day was read, because the paper tests right after it learns.
- **The paper's fees may be half of what its rule pays.** Its profit is the difference of the average prices times the number of trades (p. 419), the gain
  of someone always one unit long or short, who trades two units at each turn. It takes off one fee per trade; our round trips pay two.
- **Not tested**: the makers' strategy, as the books show no place in the queue, and the fee as the cause, as both perpetuals of Bybit have the same fee.
- **Known when the design was written**: the ten development days, and the design and code of [exploratory-latency](../exploratory-latency), a later paper
  by the same authors, opened before on the same contracts and days with a simpler signal, the gap to Binance. We did not read its later results.
