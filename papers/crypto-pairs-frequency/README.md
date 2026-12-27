# Do pairs of coins that drift apart come back together, and does it pay?

Fil and Kristoufek (2020), [Pairs Trading in Cryptocurrency Markets](https://doi.org/10.1109/ACCESS.2020.3024619), *IEEE Access* 8, 172644–172651,
open access. The article builds on the first author's [thesis](https://dspace.cuni.cz/handle/20.500.11956/109634) (Charles University, 2019), and we
took the details of the rule from there. We searched the web for the authors' code and found none.

> **Summary.** They do come back together, but the trade stopped covering its costs before the article was printed. The rule takes two coins that
> usually move alike, buys the one that fell behind, sells the one that ran ahead, and closes both when their prices meet. Opening and closing a pair
> now gains about 0.5% before costs, and it costs 0.6% if the paper's assumption is right. In the paper's own sample, looking at prices every five
> minutes, the rule still made 8.0% a month after costs in our replication (11.6% in the paper), with 10.2% in 2018 and 4.4% in 2019. Since October
> 2019 it has averaged −1.3%, which isn't clearly different from zero. On the most traded futures, where short selling is possible, we can't show a
> profit either. The money probably came from people who traded small coins in a hurry, although we can't see who traded.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **−17%** of the effect is left (95% interval −55% to 9%). The drop is 9.31 (t = 4.00, p < 0.001).
- If the effect decayed exponentially from the end of the sample, its half-life is 0 years (95% interval 0 to 0.44 years).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 51%. The smallest effect found with a probability of 80% is 2.85.
- If there was one sudden break, its most likely date is 2019-09, from 8.62 to −1.39 (p = 0.001, searched from 2018-06 to 2026-06).

![Profit of pairs of coins, looked at every five minutes over time](results/effect.svg)

Data: 48,887 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`72256b7`](https://github.com/SamoraDC/AlphaOnTrial/blob/72256b73ce/papers/crypto-pairs-frequency/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Take two securities that move alike and wait until their prices drift apart. Then buy the one that fell behind, sell the one that ran ahead, and close
when they meet again. The authors try this with 26 coins on Binance from January 2018 to September 2019, and the result depends on how often the rule
looks. Once a day it earns nothing (−0.07% a month). Every five minutes it earns 11.6%, after costs of 0.6% per round trip (Table 2). Pairs drawn at
random still earn 6.5%, so much of the gain comes from prices that snap back after a short move, whichever coins are paired.

## Reproduction

With the paper's own exchange, coins and rule we get its pattern but not its size: 8.0% a month (t = 3.8) instead of 11.6%. The rule takes the 20
pairs that moved most alike over six days and trades them for the next three. It opens a pair when the gap between the two coins exceeds two standard
deviations, and it waits one candle between the signal and the trade.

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

The other five-minute versions come out lower too, above all the random pairs. The choice of the pairs, however, adds about as much as in the paper,
5.2 percentage points (t = 3.2), and the hourly rule matches, with 3.31% against 3.10%.

Our pairs also behave differently, and we don't know why. A pair trades 20.2 times a month instead of 14.8, stays open for 0.93 days instead of 1.6,
and meets again in 60% of the trades instead of 37% ([table](results/behaviour.csv)). The authors' program probably does something that neither the
article nor the thesis mentions.

It may also be that the paper's five-minute tests cover only 2018, as the thesis does. We infer this from two tables of the article. Table 5 gives the
mean (0.00002), the standard deviation (0.00604) and the t (3.5) per candle. Together with the number of trades in Table 2, these fit at most some 170
trading periods, while the 21 months of the sample have 210 and the year 2018 about 120. For 2018 alone we get 10.2%, which is closer to the paper.
The random pairs, however, fit neither period.

The result is sensitive to timing. If the first period begins one or two days later, the rule earns 5.7% or 6.7% in the sample
([table](results/starts.csv)). If the trader waits half an hour after the signal, 2.9% is left after costs, and after an hour 0.3%
([table](results/waits.csv)).

Could old prices have made the profit? If nobody trades in a candle, its last price is an old one, and in 2018 the price did not change in 12% of the
candles. So we ran a version that waits for a candle with a real trade in it and gets the average price of that candle, on average half a candle
earlier than in the main version. It earns 10.6%, between the results without a wait (13.1%) and with a full candle of waiting (8.0%). In the sample,
then, old prices do not explain the profit.

## After the sample

The profit was gone within about two years. It was 10.2% a month in 2018, 4.4% in 2019, −0.8% in 2020 and never above 2% since
([table](results/years.csv)). Single years are noisy, and the decline within the sample is not proven on its own (t = −1.6). But the average since
October 2019 is −1.32%, which may be chance (t = −1.3), and the 95% interval allows at most 9% of the old profit. An unchanged profit would almost
surely have been visible.

It went before the article was printed in September 2020. In the year between the end of the sample and the publication the rule already lost 1.50% a
month. That year alone proves little (interval −7.8% to 4.8%), but the years after it look the same (−1.29%). If there was a single break, its most
likely date is September 2019, the month in which the thesis was defended. We consider this a coincidence, because the other versions put the break
anywhere between October 2018 and September 2022.

Prices still come back, but too little. Before costs the rule made 20.3% a month in the sample and still 9.7% later, and about 18 round trips a month
per pair cost more than that. Looking every hour instead of every five minutes doesn't help (−0.64%). The pairs that moved most alike did better than
random ones by 0.98 percentage points, but that may be chance as well (t = 1.4).

For the later years even these numbers are too favourable. In 2025 the price did not change in 54% of the candles, so the last price is often an old
one at which nobody could trade. The version that waits for the next real trade declined later. It earned 3.9% in 2021 but lost 6.3% in 2023, and it
has lost in every year since. Its average since October 2019 is −2.55% (t = −2.3), though this is only one of several versions.

The authors' program could still change this picture, if it follows a rule that we don't know. The decline itself is more certain, since we also see
it without costs, with hourly prices and at the next real trade.

It was the gain before costs that fell. Our test charges 0.6% in all years, so in our numbers costs do not explain the decline. (We did not measure
what it really cost to trade these coins, then and now.) Luck hardly explains all of it. The t of 4.0 for the drop of 9.3 percentage points takes the
noise of the sample into account, but not that the authors chose the best of three frequencies and two methods.

Thin trading wasn't the reason at first. In 2021 the price did not change in 15% of the candles, not much more than in 2018, and the rule earned only
1.4%. It could explain the losses since 2023 in the version that waits for the next real trade, because trading of coins against bitcoin has [fallen
since 2022](https://coinedition.com/stablecoins-lead-altcoin-trading-surge-as-btc-pair-volumes-drop/), but that isn't proven. This leaves competitors,
or losers who went away, and we can't separate the two. Price differences that arbitrage could use shrank greatly from April 2018 on, at the same time
as informed trading increased (Crépellière, Pelster and Zeisberger [2023](https://doi.org/10.1016/j.finmar.2023.100817)). Binance opened [margin
trading](https://www.theblock.co/news/markets/2019-07-11-margin-trading-at-binance-goes-live-30779) in July 2019, but for only four of the 26 coins at
first. Neither is shown to be the cause.

## Can it be traded?

On the 26 most traded futures the rule made 2.09% a month before costs and −2.45% after them. We turned to futures because most of the paper's coins
could hardly be sold short. Even the 2.09% may be chance (t = 1.5, interval −0.8% to 4.9%), and the −2.45% is a loss, but not a proven one (t = −1.7).
So we can't show a profit, and there isn't much room for one: the interval ends at 0.4%. The costs are the [fee valid on the
day](../../catalogue/fees.csv), a price step and one basis point per trade, and funding.

The next 26 contracts by traded value kept 1.84% after costs with a wait of five minutes, and 0.16% with a wait of half an hour
([table](results/contracts.csv)). That is an idea for another study and not a result. It's the best of four versions, it has not been tested on other
data, and these less traded contracts may cost more than we charge. Real quotes for them could change our answer. So could a trader who pays much less
than we charge, since the rule still gains before costs on the paper's coins. We did not measure how much money it could take.

## Who pays

Probably people in a hurry, but candles don't show who traded, so this stays a hypothesis. The rule's money was lost by traders who bought the coin
that had run ahead or sold the one that had fallen behind, and two observations fit people who couldn't wait. Random pairs earned 2.80% after costs in
the sample. That may be chance, but it agrees with the paper: a price moved too far and came back, without any link between the two coins. And the
gain was made in the first minutes, with 13.1% for no wait, 8.0% after five minutes and 0.3% after an hour. A dealer who was slow to adjust the quotes
would leave the same pattern, though.

For daily prices other studies give some support. Bets on a reversal pay mostly in small coins with little trading (Bianchi, Babiak and Dickerson
[2022](https://doi.org/10.2139/ssrn.3239670); Zaremba and co-authors [2021](https://doi.org/10.1016/j.irfa.2021.101908)), and the first of these
papers explains this as the reward of those who take the other side. Fil and Kristoufek don't say who loses. They call intraday prices inefficient,
write that selling short "tends to be literally impossible" here (p. 172647), and find it "questionable to what extent the gains could be converted to
actual real-world performance" (p. 172649).

If it was people in a hurry, we can guess why they accepted the loss. A trader who wants to get out of a small coin at once doesn't compare it with
another coin, and about 1% per round trip seems small in a moment of fear or hope. Since then the roles have changed. If a round trip costs 0.6%, the
follower of the rule pays the exchange and the dealers who quote the prices more than the return of the two prices still brings.

## What Lean proves

A pair can come together and still lose money. The rule measures the gap in standard deviations but puts a dollar on each side, and
[`CryptoPairs.lean`](CryptoPairs.lean) shows what this does. Once a pair has come together, its profit before costs is the gap, turned into returns,
less the lead that the leading coin would have gained anyway if both had kept their old trends, plus a bet on the direction of the coin that fell
behind. The gain is sure only if both coins are equally volatile, which hardly ever happens.

The last theorem of that file does not assume that the pair comes together. It assumes that some parts of the gap, open on average at the signal, are
expected to shrink by a fixed share from one look at the prices to the next, and that the rest is a fair game. Then a pair pays on average only if the
closing parts that are still open when the trader arrives exceed the cost. This can be true only up to one last delay, however long the trader holds
the pair. The theorem doesn't cover shares that change over time or a rule that closes when the prices meet, because the holding time is fixed in
advance.

Looking more often helps if, and only if, the added round trips gain more than they cost ([`CryptoPairsOutcome.lean`](CryptoPairsOutcome.lean)). From
the profit before and after costs we can compute what the average round trip gained: 0.99% in the sample and 0.53% later, against a cost of 0.6%, and
on the futures less than half of its cost. If waiting never helps, every wait up to an hour paid in the sample, and later no wait of five minutes or
more did. These numbers are averages with an error, measured at the last price of a candle, and the 0.6% is an assumption.

## Deviations and limits

- Known before the design: that pairs trading in US stocks faded, that price moves of coins are said to reverse, and, from the download, which coins
  were no longer listed in 2026.
- The coins were chosen with hindsight: those listed during all 21 months, with the highest volume. This can make the result in the sample look too
  good. After the sample the list stays fixed and becomes outdated, which works against the rule. On average 9.7 of the 26 coins were left in 2026.
  When a coin is delisted, an open pair is closed at its last price.
- The paper's 0.6% is 0.15% for each of four trades. A regular client paid 0.10% in fees, but in little traded coins the spread may take more than the
  rest.
- Futures are another market, quoted in dollars. We left out contracts on stable coins and kept those on metals or stocks if they are traded enough.
- Our trading periods do not overlap, and our t takes into account that they may depend on each other. The paper's own t of 3.5 seems to treat every
  candle of every pair as independent.
- We did not repeat the paper's second way to choose pairs (cointegration), its rules that stop a loss, or its Sharpe ratios. Our random pairs are the
  average of all pairs (325 in the sample), not 30 draws of 20. Some candles of February 2018 begin at irregular times, and we moved them to the
  five-minute grid.
