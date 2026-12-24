# How much of a fast backtest is invented by ignoring the delay?

Albers, Cucuringu, Howison and Shestopaloff (2025), [The good, the bad, and latency: exploratory trading on Bybit and Binance](https://doi.org/10.1080/14697688.2025.2515933),
*Quantitative Finance* 25(6), 919–947. We read the whole article in the [open copy of the University of Oxford](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76),
without its online supplement. The article names no code, and a search of the web found none.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 2023-04-14 to 2023-04-21 | 2023-04 to 2023-04 |
| **Lead-lag orders: gain after ten trigger events, at the price last seen**, basis points per order | 2.09 (22.4)\* | 1.43 (4.9)\* |
| Book imbalance orders: the same gain, basis points per order | 1.83 (20.4)\* | 1.48 (11.2)\* |
| Lead-lag: gain of all orders on paper less the gain of those that are filled, basis points per order | 0.63 | 0.82 (8.2)\* |
| Lead-lag as traded: round trip with orders of 10,000 dollars, 0.1 s late, through the book, basis points per round trip | 1.78 (1.8) | 1.25 (2.6)\* |
| … the same after trading costs |  | −10.7 (−22.5)\* |
| Eight other contracts: what an order 0.1 s late still catches of the lead of Binance in 2 s, at mid-prices, basis points per round trip |  |  |
| The same, change per year, % of its average |  |  |

\* the 95% interval excludes “no effect”.

![Lead-lag orders: gain after ten trigger events, at the price last seen over time](results/effect.svg)

Data: 211 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A trader sees a price, sends an order, and milliseconds pass before the exchange handles it. The authors sent 3.1 million of the smallest market orders to Bybit
in one week of April 2023. Only 1.354% missed the price last seen (p. 927), but almost all of these were winners: a backtest that fills all earns too much.

Two strategies on the inverse Bitcoin contract show it (section 7.1). They decide after each *trigger*, a millisecond in which one of nine Bitcoin markets
traded more than 9,500 dollars; buys and sells alternate. **Lead-lag** buys when Binance rose by 1.5 basis points (hundredths of a percent) in half a second and
Bybit is 2.5 cheaper than its usual gap to Binance. **Book imbalance** buys when the best bid holds 400,000 dollars and buying as much would cost 3.5 basis
points more than the best ask. Both sell in the opposite case. The gain is the change of the best price until ten triggers later, 1.48 seconds on average: on
paper 2.086 basis points per lead-lag order, but 1.455 for those really filled (Table 8). Bybit's lowest public fee was 3: both lose money even on paper (p. 943).

## Reproduction

Contract, week and hours are the paper's; the orders are rebuilt from public archives, because the real ones are private. A decision uses the last book before its
trigger and Binance's trades up to it. The order meets the next book, up to 0.1 second later. Theirs needed milliseconds.

<!-- table paper -->
| In the paper's week | Lead-lag, paper | Lead-lag, ours | Imbalance, paper | Imbalance, ours |
| --- | ---: | ---: | ---: | ---: |
| Orders | 624 | 4,533 | 466 | 271 |
| Gain on paper, bp | 2.09 | 1.43 | 1.83 | 1.48 |
| Filled at the price seen % | 61.1 | 41.3 | 75.5 | 65.7 |
| Gain of the filled orders, bp | 1.46 | 0.61 | 1.52 | 1.05 |
| Gain of market orders, bp | 1.37 | 0.49 | 1.44 | 0.86 |
| … one book later, bp |  | 0.17 |  | 0.66 |
| Round trip on paper, bp | 3.69 | 4.25 | 3.87 | 6.45 |
| … of market orders, bp | 1.78 | 2.37 | 2.32 | 5.18 |
| … of 10,000 dollars, 0.1 s late, bp |  | 1.25 |  | 3.89 |
<!-- /table -->

- **The paper gain is there, but smaller for lead-lag:** 1.43 instead of 2.086. Imbalance has 1.48 instead of 1.834.
- **The loss is larger.** Filled lead-lag orders earned 0.82 less than on paper, not 0.631; 41% got the price seen, not 61%. One book later 0.17 of 1.43 is left.
- **It hits the winners.** For a buy and a sell order at every trigger, 9.2% missed the price seen: 48% of those that would then have gained and 0.20% of the
  others, for which the paper's model has 0.088% (Table 6).
- **What our choices do** (`results/variants.csv`). The lead-lag gain on paper is anything from 0.30 to 1.60, by the clocks, the price seen and the later price;
  one book later 0.11 to 0.28 is left. We send seven times as many lead-lag orders, probably because our prices are older and coarser.

## After the sample

TODO after opening

## Can it be traded?

A trader is always long or short 5,000 dollars and turns round at each signal with an order of 10,000, at least 0.1 second late and through the book. In the
paper's week that left 1.25 basis points per round trip; two fees of 6 make it a loss of 10.7. TODO after opening

## Who pays

**In the authors' view.** Whoever left an old price in the book. A public signal jumps and everybody races for the same quote: "Any maker(s) who failed to
cancel in time have a corresponding negative instantaneous return" (p. 931). They measure no maker's loss. The second payer is the trader who believes his
backtest: "obvious" signals are "more crowded" and fail more often (p. 944).

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`ExploratoryLatency.lean`](ExploratoryLatency.lean) starts from the lottery of section 5.1: our order, those of our rivals and the messages that withdraw the
quote arrive in random order. Every further rival lowers our chance to be filled (equation 16). So if a larger gain never brings fewer rivals, the filled orders
earn at most what the backtest says, and less as soon as one moment has both a larger gain and more rivals than another. The strategy earns money exactly when
its paper gain exceeds the cost of a trade plus what the backtest invents; if it does not even cover the cost, it cannot earn money in this model. That larger
gains bring more rivals is an assumption: the failure rates above fit it, but we see no rival. All messages are equally fast and the number of makers is fixed.

