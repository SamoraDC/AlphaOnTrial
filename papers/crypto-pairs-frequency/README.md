# Do pairs of coins that drift apart come back together, and does it pay?

Fil and Kristoufek (2020), [Pairs Trading in Cryptocurrency Markets](https://doi.org/10.1109/ACCESS.2020.3024619), *IEEE Access* 8, 172644–172651,
open access. The details of the rule come from the [thesis](https://dspace.cuni.cz/handle/20.500.11956/109634) of the first author (Charles University, 2019) on which the article
builds. A web search found no code of the authors.

> **Resumo.** O artigo compra a moeda que ficou para trás, vende a que disparou e fecha quando as duas se reencontram; olhando os preços a cada cinco minutos, isso rendia 11,6% ao mês
> depois de custos. Com os mesmos dados achamos 8,0%. O ganho encolheu depressa, já antes de o artigo ser impresso em setembro de 2020: 10,2% ao mês em 2018 e 4,4% em 2019; desde outubro
> de 2019 a média é −1,3%, que pode ser acaso. As moedas ainda se reaproximam, mas cada operação completa rende cerca de 0,5% e custa 0,6% na hipótese do artigo; nos futuros mais negociados,
> onde dá para vender a descoberto, também não há lucro demonstrado. Quem pagava era provavelmente quem negociava moedas pequenas com pressa, mas os dados não mostram quem negociou.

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
- Half-life, if it decayed exponentially from the end of the sample: 0 years (95% interval 0 to 0.44).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 2.85. The loss of half of it would show as a drop with probability 51%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 2019-09, from 8.62 to −1.39, p = 0.001 (searched from 2018-06 to 2026-06).

![Profit of pairs of coins, looked at every five minutes over time](results/effect.svg)

Data: 48887 public files, addresses and hashes in `results/results.json`. The design was public in commit `72256b7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Take two securities that move alike, wait until their prices drift apart, buy the one that fell behind, sell the one that ran ahead, and close when they meet again. The authors try it
with 26 coins on Binance from January 2018 to September 2019. Looked at once a day it earns nothing (−0.07% per month), every five minutes 11.6% after costs of 0.6% per round trip (Table
2). Pairs drawn at random earn 6.5%, so much of the gain comes from prices that return after a short move, and not from the choice of the pairs.

## Reproduction

This is the paper's own test: the same exchange, coins and rule. The 20 pairs that moved most alike over six days are traded for three days; a pair is opened when its gap exceeds two
standard deviations, with a wait of one candle between signal and trade.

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
- **The pattern is the paper's, the size is not.** We get 8.0% per month (t = 3.8) instead of 11.6%, and less in the other five-minute versions too, above all for random pairs. The
  choice of the pairs adds 5.2 points (t = 3.2), as in the paper. The hourly rule matches: 3.31% against 3.10%.
- **Our pairs behave differently, and we do not know why.** A pair trades 20.2 times a month instead of 14.8, stays open for 0.93 days instead of 1.6, and meets again in 60% of the
  trades instead of 37% ([table](results/behaviour.csv)). The authors' program probably does something that neither text tells.
- **The five-minute tests of the paper may cover 2018 only.** This is our inference. The thesis covers 2018 only, and with the trades of Table 2, the mean (0.00002), deviation (0.00604)
  and t (3.5) per candle in Table 5 fit at most some 170 trading periods; 21 months have 210, the year 2018 about 120. For 2018 alone we get 10.2%, closer to the paper, but random pairs
  do not fit either way.
- **The start and the speed matter.** Begun one or two days later, the rule earns 5.7% or 6.7% in the sample ([table](results/starts.csv)). After costs, half an hour of waiting leaves
  2.9%, an hour 0.3% ([table](results/waits.csv)).
- **In the sample it is not an old price.** In 2018 a price stood still in 12% of the candles. If the trade waits until somebody really traded and gets the average price of that candle,
  half a candle earlier on average, the profit is 10.6%, between no wait (13.1%) and a full one (8.0%).

## After the sample

**The profit was gone within about two years:** 10.2% per month in 2018, 4.4% in 2019, −0.8% in 2020 and never above 2% since ([table](results/years.csv)). Single years are noisy: the
fall inside the sample alone is not proven (t = −1.6). Since October 2019 the average is −1.32%, which may be chance (t = −1.3). The verdict *mostly gone* means: not above zero, and less
than half of the old profit is left. The 95% interval allows at most 9% of it. The data could tell: the old profit would almost surely have shown.
- **It went before the article was printed.** In the year between the sample and the print the rule already lost 1.50% per month. That year alone proves little (interval −7.8% to 4.8%),
  but the years after it look the same (−1.29%). The likeliest single break is September 2019, the month in which the thesis was defended. We take that for a coincidence: the other
  versions put the break anywhere between October 2018 and September 2022.
- **Prices still come back, but too little.** Before costs the rule earned 20.3% per month in the sample and still 9.7% later; about 18 round trips a month per pair cost more than that.
  Looking every hour does not help (−0.64%). The nearest pairs beat random ones by 0.98 points, which may be chance (t = 1.4).
- **In late years even this is too kind.** In 2025 a price stood still in 54% of the candles, so the last price is often an old one at which nobody could trade. At the next real trade
  the fall came later: 3.9% in 2021, but −6.3% in 2023 and a loss in every year since. The average since October 2019 is −2.55% (t = −2.3), one of several versions.

## Can it be traded?

A profit is **not shown**, because the gain is smaller than the costs. Most of the paper's coins could hardly be sold short. On the 26 most traded futures, where both sides are possible,
the rule earned 2.09% per month before costs, which may already be chance (t = 1.5, interval −0.8% to 4.9%). After the [fee of the day](../../catalogue/fees.csv), a price step and one
basis point (0.01%) per trade, and the funding between longs and shorts, it is −2.45% (t = −1.7): a loss, but not a proven one. Lack of data is not the reason: the interval leaves room
for a profit of at most 0.4%.

The next 26 contracts kept 1.84% after costs with a wait of five minutes and 0.16% with half an hour ([table](results/contracts.csv)). A hint, no result: the best of four versions,
untested, in thinner contracts that may cost more than we charge. How much money would fit was not measured.

## Who pays

**In the authors' view.** They name nobody. They call prices within the day inefficient, write that selling short "tends to be literally impossible" here (p. 172647), and find it
"questionable to what extent the gains could be converted to actual real-world performance" (p. 172649).

**In the data.** The rule earned what others lost who bought the coin that had run ahead or sold the one that had fallen behind. Two things fit people in a hurry. Random pairs earned
2.80% after costs in the sample, which may be chance but agrees with the paper: a price moved too far and came back, without any link between two coins. And the gain was made in the
first minutes: 13.1% without a wait, 8.0% after five minutes, 0.3% after an hour. But a dealer who was slow to move his quotes would leave the same pattern, and candles do not show who
traded. *Who lost is a hypothesis.* For daily prices it has support: reversals pay mostly in small, little traded coins (Bianchi, Babiak and Dickerson
[2022](https://doi.org/10.2139/ssrn.3239670); Zaremba and co-authors [2021](https://doi.org/10.1016/j.irfa.2021.101908)), and the first paper reads this as the pay of those who take the
other side.

**Why they accept it.** Whoever wants out of a small coin now does not compare it with another coin, and about 1% per round trip is little next to his fear or hope. *Hypothesis.* Since
then the roles have changed: whoever follows the rule pays the exchange and those who quote the prices more than the convergence still brings, if a round trip costs 0.6%.

**What changed.** Of four possible sources of the loss our numbers separate some:
- *Luck of the sample:* hardly all of it. The drop of 9.3 points (t = 4.0) allows for the noise of the sample, but not for the choice of the best of three frequencies and two methods.
- *Costs:* not in our numbers. The test charges 0.6% in all years, and the gain before costs fell. What the coins really cost to trade, then and now, we did not measure.
- *Coins that went quiet:* not at first. In 2021 prices stood still in 15% of the candles, nearly as rarely as in 2018, and the rule earned 1.4%. It fits the losses at the next real
  trade since 2023: trading of coins against bitcoin has [fallen since 2022](https://coinedition.com/stablecoins-lead-altcoin-trading-surge-as-btc-pair-volumes-drop/). *Not a proven
  cause.*
- *Competitors, or losers who left:* this remains, and we cannot tell the two apart. Gaps that arbitrage could use shrank greatly from April 2018 on, together with more informed trading
  (Crépellière, Pelster and Zeisberger [2023](https://doi.org/10.1016/j.finmar.2023.100817)). Binance opened [margin
  trading](https://www.theblock.co/news/markets/2019-07-11-margin-trading-at-binance-goes-live-30779) in July 2019, but for only four of the 26 coins at first. *Hypothesis.*

## What Lean proves

[`CryptoPairs.lean`](CryptoPairs.lean) looks at a pair that has come together. The rule measures the gap in standard deviations of each coin and against its old pace, but puts a dollar
on each side. So the profit is the gap at the opening, less the lead that the old pace gave to the dear coin, plus a bet on the direction of the market, which vanishes only if both coins
are equally restless. The gain is sure if and only if they are and the gap is wider than the difference of the old trends: a pair can come together and still lose. In calm markets the
same gap in standard deviations is worth less, while the cost stays. Not shown: that any pair comes together. Returns are taken as small and the entry as made at the price of the signal.

**What went wrong.** [`CryptoPairsOutcome.lean`](CryptoPairsOutcome.lean) proves that trading often cannot rescue a pair: the rule pays exactly when the average round trip gains more
than its four trades cost, and looking more often helps only if the added trips do so too. The gain of one trip follows from the profit before and after costs, at the last price of a
candle: 0.99% in the sample and 0.53% later, against 0.6%. On the futures it was less than half of the cost. The theorem needs only that profits add up over the trips, as they do in our
test. What it cannot give: the averages have an error, so a true gain below the cost is not proven, and the 0.6% is assumed.

## Deviations and limits

- **What could overturn the conclusion:** the authors' program, if it follows a rule that we do not know; a trader who pays much less than we charge, since the old coins still gain
  before costs; and the less traded futures, tested with real quotes. The fall itself is safer: it also shows without costs, every hour and at the next real trade.
- **Costs.** The paper's 0.6% is 0.15% for each of four trades. A regular client paid 0.10% in fees; in thin coins the spread may take more than the rest.
- **Futures** are another market, quoted in dollars. Contracts on stable coins are left out; those on metals or stocks take part if they are traded enough.
- **Coins were chosen with hindsight:** listed during all 21 months, with the highest volume. This can flatter the sample. Later the list is fixed and grows old, which works against the
  rule: on average 9.7 of the 26 were left in 2026. An open pair is closed at the last price when a coin leaves.
- **Errors.** The trading periods do not overlap, and t allows for their dependence. The paper's own t of 3.5 seems to treat every candle of every pair as independent.
- **Not repeated:** cointegration, stop-loss rules, Sharpe ratios. Random pairs are the average of all pairs (325 in the sample), not 30 draws of 20. Candles at odd times in February
  2018 were moved to full five minutes.
- **Known when the design was written:** that pairs trading in US stocks faded, that coins are said to reverse, and, from the download, which coins had left by 2026.
