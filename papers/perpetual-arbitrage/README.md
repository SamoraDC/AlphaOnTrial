# When a perpetual costs more than its coin, is the difference free money?

He, Manela, Ross and von Wachter (2022), [Fundamentals of Perpetual Futures](https://doi.org/10.2139/ssrn.4301150), working paper; we read [version 7](https://arxiv.org/abs/2212.06888v7) of September 2026.
No code of the authors found on [their page](https://asafmanela.github.io/); a [repetition by somebody else](https://github.com/rytjy/perp-futures-repro) was not used.

> **Resumo.** Um futuro perpétuo que custa mais que a moeda pode ser vendido contra a compra da moeda, e o comprador do perpétuo paga uma taxa a cada oito horas
> até os preços se encontrarem. O artigo achou nisso um ganho alto por unidade de risco, e nós o reproduzimos (4,13 no Bitcoin; 3,79 no artigo). Depois da
> amostra as ocasiões quase sumiram: cinco moedas com ordens passivas renderam 1,90% ao ano, contra 27,4%, e o Bitcoin não abriu nenhuma operação em 2025 e
> 2026; a maior queda veio já em maio de 2021, antes do artigo. Para quem compra e vende a mercado, em 30 contratos, não se vê lucro: 0,23% ao ano, que pode ser
> acaso. Quem pagava eram os compradores do perpétuo, segundo outro estudo, sobretudo pequenos investidores que apostavam com dinheiro emprestado na euforia;
> hoje a diferença raramente cobre o custo da operação.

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **56%** of the effect in the sample (95% interval 35% to 85%). The drop is 1.83 (t = 2.70, p = 0.004).
- Half-life, if it decayed exponentially from the end of the sample: 1.44 years (95% interval 0.71 to 5.52).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 1.08. The loss of half of it would show as a drop with probability 92%, and as *decayed* less often, since it must also stay above zero.

![Sharpe ratio of the rule for Bitcoin, maker fees of a small client over time](results/effect.svg)

Data: 52366 public files, addresses and hashes in `results/results.json`. The design was public in commit `80a9469` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

A perpetual is a future without a last day. To keep its price near that of the coin, buyers pay sellers a fee every eight hours, the *funding*, which
grows with the gap between the two prices. If the perpetual is dearer than fair by more than the cost of a round trip, the authors sell it, buy the
coin and close at the fair price; if too cheap, the reverse. On Binance, 2020 to March 2024, this gave a yearly Sharpe ratio (gain per risk) of 11.65
for Bitcoin without costs and 3.35 with the fees of a small client. The gaps shrank by 22 points a year (Table 10).

## Reproduction

**The paper's numbers come out** on the same exchange, coins and hours. The lending rates of Aave are not free, so we take the Treasury bill, as the
authors do in Table D.1, where Bitcoin has 3.79 instead of 3.35. The average distance is only in Table 4, with the rates of Aave; the bill rate makes
ours wider.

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

- **Without costs we get the paper's returns**, within 2% for all five coins.
- **The paper seems to forget half of the costs.** After fees our returns are lower. If closing cost nothing, all five would be within 3% of the
  paper. That is our inference.
- **A part of the measured risk is not real.** When spot trading stood still, the paper's hourly data go on with the old price, and a false gap
  appears. Without such hours the ratio of Bitcoin is 4.52 instead of 4.13.
- **That wide gaps react more to orders hangs on one choice.** In the paper, 1% more buyers move a wide gap by 0.094 basis points (a basis point is
  0.01%) and a narrow one by 0.031 (Table 12), a sign that arbitrage capital is short. We get 0.40 and 0.021 and do not know why the first is so
  large. But wide gaps also close by themselves; once we allow for that, both are near zero ([table](results/pushed.csv)).

## After the sample

**The gap is still there, but it seldom exceeds the cost of the trade, so the business is almost gone.** *Decayed* is too kind for Bitcoin: its later
ratio of 2.30 rests on **two positions** ([table](results/margin.csv)), both closed in 2024, and one was already open when the sample ended. The t of
6.0 and the share of 56% count the hours of those two positions. The figure ends in early 2025 because Bitcoin had no position after that. The five
coins say more, with 51 positions in the hours when both markets were open, five of them older than the later days: 27.4% a year became 1.90%
(interval 0.32% to 3.47%), so 7% of the income is left (interval 1% to 15%).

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

- **Most of it went before the paper appeared.** The most likely break is in May 2021: 66.6% a year before it and 5.10% after it for the five coins,
  44.5% and 0.46% at market prices. The first draft is of December 2022, so its readers did not cause that fall. Beside 2022 and 2023 (1.82% and
  4.69%) the later 1.90% is no clear loss, so do not use the half-life above: it lets the fall begin in 2024. The columns *after the sample* and
  *after publication* are the same days.
- **Without costs the ratio of Bitcoin rose, from 12.9 to 35.4, while the business went away.** In 2026 the rule shows 41.8% before costs and not one
  trade after them. It collects tiny differences between the last prices of an hour; since the large swings of the gap are gone, this noise looks like
  a steady gain. It cannot be traded: the five coins show 52.4% on average since the sample, and 16.3% after a wait of five minutes
  ([table](results/delay.csv)).
- **The occasions went more than the gain of each.** With maker fees the rule opened 297 times a year in the sample and 16.9 times since. Held for a
  week, an opening brought 56.8 basis points before costs, then 43.0, in only 44 cases ([table](results/horizon.csv)).

Luck alone does not explain the fall (t = 4.7 for the five coins), nor do higher fees: this rule pays the same in all years. But the sample's average
was made in a boom. The move of wide gaps with orders also shrank, from 0.40 to 0.077, near that of narrow gaps (0.063).

## Can it be traded?

**No profit is shown, and the reason is size, not missing data.** At market prices 30 contracts brought 0.29% a year before trading costs and 0.23%
after them (t = 1.0); even the upper end of the interval is 0.72%.

- **Those 0.23% are almost all leftovers of the sample.** A round trip costs a regular client about 35 basis points; the rule opened 217 positions a year
  then and eight in all since. The gain fell in 2024, and five contracts brought 1.8% to 3.0% of a position without any opening in these days
  ([table](results/each.csv)): their positions were opened before. Six of the eight new ones were in three contracts that lost money.
- **It was a boom business:** 26.9% in 2021, nothing in 2022 and 2023. The best public client earned 12.2% a year in the sample and 1.15% since
  ([table](results/clients.csv)).
- **With resting orders we cannot tell.** The 1.90% assume that every order is filled at the last price of the hour in both markets. Candles show
  neither that nor how much money would fit.
- **The gap can widen first**, by 3.5% in one position. Margin is the larger danger: Bitcoin once rose by 187% while a position was open, and a client
  whose two accounts are separate must pay that loss at once, while the gain sits in the coin.

## Who pays

**In the authors' view.** Those who bet with borrowed money: "End users demand perpetual futures because they provide leveraged exposure to the
underlying cryptocurrency" (p. 48). Costs, risk and scarce capital stop the arbitrageurs before the gap closes.

**In the data** the buyers did pay. In the sample the rule had sold the perpetual in 33% of the hours and received 14.2% a year in funding; since then
it was 11% of the hours and 1.81% ([table](results/sides.csv); on all the money, idle hours included). Now they seldom pay more than the seller's
costs.

**Why they accept it.** Schmeling, Schrimpf and Todorov ([BIS, 2023](https://www.bis.org/publ/work1087.htm)) trace such gaps to smaller investors who
chase a boom with borrowed money, and to scarce capital on the other side. In the paper too the gap is wider after rising prices (Table 10). *This is
evidence of others; our data do not show who the buyers are.* That they hardly look at the funding is a *hypothesis*.

**What changed.** The dates are facts; that these events caused the fall is a hypothesis.

- *Less borrowed money.* From 19 July 2021 Binance let new users bet at most 20 times their money ([The
  Block](https://www.theblock.co/news/markets/2021-07-25-binance-lower-leverage-20-times-existing-users-112435)). It came two months after the break,
  so it did not begin the fall.
- *Room for more sellers.* Since 20 April 2022 Binance can offset the two sides of the trade against each other, so it needs less money. The authors
  find the gap 3.3 to 7.8 points narrower in the weeks after (p. 50).
- *More sellers.* The digital dollar of Ethena sells perpetuals against ether; between early 2024 and mid-2025 it grew to nearly 15 billion dollars
  ([New York Fed](https://libertystreeteconomics.newyorkfed.org/2026/06/synthetic-stablecoins-and-financial-stability/)). It may explain the end of
  the gains of 2024, not of those of 2021.
- *The same trade elsewhere.* Hedge funds cut their sales of Bitcoin futures in Chicago by 89% from December 2024 to November 2026, as the yearly gap
  fell to about 4.8% ([Hedgeweek](https://hedgeweek.com/news/hedge-funds-unwind-bitcoin-basis-trades-as-cme-short-positions-fall-89)).

Our numbers cannot tell buyers who borrow less from sellers who bring more money: both close the gap.

## What Lean proves

[`PerpetualArbitrage.lean`](PerpetualArbitrage.lean) follows both prices step by step, whatever their jumps, for a perpetual that is too dear. *When
the prices meet, the trade has paid* at least the first gap, because funding exceeds interest as long as the perpetual is too dear. *The prices need
not meet*: if they and the gap stay within bounds, there is a last day, known at the start, by which every path has offered a moment to close with a
profit. *It can ruin first*: for every sum of money there is a path on which the trade loses more than that and pays only afterwards. The terms of
Binance fit when money costs less than 0.01% per eight hours. Real markets break its assumptions: nobody guarantees the bounds, funding is an average
over eight hours, the price one sees is gone minutes later, and an exchange can fail.

**What went wrong.** [`PerpetualArbitrageOutcome.lean`](PerpetualArbitrageOutcome.lean) takes the best plan that anybody could have made, one position
per contract at a time, even with all prices known in advance.

- *Smaller gaps act like higher fees.* If every gain shrinks to the share k, the best plan earns k times what it would have earned at fees 1/k times
  as high. The gap kept 44%, the gain without costs about as much, the gain after fees far less.
- *One condition decides.* Something can be earned exactly when at least one round trip still brings more than it costs, and while gaps shrink such
  occasions only disappear. Our rule found less than a seventeenth as many a year.
- *A gain without costs proves nothing.* Whatever the fees, there is a market in which a backtest without costs earns any sum and nobody can earn
  anything after them. Bitcoin in 2026 looked like it.

The data do not show that all gaps shrank by the same share, as the first two theorems assume, nor that no other rule found a trade. For a trader: a
gap that halves can take away the whole income, because the fees do not halve with it.

## Deviations and limits

- **Interest.** The bill rate flatters the rule: in the paper Bitcoin earns 15.57% a year with it (Table D.1) and 12.96% with the rates of Aave (Table
  9).
- **Filled hours.** That the paper used old prices while spot trading was halted is our inference; the first four effects do the same.
- **At market prices** we never sell a coin short. Each order pays the fee of a regular client, a price step and one basis point, five minutes after
  the signal or later. A contract that leaves the exchange is closed six hours before its last price; this rule lowered the result and was added after
  we had seen the sample. Returns are per value of one side; with the margin they are lower.
- **Choice of contracts.** The five coins were the largest in 2024, a list of winners. The 30 contracts are the most traded ones with a spot market,
  chosen in July 2020 and anew each January.
- **A wrong quotient.** For the later days `clients.csv` and `contracts.csv` count the gains of positions opened in the sample but not these openings.
  Their later gains *per trade* (236 basis points for a regular client) are far too high; the returns per year are right.
- **What could overturn this.** A new boom: some gain came back in 2024. Other exchanges were not tested.
- **Known when the design was written.** The idea was public from December 2022. The author knew from version 7 of the crash of October 2025, and from
  general reading that funding was high in 2024 and lower later; the other repetition includes 20 later days.
