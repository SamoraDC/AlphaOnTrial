# When a perpetual costs more than its coin, is the difference free money?

He, Manela, Ross and von Wachter (2022), [Fundamentals of Perpetual Futures](https://doi.org/10.2139/ssrn.4301150), working paper. We read [version
7](https://arxiv.org/abs/2212.06888v7) of September 2026. We found no code of the authors on [their page](https://asafmanela.github.io/). There is a
[replication by somebody else](https://github.com/rytjy/perp-futures-repro), which we did not use.

> **Summary.** In 2026 a backtest of this rule without costs still shows 41.8% a year in Bitcoin. With costs, the rule doesn't open a single trade
> there. It sells a perpetual future that costs more than its coin, buys the coin, and collects a fee from the buyers of the perpetual every eight
> hours until the two prices meet. Those buyers, according to another study mostly small investors who bet with borrowed money in the boom, used to
> pay a lot. From 2020 to March 2024 the rule had a yearly Sharpe ratio of 4.13 in Bitcoin (3.79 in the paper), and with resting orders five coins
> earned 27.4% a year. Since then the five coins have earned 1.90%, and the largest fall came as early as May 2021, before the paper. For a client who
> trades 30 contracts at market prices, 0.23% a year remains after costs, and that may be chance.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **decayed** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | After publication |
| --- | ---: | ---: | ---: | ---: |
|  | 2020-01-08 to 2024-03-11 | 2020-01 to 2024-03 | 2024-03 to 2026-12 | 2024-03 to 2026-12 |
| **Sharpe ratio of the rule for Bitcoin, maker fees of a small client**, per year | 3.79 | 4.13 (7.4)\* | 2.30 (6.0)\* | 2.30 (6.0)\* |
| … without any cost, per year | 11.7 | 12.9 (8.7)\* | 35.4 (23.7)\* | 35.4 (23.7)\* |
| Return of the rule for all five coins, maker fees, % per year | 32.8 | 27.4 (5.1)\* | 1.90 (2.4)\* | 1.90 (2.4)\* |
| Distance from the fair price, average of the five coins, % per year | 75.0 | 82.8 (9.7)\* | 36.6 (8.7)\* | 36.6 (8.7)\* |
| Move of the gap when 1% more of the orders buy the perpetual, gap already wide, basis points | 0.094 (5.0)\* | 0.40 (11.8)\* | 0.077 (5.7)\* | 0.077 (5.7)\* |
| Buy the coin and sell the perpetual at market prices, 30 contracts, % per year |  | 11.2 (2.8)\* | 0.29 (1.2) | 0.29 (1.2) |
| … the same after trading costs |  | 8.65 (2.5)\* | 0.23 (1.0) | 0.23 (1.0) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **56%** of the effect is left (95% interval 35% to 85%). The drop is 1.83 (t = 2.70, p = 0.004).
- If the effect decayed exponentially from the end of the sample, its half-life is 1.44 years (95% interval 0.71 to 5.52 years).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 92%. The smallest effect found with a probability of 80% is 1.08.

![Sharpe ratio of the rule for Bitcoin, maker fees of a small client over time](results/effect.svg)

Data: 52,366 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`80a9469`](https://github.com/SamoraDC/AlphaOnTrial/blob/80a9469514/papers/perpetual-arbitrage/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

A perpetual is a future without a last day, so something else has to keep its price near that of the coin. That is the *funding*, a fee that buyers
pay to sellers every eight hours and that grows with the gap between the two prices. The authors call the price *fair* at which the funding just
equals the interest on the money used. If the perpetual costs more than that, by more than the cost of a round trip, they sell it, buy the coin and
close at the fair price. If it is too cheap, they do the reverse. On Binance, from 2020 to March 2024, this gave Bitcoin a yearly Sharpe ratio of
11.65 without costs and 3.35 with the fees of a small client. The gaps, measured in percent a year, shrank by about 22 percentage points each year
(Table 10).

## Reproduction

The paper's numbers come out, on the same exchange, coins and hours. One input is different. The lending rates of Aave, a platform for loans in
crypto, are not free, so we take the rate of the Treasury bill, as the authors do in Table D.1, where Bitcoin has 3.79 instead of 3.35. The paper
gives the average distance from the fair price only in Table 4, with the rates of Aave, and the bill rate makes ours wider.

<!-- table paper: Coin, Without costs (paper), Without costs, After fees (paper), After fees, … if closing were free, Sharpe (paper), Sharpe, … both markets open -->
| Coin | Without costs (paper) | Without costs | After fees (paper) | After fees | … if closing were free | Sharpe (paper) | Sharpe | … both markets open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BTC | 52.6 | 52.4 | 15.6 | 14.7 | 15.8 | 3.79 | 4.13 | 4.52 |
| ETH | 60.8 | 60.0 | 21.2 | 19.5 | 20.8 | 4.93 | 4.95 | 5.33 |
| BNB | 129 | 128 | 43.1 | 35.1 | 43.5 | 6.63 | 5.70 | 5.71 |
| DOGE | 176 | 175 | 55.2 | 44.3 | 56.4 | 4.91 | 4.24 | 5.65 |
| ADA | 153 | 152 | 28.8 | 23.7 | 28.0 | 4.28 | 3.77 | 4.46 |
<!-- /table -->

*The paper's sample; percent per year, and yearly Sharpe ratio after fees.*

Without costs our returns are within 2% of the paper's for all five coins. After fees they are lower, and the reason seems to be that the paper leaves
out half of the costs. If closing a position cost nothing, all five would be within 3% of the paper. That is our inference, and so is the next point:
part of the measured risk isn't real. In hours when spot trading stood still, the paper's data seem to keep the old price, and a false gap appears.
Without such hours the ratio of Bitcoin is 4.52 instead of 4.13.

The claim that wide gaps react more to orders depends on one choice. In the paper, 1% more buyers move a wide gap by 0.094 basis points and a narrow
one by 0.031 (Table 12), a sign that arbitrage capital is scarce. We get 0.40 and 0.021, and can't explain why the first is so large. But wide gaps
also close by themselves, and once we allow for that, both numbers are near zero ([table](results/pushed.csv)).

## After the sample

The gap is still there, but it seldom exceeds the cost of the trade, so the business is almost gone. The five coins together went from 27.4% a year to
1.90% (interval 0.32% to 3.47%), which leaves 7% of the income (interval 1% to 15%).

For Bitcoin alone, *decayed* is too kind. Its later ratio of 2.30 rests on two positions ([table](results/margin.csv)), both closed in 2024, and one
was already open when the sample ended. The t of 6.0 and the share of 56% count the hours of those two positions. Bitcoin had no position after that,
which is why the figure ends in early 2025. The five coins together say more. They had 51 positions in the hours when both markets were open, although
five of these had been opened before the later days began.

<!-- table calendar: Year, Gap, Bitcoin without costs, Bitcoin with maker fees, Five coins with maker fees, At market prices after costs -->
| Year | Gap | Bitcoin without costs | Bitcoin with maker fees | Five coins with maker fees | At market prices after costs |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2020 | 123 | 49.4 | 19.4 | 52.5 | 9.85 |
| 2021 | 130 | 58.7 | 30.2 | 55.0 | 26.9 |
| 2022 | 29.6 | 58.3 | 0.33 | 1.82 | −0.15 |
| 2023 | 48.4 | 39.1 | 1.76 | 4.69 | −0.13 |
| 2024 | 60.7 | 30.1 | 5.53 | 7.28 | 1.11 |
| 2025 | 24.2 | 37.1 | 0.00 | 0.39 | −0.012 |
| 2026 | 34.4 | 41.8 | 0.00 | 0.17 | −0.11 |
<!-- /table -->

*Percent per year; the sample ends in March 2024.*

Most of the income went before the paper appeared. The most likely break is in May 2021. The five coins earned 66.6% a year before it and 5.10% after
it, and at market prices it was 44.5% and 0.46%. The first draft is of December 2022, so its readers did not cause that fall. Compared with 2022 and
2023 (1.82% and 4.69%), the later 1.90% is no clear loss. So don't use the half-life above, which lets the fall begin in 2024. (The columns *after the
sample* and *after publication* are the same days.)

A backtest without costs tells the opposite story. Bitcoin's ratio rose from 12.9 to 35.4 while the business went away, and in 2026 it shows 41.8%
where the rule with costs finds nothing to trade. It collects tiny differences between the last prices of an hour, and now that the large swings of
the gap are gone, this noise looks like a steady gain. Nobody could trade it, though: the five coins show 52.4% on average since the sample, but 16.3%
after a wait of five minutes ([table](results/delay.csv)).

The number of opportunities fell more than the gain from each. With maker fees the rule opened 297 times a year in the sample and 16.9 times since. A
position held for a week brought 56.8 basis points before costs in the sample and still 43.0 since, though in only 44 cases
([table](results/horizon.csv)).

Luck alone does not explain the fall (t = 4.7 for the five coins), and higher fees don't either, because this rule pays the same in all years. But the
sample's average was earned in a boom. A new one could overturn our answer, and in 2024 some gain did come back. The reaction of wide gaps to orders
also shrank, from 0.40 to 0.077, near that of narrow gaps (0.063).

## Can it be traded?

At market prices 30 contracts brought 0.29% a year before trading costs and 0.23% after them (t = 1.0). If there is a profit, we can't show it, and it
would be a small one: even the upper end of the interval is 0.72%.

Nearly all of the 0.23% is left over from the sample. A round trip costs a regular client about 35 basis points. In the sample the rule opened 217
positions a year, and since then eight in all. The gain came in 2024, mostly from old positions. Five contracts brought 1.8% to 3.0% of a position
([table](results/each.csv)), and the rule opened nothing in them after the sample, while six of the eight new positions were in three contracts that
lost money. It was a boom business, with 26.9% in 2021 and nothing in 2022 and 2023. For the client with the best public fees the return went from
12.2% a year in the sample to 1.15% since ([table](results/clients.csv)).

With resting orders we can't tell. The 1.90% assumes that every order is filled at the last price of the hour in both markets. Our candles show
neither whether that happens nor how much money the trade could take.

The gap can also widen before it closes, by 3.5% in one position. The margin is the larger danger. Bitcoin once rose by 187% while a position was
open, and a client whose two accounts are separate must pay that loss at once, while the gain sits in the coin.

## Who pays

The buyers of the perpetual did pay, and the funding shows how much. In the sample the rule had sold the perpetual in 33% of the hours and received
14.2% a year in funding. Since then it was 11% of the hours and 1.81% ([table](results/sides.csv); on all the money, idle hours included). Now the
buyers seldom pay more than the seller's costs.

The authors see them as people who bet with borrowed money: "End users demand perpetual futures because they provide leveraged exposure to the
underlying cryptocurrency" (p. 48). In their view costs, risk and scarce capital stop the arbitrageurs before the gap closes. Schmeling, Schrimpf and
Todorov ([BIS, 2023](https://www.bis.org/publ/work1087.htm)) trace such gaps to smaller investors who chase a boom with borrowed money, and to scarce
capital on the other side. In the paper too the gap is wider after rising prices (Table 10). Our own data don't show who the buyers are, and that they
hardly look at the funding is only our guess.

A gap closes when buyers borrow less, and it closes when sellers bring more money. Our numbers can't tell one from the other. The dates below are
facts, but that these events caused the fall is a hypothesis.

- From 19 July 2021 Binance let new users bet at most 20 times their money ([The
  Block](https://www.theblock.co/news/markets/2021-07-25-binance-lower-leverage-20-times-existing-users-112435)). This came two months after the
  break, so it did not begin the fall.
- Since 20 April 2022 Binance can offset the two sides of the trade against each other, so the trade needs less money. The authors find the gap 3.3 to
  7.8 points narrower in the weeks after (p. 50).
- Ethena, which issues a digital dollar, sells perpetuals against ether. Between early 2024 and mid-2025 its digital dollar grew to nearly 15 billion
  dollars ([New York Fed](https://libertystreeteconomics.newyorkfed.org/2026/06/synthetic-stablecoins-and-financial-stability/)). This may explain the
  end of the gains of 2024, but not of those of 2021.
- Hedge funds with the same trade in Chicago cut their sales of Bitcoin futures by 89% from December 2024 to November 2026, as the yearly gap fell to
  about 4.8% ([Hedgeweek](https://hedgeweek.com/news/hedge-funds-unwind-bitcoin-basis-trades-as-cme-short-positions-fall-89)).

## What Lean proves

A perpetual never expires, so nothing forces its price to meet that of the coin on a given day. The seller of one that is too expensive relies on the
funding instead, which exceeds the interest as long as the perpetual is above its fair price. [`PerpetualArbitrage.lean`](PerpetualArbitrage.lean)
follows both prices step by step, whatever their jumps. When they meet, the trade has paid at least the first gap. But they need not meet: if the
first gap is larger than the cost, and prices and gap stay within bounds, there is a last day, known at the start, by which every path has offered a
moment to close with a profit.

The trade can still ruin its owner first. For every sum of money there is a path on which it loses more than that and pays only afterwards. The terms
of Binance satisfy the assumptions when money costs less than 0.01% per eight hours. Real markets break others. Nobody guarantees the bounds, funding
is an average over eight hours, the price one sees is gone minutes later, and an exchange can fail.

Why did the income fall so much more than the gap? [`PerpetualArbitrageOutcome.lean`](PerpetualArbitrageOutcome.lean) takes the best plan that anybody
could have made, one position per contract at a time, even with all prices known in advance. If every gain shrinks to the share k, this plan earns k
times what it would have earned at fees 1/k times as high. So smaller gaps act like higher fees, and a gap that halves can take away the whole income,
because the fees don't halve with it. In our data the gap kept 44% of its size, the gain without costs about as much, and the gain after fees far
less.

Something can be earned if, and only if, at least one round trip still brings more than it costs, and while gaps shrink, such opportunities can only
disappear. Our rule found less than a seventeenth as many a year. The third theorem is a warning about backtests. Whatever the fees, there is a market
in which a backtest without costs earns any sum and nobody can earn anything after them, and Bitcoin in 2026 looked like such a market. The data do
not show that all gaps shrank by the same share, as the first two theorems assume, nor that no other rule found a trade.

## Deviations and limits

- Known before the design: the idea was public from December 2022. We knew from version 7 of the crash of October 2025, and from general reading that
  funding was high in 2024 and lower later. The replication by somebody else includes 20 later days.
- The bill rate makes the rule look better. In the paper Bitcoin earns 15.57% a year with it (Table D.1) and 12.96% with the rates of Aave (Table 9).
- The first four effects in our table of results use old prices for the hours in which spot trading was halted, as the paper seems to do.
- At market prices we never sell a coin short. Each order is filled five minutes after the signal or later and pays the fee of a regular client, a
  price step and one basis point. Returns are measured against the value of one side of the trade, so with the margin included they are lower.
- A contract that leaves the exchange is closed six hours before its last price. We added this rule after we had seen the sample, and it lowered the
  result.
- The five coins were the largest in 2024, a list of winners. The 30 contracts are the most traded ones with a spot market, chosen in July 2020 and
  again each January. We did not test other exchanges.
- Two of our tables contain a wrong ratio. For the later days `clients.csv` and `contracts.csv` count the gains of positions opened in the sample, but
  not these openings. Their later gains *per trade* (236 basis points for a regular client) are far too high. The returns per year are right.
