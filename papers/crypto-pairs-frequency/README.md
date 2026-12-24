# Do pairs of coins that drift apart come back together, and does it pay?

Fil and Kristoufek (2020), [Pairs Trading in Cryptocurrency Markets](https://doi.org/10.1109/ACCESS.2020.3024619), *IEEE Access* 8, 172644–172651,
open access. The details of the rule come from the [thesis](https://dspace.cuni.cz/handle/20.500.11956/109634) of the first author (Charles University, 2019) on which the article
builds. A web search found no code of the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 2018-01 to 2019-09 | 2018-01 to 2019-09 |
| **Profit of pairs of coins, looked at every five minutes**, % per month | 11.6 | 7.99 (3.8)\* |
| … beyond pairs drawn at random, % per month | 5.07 | 5.18 (3.2)\* |
| … at the next price at which somebody traded, % per month |  | 10.6 (4.5)\* |
| Profit when looked at every hour, % per month | 3.10 | 3.31 (3.3)\* |
| The rule on the 26 most traded futures, % per month |  |  |
| Change of the profit per year, % of the average |  | −80.8 (−1.6) |

\* the 95% interval excludes “no effect”.

![Profit of pairs of coins, looked at every five minutes over time](results/effect.svg)

Data: 2312 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Pairs trading is the classic of statistical arbitrage: take two securities that move alike, wait until their prices drift apart, buy the one that fell behind, sell the one that ran
ahead, and close when they meet again. The authors try it with 26 coins on Binance from January 2018 to September 2019. Looked at once a day it earns nothing
(−0.07% per month). Looked at every five minutes it earns 11.6% per month after costs of 0.6% per trade (Table 2). Pairs drawn at random earn 6.5%, so much of the gain
comes from prices that return after a short move, and not from the choice of the pairs. The authors doubt that anybody could collect it: selling a coin short was hardly possible.

## Reproduction

The prices are public, so this is the paper's own test: the same exchange, coins and rule. The 20 pairs that moved most alike over six days are traded for three days; a pair is
opened when its gap exceeds two standard deviations, with a wait of one candle between signal and trade.

<!-- table versions: Rule, Paper, In sample, In 2018 -->
| Rule | Paper | In sample | In 2018 |
| --- | ---: | ---: | ---: |
| Every five minutes | 11.6 | 7.99 | 10.2 |
| … random pairs | 6.54 | 2.80 | 2.03 |
| … without the wait of one candle | 16.8 | 13.1 | 15.2 |
| … without costs | 22.9 | 20.3 | 22.7 |
| … at the next price at which somebody traded |  | 10.6 | 13.2 |
| … random pairs at that price |  | 4.22 | 3.53 |
| Every hour | 3.10 | 3.31 | 1.78 |
| Every day | −0.070 | 0.85 | −0.97 |
<!-- /table -->

*Profit per month in percent of the dollar that is put into the long side of a pair. The last price of a candle is the price of the trade, as in the paper.*

- **The order of the numbers is the paper's, their size is not.** With the paper's setting we get 8.0% per month (t = 3.8) instead of 11.6%. The other versions for five minutes are lower too, random
  pairs most of all: here the choice of the pairs adds 5.2 points (t = 3.2).
- **Our pairs behave differently, and we do not know why.** A pair trades 20.2 times a month instead of 14.8, stays open for 0.93 days instead of 1.6, and
  meets again in 60% of the trades instead of 37% ([table](results/behaviour.csv)). So the authors' program probably does
  something that neither text tells.
- **The five-minute tests of the paper may cover 2018 only.** This is our inference; the article says 21 months, and we could not ask. The thesis has 2018 only, and no five-minute test. Table 5
  of the article prints a mean of 0.00002, a deviation of 0.00604 and a t of 3.5 for the returns per candle. With the trades of Table 2 this fits at most some 170 trading periods; 21 months have
  210, the year 2018 has 120. For 2018 alone we get 10.2%, closer to the paper, but random pairs do not fit either way.
- **The start matters.** Begun one or two days later, the same rule earns 5.7% or 6.7% ([table](results/starts.csv)). In 2018 it earned 10.2% per month, in 2019 5.0% ([table](results/years.csv)); the
  sample is too short to call this a decline (t = −1.6).
- **The gain is used up within an hour.** After half an hour of waiting 2.9% per month is left, after an hour 0.3% ([table](results/waits.csv)).
- **It is not an old price.** In 12% of the candles of 2018 and 18% of those of 2019 a coin's price did not change. If the trade waits until somebody really traded and gets the average price of
  that candle, the profit is 10.6%. This price is on average half a candle earlier than the last one, and the profit lies between no wait (13.1%) and a full one (8.0%).

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** They name nobody. They call the market inefficient and illiquid, and warn that "it is questionable to what extent the gains could be converted to actual real-world
performance" (p. 172649).

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`CryptoPairs.lean`](CryptoPairs.lean) looks at a pair that has done what it should and come together. The rule measures the gap in standard deviations of each coin and against the pace at which
the coin moved in the formation period, but it puts a dollar on each side. So the profit is the gap at the opening, less the lead that the old pace gave to the dear coin, plus a bet on the direction of the
market. This last part vanishes only if both coins are equally restless. The gain is sure if and only if they are and the gap is wider than the difference of the old trends. A pair can therefore come
together and still lose. For two equally restless coins the trade pays exactly when the gap exceeds the cost plus that difference, divided by the standard deviation: in calm markets the same gap in
standard deviations is worth less, while the cost stays. It does not show that any pair comes together, and it treats returns as small and the entry as made at the price of the signal.

## Deviations and limits

- **What one could really do.** On this market nobody could sell most of these coins short, and the paper says so. The effect *futures* applies the rule to the 26 most traded futures of each time, where
  both sides are possible, with the average price of the next traded candle, the funding between longs and shorts, and the fee, a price step and one basis point for each of the four trades. A table adds
  the next 26 contracts and a wait of half an hour. Contracts on stable coins are left out; those on metals or stocks take part if they are traded enough.
- **Costs.** The paper charges 0.6% for a pair opened and closed, which is 0.15% for each of the four trades. In thin coins the spread alone was often more. For the futures we use the fees of the time.
- **Coins were chosen with hindsight.** The paper keeps coins that were listed during all 21 months and had the highest volume. This can flatter its own sample, and ours. For later years the list is fixed
  in advance. Some of the 26 leave Binance; they take part until then, and a pair that is open is closed at the last price, which one might not have got.
- **Errors.** The trading periods do not overlap, and t allows for their dependence. The paper's own t of 3.5 treats every candle of every pair as independent.
- **Stops of the exchange.** In February 2018 Binance stood still for 33 hours and then counted its candles from odd times for 20 hours. We move them to the next full five minutes.
- **Not repeated:** the pairs chosen by a test of cointegration, the stop-loss rules and the Sharpe ratios, which the thesis itself calls hard to compare across frequencies.
- **Random pairs** are the average of all 325 pairs instead of 30 draws of 20.
- **Known when the design was written:** that pairs trading in US stocks faded, and the reversals in coins reported in the literature. Nothing after September 2019 was computed for this rule. The download
  printed how many candles each coin has until 2026, and so which ones left.