## Deviations and limits

- **The delay is longer than the paper's.** Its few milliseconds lie between two of our books, so 0.631 and 1.782 cannot be matched. Last trades of Binance stand
  for its quotes, which are not public for that week. The published t-values are ours, from Tables 8 and 9.
- **An error found in review.** A first version let the signal see the trades of Binance until the end of the step of 0.1 second, after the trigger, and still paid
  the older price; it also counted the later triggers from there. It gave 2.27 and the word "reproduced". Now everything happens at the trigger: 1.43, "partly".
- **Which price is the one last seen?** The paper decides on the last book received (section 7.1), so we take the one before the trigger; the one after it gives
  0.51. The later price is the first book after the later trigger; the last one before it gives 0.80.
- **We use three of nine markets,** those of 62% of the paper's triggers (Table 3), so we read the later price after six, not ten; ten give 1.60. Ours are more
  frequent (1.6 million, not 0.96), we do not know why; six last 1.74 seconds on average, the paper's ten 1.48.
- **Clocks.** Trades of Binance count as known after 35 milliseconds, about half of the [68 from Tokyo to Singapore and back](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/). The two clocks may differ.
- **The main effect was chosen on the sample.** We meant to take imbalance, the first column of Table 8. After four days of the paper's week we took lead-lag:
  it was closer then, has many more orders, and suits contracts whose best prices never hold 400,000 dollars. Now imbalance is closer; we do not change again.
- **Other contracts:** an event is a lead of Binance above the 99% quantile of the four sampled days before, held two seconds. Where the price step is large, the
  paper's microprice leans to the thicker side, so a part of this lead is book imbalance. Observations are days, but hours in the paper's week.
- **Known when the design was written:** the shared days from January to April 2023, and the paper's later experiments (Binance in July 2023, Ether in October
  2024), where good orders also failed more often. We used the latter for nothing.
