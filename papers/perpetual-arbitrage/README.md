# When a perpetual costs more than its coin, is the difference free money?

He, Manela, Ross and von Wachter (2022), [Fundamentals of Perpetual Futures](https://doi.org/10.2139/ssrn.4301150), working paper; we read [version 7](https://arxiv.org/abs/2212.06888v7) of September 2026.
We found no code of the authors on [their page](https://asafmanela.github.io/), arXiv or GitHub. [perp-futures-repro](https://github.com/rytjy/perp-futures-repro) is a repetition by somebody else; we read it and did not use it.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 2020-01-08 to 2024-03-11 | 2020-01 to 2024-03 |
| **Sharpe ratio of the rule for Bitcoin, maker fees of a small client**, per year | 3.79 | 4.13 (7.4)\* |
| … without any cost, per year | 11.7 | 12.9 (8.7)\* |
| Return of the rule for all five coins, maker fees, % per year | 32.8 | 27.4 (5.1)\* |
| Distance from the fair price, average of the five coins, % per year | 75.0 | 82.8 (9.7)\* |
| Move of the gap when 1% more of the orders buy the perpetual, gap already wide, basis points | 0.094 (5.0)\* | 0.40 (11.8)\* |
| Buy the coin and sell the perpetual at market prices, 30 contracts, % per year |  | 11.2 (2.8)\* |
| … the same after trading costs |  | 8.65 (2.5)\* |

\* the 95% interval excludes “no effect”.

![Sharpe ratio of the rule for Bitcoin, maker fees of a small client over time](results/effect.svg)

Data: 51977 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A perpetual is a future without a last day. To keep its price near that of the coin, buyers pay sellers a fee every eight hours, the *funding*, which grows with the gap between the two prices. The authors derive
the fair gap and trade the rest: if the perpetual is dearer than fair by more than the cost of a round trip, sell it and buy the coin; close at the fair price; do the reverse when it is too cheap. On Binance, from
2020 to March 2024, this gave a yearly Sharpe ratio (gain per unit of risk) of 11.65 for Bitcoin without costs and 3.35 with the fees of a small client. The gaps shrank by 22 points a year (Table 10).

## Reproduction

This is the paper's own test: the same exchange, coins and hours. Only the interest rate differs. The history of the lending rates of Aave is not free, so we take the Treasury bill and compare with
Table D.1, where the authors do the same; there Bitcoin has 3.79 instead of 3.35. The average distance is only in Table 4, with the rates of Aave. Ours is wider for all
five coins, as it should be: in 7% of the hours the rate of Aave was above that of Binance (p. 35), which turns the sign of a term worth 54.75% a year; the bill rate never was.

<!-- table paper: Coin, Without costs (paper), Without costs, After fees (paper), After fees, … if closing were free, Sharpe (paper), Sharpe, … both markets open -->
| Coin | Without costs (paper) | Without costs | After fees (paper) | After fees | … if closing were free | Sharpe (paper) | Sharpe | … both markets open |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BTC | 52.6 | 52.4 | 15.6 | 14.7 | 15.8 | 3.79 | 4.13 | 4.52 |
| ETH | 60.8 | 60.0 | 21.2 | 19.5 | 20.8 | 4.93 | 4.95 | 5.33 |
| BNB | 129 | 128 | 43.1 | 35.1 | 43.5 | 6.63 | 5.70 | 5.71 |
| DOGE | 176 | 175 | 55.2 | 44.3 | 56.4 | 4.91 | 4.24 | 5.65 |
| ADA | 153 | 152 | 28.8 | 23.7 | 28.0 | 4.28 | 3.77 | 4.46 |
<!-- /table -->

*Percent per year of the value of one side, and yearly Sharpe ratio after fees.*

- **Without costs we get the paper's returns**, within 2% for all five coins. After fees a position stays open for 35.2 hours in BNB (paper 35.45) and for 213 hours in Bitcoin (paper 200.86).
- **The paper seems to forget half of the costs.** After fees our returns are lower, most of all for coins that are traded often. If closing cost nothing, all five would be within 3% of the paper. This is our
  inference. A likely reason: the paper averages over the hours with a position, and the fee for closing may fall into the hour after.
- **A part of the measured risk is not real.** When spot trading stood still, as in December 2020 or March 2023, the paper's hourly data go on with the old price, and a gap appears that nobody could trade.
  With prices from moments in which both markets traded, the Sharpe ratio of Bitcoin is 4.52 instead of 4.13.
- **Wide gaps do not react more to orders.** In the paper, 1% more buyers move a wide gap by 0.094 basis points and a narrow one by 0.031 (Table 12), a sign that arbitrage capital is short. We get 0.40 and 0.021; why the
  first is so much larger we do not know. But a wide gap closes by itself, and while it closes people sell the perpetual. Once the regression knows the gap at the start, the three slopes are alike and near zero ([table](results/pushed.csv)).

## After the sample

TODO after opening

## Can it be traded?

- **More than half of the gain without costs is gone after five minutes**: 47.7% per year instead of 111.5%. Small gaps are mostly noise in the last prices of an hour. After fees 16.0% of 25.9% is left ([table](results/delay.csv)).
- **At market prices the rule waits for large gaps.** A round trip costs a regular client 35 basis points, so he trades 217 times a year in 30 contracts. A trade leaves 119 basis points, in all 8.65% per year of
  the money in one side. Most of it is funding: 127 basis points per trade, against 28 from prices ([table](results/clients.csv)).
- **It was a business of the boom.** At market prices 2020 and 2021 brought 9.85% and 26.9%, 2022 and 2023 nothing (−0.2% and −0.1%) ([table](results/calendar.csv)).
- **Liquid or not.** Per trade, places 21 to 30 left less than the more traded contracts ([table](results/contracts.csv)). Some large gaps are an illusion: the coin behind 1000PEPE moves in steps so coarse that a
  step looks like a gap ([table](results/each.csv)).
- **The gap can widen first.** One position was down by 3.5% (Dogecoin). Margin is the larger danger: the price of Bitcoin rose by up to 187% while a position was open; the loss on the perpetual must be paid at once,
  while the gain sits in the coin. In 12.5% of the Bitcoin trades the price rose by more than a fifth ([table](results/margin.csv)).
- Later data: TODO after opening

## Who pays

**In the authors' view.** Those who bet with borrowed money: "End users demand perpetual futures because they provide leveraged exposure to the underlying cryptocurrency" (p. 48). Arbitrageurs sell to them, but
costs, risk and limited capital stop them before the gap is closed.

**In the data.** Later data: TODO after opening. In the sample the rule had sold the perpetual in 33% of the hours and bought it in 2%. Selling brought 19.0% per year after fees, and funding alone 14.2%
([table](results/sides.csv)): the buyers did pay.

**Why they accept it, what changed.** TODO after opening

## What Lean proves

[`PerpetualArbitrage.lean`](PerpetualArbitrage.lean) follows both prices step by step; they may jump at will. *When the prices meet, the trade has paid*: funding exceeds interest as long as the perpetual is too dear, so
the first gap is the least that the trade earns. If it exceeded the cost, no trade loses; in our data at most 4.3% of a coin's trades did. *The prices need not meet*: if they and the gap stay within bounds, there is a last
day, known at the start, by which every path has offered a moment to close with a profit. This is the core of the paper. *It can ruin first*: for every sum of money there is a path on which the trade loses more than that
and pays only afterwards. The terms of Binance satisfy the assumptions when money costs less than its fixed rate of 0.01% per eight hours. The theorems assume that funding follows the gap of the same moment, that one
trades at the price one sees and that the exchange survives. Real funding is an average over eight hours, five minutes already cost half of the gain, and FTX failed in 2022.

## Deviations and limits

- **Which number.** The best-known one, 3.35, uses the rates of Aave. The bill rate was close to zero in 2020 and 2021, when borrowing dollars in crypto was dearer, so our returns are a little too high.
- **Filled hours.** The paper has a price for every hour although spot trading was halted several times. That it went on with the old price is our inference; the first four effects do the same. The effect *at market prices*
  and the tables on delay, holding times, margin and sides use only moments in which both markets traded.
- **At market prices** we buy the coin and sell the perpetual, never the reverse, because selling a coin short needs a loan of it. Each order pays the fee of a regular client, a price step and one basis point, and is
  carried out at the first joint price five minutes after the signal or later. Candles do not show how much could be traded: on 19 May 2021 some perpetuals fell far below their coins, and one step is not enough then.
  A contract that leaves the exchange is closed six hours before its last price; this rule lowered the result and was
  added after we had seen the sample, like the slope that knows the gap at the start. Returns are per value of one side; the perpetual needs margin on top, so the return on all the money is lower.
- **Choice of contracts.** The five coins were the largest in 2024, a list of winners. The 30 contracts are the most traded of the 30 days before 1 July 2020, each 1 January after it and the
  end of the sample, if the coin has a spot market too; in July 2020 only 25 qualified. The same rule makes the lists of 2025 and 2026 when the later data open.
- **The shape of the Sharpe ratio.** With daily instead of hourly results Bitcoin has 6.36 instead of 4.13, because the gap goes up and down within the day.
- **Known when the design was written.** The idea was public from December 2022, before the sample ends. Version 7 mentions the crash of October 2025, and the other repetition has 20 days after the sample in its totals.
  The author of this study knew from general reading that funding was high in 2024 and lower later. No later price or funding of these contracts was computed for it.
