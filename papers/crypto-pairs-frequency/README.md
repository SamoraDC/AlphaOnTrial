# Do pairs of coins that drift apart come back together, and does it pay?

Fil and Kristoufek (2020), [Pairs Trading in Cryptocurrency Markets](https://doi.org/10.1109/ACCESS.2020.3024619), *IEEE Access* 8, 172644–172651,
open access. The article builds on the [thesis](https://dspace.cuni.cz/handle/20.500.11956/109634) of the first author (Charles University, 2019), and
we took the details of the rule from there. A web search found no code by the authors.

> **Summary.** The paper takes two coins that usually move alike. When their prices drift apart, it buys the coin that fell behind and sells the one
> that ran ahead, and it closes both positions when the two meet again. With prices every five minutes this earned 11.6% a month after costs. With the
> same data we find 8.0%. The gain shrank fast, already before the paper was printed in September 2020: it was 10.2% a month in 2018 and 4.4% in 2019.
> Since October 2019 the average has been −1.3%, which may be chance. The coins still come back together, but opening and closing a pair now gains
> about 0.5% before costs, and it costs 0.6% if the paper's assumption is right. In the most traded futures, where short selling is possible, no
> profit is shown either, so we cannot show that the rule can be traded today. The payers were probably people who traded small coins in a hurry, but
> the data do not show who traded.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **mostly gone** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 2018-01 to 2019-09 | 2018-01 to 2019-09 | 2019-10 to 2026-11 | 2019-10 to 2020-09 | 2020-10 to 2026-11 |
| **Profit of pairs of coins, looked at every five minutes**, % per month | 11.6 | 7.99 (3.8)\* | −1.32 (−1.3) | −1.50 (−0.5) | −1.29 (−1.3) |
| … beyond pairs drawn at random, % per month | 5.07 | 5.18 (3.2)\* | 0.98 (1.4) | 1.35 (0.5) | 0.92 (1.3) |
| … at the next price at which somebody traded, % per month |  | 10.6 (4.5)\* | −2.55 (−2.3)\* | −0.22 (−0.1) | −2.93 (−2.6)\* |
| Profit when looked at every hour, % per month | 3.10 | 3.31 (3.3)\* | −0.64 (−0.8) | 0.67 (0.3) | −0.85 (−1.0) |
| The rule on the 26 most traded futures, % per month (data 2020-03 to 2026-11) |  |  | 2.09 (1.5) |  | 1.75 (1.1) |
| … the same after trading costs |  |  | −2.45 (−1.7) |  | −2.69 (−1.7) |
| Change of the profit per year, % of the average (data 2018-01 to 2019-09) |  | −80.8 (−1.6) |  |  |  |

\* the 95% interval excludes “no effect”.

- Left after the sample: **−17%** of the effect in the sample (95% interval −55% to 9%). The drop is 9.31 (t = 4.00, p < 0.001).
- Half-life, if it decayed exponentially from the end of the sample: 0 years (95% interval 0 to 0.44 years).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect that would be found with a probability of 80% is 2.85. If half of the effect were lost, this would show as a drop with probability 51%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2019-09, from 8.62 to −1.39, p = 0.001 (searched from 2018-06 to 2026-06).

![Profit of pairs of coins, looked at every five minutes over time](results/effect.svg)

Data: 48,887 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `72256b7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Take two securities that move alike, wait until their prices drift apart, buy the one that fell behind, sell the one that ran ahead, and close when
they meet again. The authors try this with 26 coins on Binance from January 2018 to September 2019. If the rule looks at prices once a day, it earns
nothing (−0.07% per month). If it looks every five minutes, it earns 11.6% after costs of 0.6% per round trip, that is, for opening and closing a pair
(Table 2). Pairs drawn at random earn 6.5%, so much of the gain comes from prices that return after a short move, and not from the choice of the
pairs.

## Reproduction

This is the paper's own test: the same exchange, coins and rule. The rule takes the 20 pairs that moved most alike over six days and trades them for
the next three days. It opens a pair when the gap between the two coins exceeds two standard deviations, and it waits one candle (one interval between
two looks at the price) between the signal and the trade.

<!-- table versions: Rule, Paper, In sample, In 2018, Later -->
| Rule | Paper | In sample | In 2018 | Later |
| --- | ---: | ---: | ---: | ---: |
| Every five minutes | 11.6 | 7.99 | 10.2 | −1.32 |
| … random pairs | 6.54 | 2.80 | 2.03 | −2.30 |
| … without the wait of one candle | 16.8 | 13.1 | 15.2 | 3.65 |
| … without costs | 22.9 | 20.3 | 22.7 | 9.71 |
| … at the next price at which somebody traded |  | 10.6 | 13.2 | −2.55 |
| … random pairs at that price |  | 4.22 | 3.53 | −2.62 |
| Every hour | 3.10 | 3.31 | 1.78 | −0.64 |
| Every day | −0.070 | 0.85 | −0.97 | 0.67 |
<!-- /table -->
*Percent per month of the dollar on the long side of a pair, at the last price of a candle as in the paper. "Later" is October 2019 to November 2026.*
- **The pattern is the paper's, the size is not.** We get 8.0% per month (t = 3.8; the t-value is the estimate divided by its standard error) instead
  of 11.6%. We also get less in the other five-minute versions, above all for random pairs. The choice of the pairs adds 5.2 percentage points (t =
  3.2), about as much as in the paper. The hourly rule matches: 3.31% against 3.10%.
- **Our pairs behave differently, and we do not know why.** A pair trades 20.2 times a month instead of 14.8, stays open for 0.93 days instead of 1.6,
  and meets again in 60% of the trades instead of 37% ([table](results/behaviour.csv)). The authors' program probably does something that neither the
  article nor the thesis mentions.
- **The five-minute tests of the paper may cover 2018 only.** This is our inference. The thesis covers 2018 only. Table 5 of the article gives the
  mean (0.00002), the standard deviation (0.00604) and the t (3.5) per candle; together with the number of trades in Table 2, these fit at most some
  170 trading periods. The 21 months of the sample have 210 such periods, the year 2018 about 120. For 2018 alone we get 10.2%, which is closer to the
  paper, but the result for random pairs fits neither period.
- **The first day and the speed matter.** If the first period begins one or two days later, the rule earns 5.7% or 6.7% in the sample
  ([table](results/starts.csv)). If the trader waits half an hour after the signal, 2.9% is left after costs; after an hour, 0.3%
  ([table](results/waits.csv)).
- **In the sample, old prices do not explain the profit.** The last price of a candle can be an old one, if nobody traded; in 2018 the price did not
  change in 12% of the candles. In another version the trade waits for a candle in which somebody really traded and gets the average price of that
  candle, on average half a candle earlier than in the main version. Then the profit is 10.6%, between the results without a wait (13.1%) and with a
  full candle of waiting (8.0%).

## After the sample

**The profit was gone within about two years:** 10.2% per month in 2018, 4.4% in 2019, −0.8% in 2020 and never above 2% since
([table](results/years.csv)). Single years are noisy: the decline within the sample is not proven on its own (t = −1.6). Since October 2019 the
average is −1.32%, which may be chance (t = −1.3). The verdict *mostly gone* means: not shown to be above zero, and less than half of the old profit
is left. The 95% interval allows at most 9% of it. The data are sufficient to say so: an unchanged profit would almost surely have been visible.
- **The profit disappeared before the article was printed.** In the year between the end of the sample and the publication the rule already lost 1.50%
  per month. That year alone proves little (interval −7.8% to 4.8%), but the years after it look the same (−1.29%). The most likely single break is
  September 2019, the month in which the thesis was defended. We consider this a coincidence: the other versions put the break anywhere between
  October 2018 and September 2022.
- **Prices still come back, but too little.** Before costs the rule earned 20.3% per month in the sample and still 9.7% later; about 18 round trips a
  month per pair cost more than that. Looking every hour instead of every five minutes does not help (−0.64%). The pairs that moved most alike did
  better than random ones by 0.98 percentage points, which may be chance (t = 1.4).
- **For the later years even these numbers are too favourable.** In 2025 the price did not change in 54% of the candles, so the last price is often an
  old one at which nobody could trade. In the version that waits for the next real trade, the decline came later: this version earned 3.9% in 2021,
  but −6.3% in 2023, and it has lost in every year since. Its average since October 2019 is −2.55% (t = −2.3), but this is only one of several
  versions.

## Can it be traded?

A profit is **not shown**, because the gain is smaller than the costs. Most of the paper's coins could hardly be sold short. On the 26 most traded
futures, where one can both buy and sell short, the rule earned 2.09% per month before costs, and even this may be chance (t = 1.5, interval −0.8% to
4.9%). The costs are the [fee valid on the day](../../catalogue/fees.csv), a price step and one basis point (0.01%) per trade, and funding, the
payments between the buyers and sellers of a future. After them the result is −2.45% (t = −1.7): a loss, but not a proven one. The problem is not a
lack of data: the interval leaves room for a profit of at most 0.4%.

The next 26 contracts by traded value kept 1.84% after costs with a wait of five minutes and 0.16% with a wait of half an hour
([table](results/contracts.csv)). This is an idea for another study, not a result: it is the best of four versions, it has not been tested on other
data, and these less traded contracts may cost more than we charge. We did not measure how much money the rule could take.

## Who pays

**In the authors' view.** They do not say who loses. They call intraday prices inefficient, write that selling short "tends to be literally
impossible" here (p. 172647), and find it "questionable to what extent the gains could be converted to actual real-world performance" (p. 172649).

**In the data.** The money that the rule earned was lost by people who bought the coin that had run ahead or sold the one that had fallen behind. Two
observations fit people in a hurry. First, random pairs earned 2.80% after costs in the sample. This may be chance, but it agrees with the paper: a
price moved too far and came back, without any link between the two coins. Second, the gain was made in the first minutes: 13.1% without a wait, 8.0%
after five minutes, 0.3% after an hour. But a dealer who was slow to adjust the quotes would leave the same pattern, and candles do not show who
traded. *Who lost is a hypothesis.* For daily prices there is support for it: bets on a reversal pay mostly in small coins with little trading
(Bianchi, Babiak and Dickerson [2022](https://doi.org/10.2139/ssrn.3239670); Zaremba and co-authors
[2021](https://doi.org/10.1016/j.irfa.2021.101908)), and the first of these papers explains this as the reward of those who take the other side.

**Why they accept it.** Whoever wants to get out of a small coin at once does not compare it with another coin, and a loss of about 1% per round trip
seems small to somebody who acts out of fear or hope. *Hypothesis.* Since then the roles have changed: if a round trip costs 0.6%, whoever follows the
rule pays the exchange and those who quote the prices more than the return of the two prices still brings.

**What changed.** There are four possible reasons for the decline, and our numbers can separate some of them:
- *Luck of the sample:* this hardly explains all of it. The t of 4.0 for the drop of 9.3 percentage points takes into account the noise of the sample,
  but not that the authors chose the best of three frequencies and two methods.
- *Costs:* they do not explain the decline in our numbers. The test charges 0.6% in all years, and it was the gain before costs that fell. We did not
  measure what it really cost to trade the coins, then and now.
- *Coins that are hardly traded any more:* this was not the reason at first. In 2021 the price did not change in 15% of the candles, not much more
  than in 2018, and the rule earned only 1.4%. But it could explain the losses since 2023 in the version that waits for the next real trade: trading
  of coins against bitcoin has [fallen since 2022](https://coinedition.com/stablecoins-lead-altcoin-trading-surge-as-btc-pair-volumes-drop/). *Not a
  proven cause.*
- *Competitors, or losers who left:* these explanations remain, and we cannot separate the two. Price differences that arbitrage could use shrank
  greatly from April 2018 on, at the same time as informed trading increased (Crépellière, Pelster and Zeisberger
  [2023](https://doi.org/10.1016/j.finmar.2023.100817)). Binance opened [margin
  trading](https://www.theblock.co/news/markets/2019-07-11-margin-trading-at-binance-goes-live-30779) in July 2019, but for only four of the 26 coins
  at first. *Hypothesis.*

## What Lean proves

[`CryptoPairs.lean`](CryptoPairs.lean) first takes a pair that has come together. The rule measures the gap in standard deviations but puts a dollar
on each side. So the profit before costs has three parts: the gap, turned into returns; less the lead that the coin that ran ahead would have gained
anyway if both coins had kept their old trends; plus a bet on the direction of the coin that fell behind. The gain is sure only if both coins are
equally volatile, which hardly ever happens. So a pair can come together and still lose. The third theorem does not assume that the pair comes
together. It assumes that some parts of the gap, open on average at the signal, are expected to shrink by a fixed share from one look at the prices to
the next, and that the rest is a fair game, which on average brings neither gain nor loss. Then a pair pays on average only if the closing parts that
are still open when the trader arrives exceed the cost. This can be true only up to one last delay, however long the trader holds the pair. The
theorem does not cover shares that change over time or a rule that closes when the prices meet; the holding time is fixed in advance.

**What went wrong.** [`CryptoPairsOutcome.lean`](CryptoPairsOutcome.lean) proves that looking more often helps only if the added round trips pay for
themselves. We can compute the gain of the average round trip from the profit before and after costs: it was 0.99% in the sample and 0.53% later,
against a cost of 0.6%; on the futures it was less than half of the cost. If waiting never helps, every wait up to an hour paid in the sample, and
later no wait of five minutes or more did. These numbers are averages with an error, measured at the last price of a candle, and the 0.6% is an
assumption.

## Deviations and limits

- **What could overturn the conclusion:** the authors' program, if it follows a rule that we do not know; a trader who pays much less than we charge,
  since the rule still gains before costs on the paper's coins; or a test of the less traded futures with real quotes. The decline itself is more
  certain: we also see it without costs, with hourly prices and at the next real trade.
- **Costs.** The paper's 0.6% is 0.15% for each of four trades. A regular client paid 0.10% in fees; in little traded coins the spread, the gap
  between the best buying and selling price, may take more than the rest.
- **Futures** are another market, quoted in dollars. Contracts on stable coins, which are always worth about a dollar, are left out; those on metals
  or stocks are included if they are traded enough.
- **Coins were chosen with hindsight:** those listed during all 21 months, with the highest volume. This can make the result in the sample look too
  good. After the sample the list stays fixed and becomes outdated, which works against the rule: on average 9.7 of the 26 coins were left in 2026.
  When a coin is delisted, an open pair is closed at its last price.
- **Errors.** The trading periods do not overlap, and our t takes into account that they may depend on each other. The paper's own t of 3.5 seems to
  treat every candle of every pair as independent.
- **Not repeated:** the paper's second way to choose pairs (cointegration), its rules that stop a loss, and its Sharpe ratios (gain per unit of risk).
  Random pairs are the average of all pairs (325 in the sample), not 30 draws of 20. Some candles of February 2018 begin at irregular times; we moved
  them to the five-minute grid.
- **Known when the design was written:** that pairs trading in US stocks faded, that price moves of coins are said to reverse, and, from the download,
  which coins were no longer listed in 2026.
