# Should a market maker lean against his inventory?

Avellaneda and Stoikov (2008), [High-frequency trading in a limit order book](https://doi.org/10.1080/14697680701381228),
*Quantitative Finance* 8(3), 217–224. The [journal version](https://math.nyu.edu/inmemoriam/avellaneda/HighFrequencyTrading.pdf)
is open at the university of the first author. No code by the authors was found, on their pages or by a search.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **holds** | **no** |

| Estimate (t) | Published | Ours, in sample | After the sample | After publication |
| --- | ---: | ---: | ---: | ---: |
|  | 2006-04 to 2007-04 | 2006-04 to 2007-04 | 2018-01 to 2026-10 | 2018-01 to 2026-10 |
| **Fall in risk when quotes lean against the inventory**, % of the risk of symmetric quotes | 48.0 | 51.5 (255.8)\* | 56.5 (31.5)\* | 56.5 (31.5)\* |
| Fall in the inventory left at the end of a session, % of that of symmetric quotes | 65.5 | 65.1 (454.3)\* | 53.9 (32.8)\* | 53.9 (32.8)\* |
| Profit of the quotes that lean, half-spreads per session | 87.2 | 87.0 (1539.7)\* | −94.6 (−7.1)\* | −94.6 (−7.1)\* |
| … the same after trading costs |  |  | −1,350 (−11.1)\* | −1,350 (−11.1)\* |
| Profit given up by leaning, half-spreads per session | 4.60 | 4.44 (49.5)\* | −9.90 (−4.6)\* | −9.90 (−4.6)\* |
| Part of the half-spread that symmetric quotes keep, % per trade |  | 100.0 (834.2)\* | −354 (−5.6)\* | −354 (−5.6)\* |
| … the same after trading costs |  |  | −4,036 (−6.9)\* | −4,036 (−6.9)\* |
| Fall in risk, dealer who hardly minds risk, % of the risk of symmetric quotes | 32.0 | 34.5 (223.9)\* | 21.5 (10.2)\* | 21.5 (10.2)\* |

\* the 95% interval excludes “no effect”.

- Left after the sample: **110%** of the effect in the sample (95% interval 103% to 117%). The drop is −5.05 (t = −2.79, p = 1.00).
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall (95% interval never to never).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 5.16. The loss of half of it would show as a drop with probability 100%, and as *decayed* less often, since it must also stay above zero.

![Fall in risk when quotes lean against the inventory over time](results/effect.svg)

Data: 44 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A market maker, or dealer, offers to buy at one price, the bid, and to sell at a higher one, the ask. He earns the distance
between them, the spread. Meanwhile he holds shares, or owes them, while the price moves. The authors' rule has two steps. First he
asks what one more share is worth to him: the more he holds, the less. Then he puts bid and ask around this price instead of the
market price: his quotes *lean* against his inventory. *Symmetric* quotes are as far apart, but centred on the market price.

In 1000 simulated sessions leaning earns 65.0 dollars instead of 68.4, with a standard deviation (the risk) of 6.6 instead of 12.7
(Table 1, p. 222): half of the risk for 5% less profit.

## Reproduction

The paper uses no market data, so its simulation can be repeated (p. 222). At each of 200 steps the price moves up or down by a fixed
amount, and an order reaches a quote with a probability that falls with its distance.
<!-- table paper_tables: Risk aversion, Quotes, Profit (paper), Profit (ours), Its std (paper), Its std (ours), Std of final inventory (paper), Std of final inventory (ours) -->
| Risk aversion | Quotes | Profit (paper) | Profit (ours) | Its std (paper) | Its std (ours) | Std of final inventory (paper) | Std of final inventory (ours) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| γ = 0.1 | inventory | 65.0 | 64.9 | 6.60 | 6.55 | 2.90 | 2.93 |
| γ = 0.1 | symmetric | 68.4 | 68.2 | 12.7 | 13.5 | 8.40 | 8.40 |
| γ = 0.01 | inventory | 68.6 | 68.4 | 8.70 | 9.02 | 5.10 | 5.25 |
| γ = 0.01 | symmetric | 68.8 | 68.6 | 12.8 | 13.8 | 8.70 | 8.73 |
| γ = 1 | inventory | 31.4 | 31.5 | 5.00 | 4.85 | 1.70 | 1.64 |
| γ = 1 | symmetric | 44.0 | 43.8 | 11.0 | 10.8 | 5.10 | 5.18 |
<!-- /table -->

Dollars and shares per session; "inventory" quotes lean. The paper runs 1000 sessions, we run 43,200, so our t-values are huge.
Everything matches: the largest gap is 2.1 standard errors, about what chance gives among 24 numbers. An older
[draft](https://people.orie.cornell.edu/sfs33/LimitOrderBook.pdf) is still online with other numbers (5.89 against 13.43 in Table 1).

## After the sample

Both rules quote bitcoin against dollars (BTCUSDT) on Binance, in the first month of every quarter from 2018 to 2026. A step is one
second and a session has 200 steps, as in the paper. Prices and trades are real. Our bid counts as filled only when somebody sells
below it, because the exchange would have had to fill us first; the ask likewise. The day before tells how often and how far
orders reach, and how much the price moves. One share held at the start of a session moves both quotes by 0.6 times the average
reach of an order, as in Table 1. **The sample is a simulation, dated between the day the journal received the article and its
final form; the later data are a market.** A loss between them is the distance between model and market, not the wear of time, and
a "half-life" means nothing here. TODO after opening

## Can it be traded?

The verdict belongs to the row "Profit of the quotes that lean". The paper has no fees. We charge 0.1% per trade in all years, the
[rate of a regular customer](https://www.binance.com/en/support/announcement/28356ec3f2e241eeb8aa0d9c5c524df5), also for the
shares left at the end of a session, which are sold at once. Binance asked no fee for this pair from
[8 July 2022](https://www.binance.com/en/support/announcement/binance-launches-zero-fee-bitcoin-trading-10435147c55d4a40b64fcbf43cb46329) to
[22 March 2023](https://www.binance.com/en/support/announcement/updates-on-zero-fee-bitcoin-trading-busd-zero-maker-fee-promotion-be13a645cca643d28eab5b9b34f2dc36);
`results/checks.csv` shows those months alone. TODO after opening

## Who pays

**In the authors' view.** They do not say who loses. The other side is a stream of market orders: traders who accept a worse price
to trade at once. In the model these orders know nothing about the next move, so the dealer keeps the whole distance he quotes.
The authors name the other danger, "the asymmetric information risk arising from informed traders", and leave it out (p. 217).
**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`MarketMaking.lean`](MarketMaking.lean) follows the two steps for a dealer with exponential utility who keeps his shares to the
end. Two prices exist at which one share more or less changes nothing for him, and their middle is the market price minus a term
proportional to his shares (equation 8). Weighing a better price against fewer trades gives exactly one best bid and one best ask,
those of equations (29) and (30). With them he sells more often than he buys when he holds shares, and the reverse when he owes
them, which is why his risk falls. Two more theorems in the file ask what a trade earns on average: the whole distance if orders
are independent of the price, as in the paper; nothing or less if a bid is filled only when the price itself falls to it. Not
proved: by how much the risk falls, and that these quotes are the best for a dealer who goes on trading. The paper gets there with
an approximation for small inventories (section 3.2) whose error it does not bound.

## Deviations and limits

- **Another market.** The paper is about a dealer in stocks; Binance [publishes every trade](https://data.binance.vision/) since 2017,
  and we know of no free record of that length for stocks. A risk aversion of 0.1 per dollar means nothing for another price and
  length of session, so we keep what one share does to the quotes, in units of the average reach of an order.
- **One pair of quotes per second**, close to the limit of the exchange for one account,
  [200,000 orders](https://data-api.binance.vision/api/v3/exchangeInfo?symbol=BTCUSDT) a day. We also test quotes one second late.
- **Fills are simulated.** Nobody reacts to our orders, the last trade stands for the mid-price and values the shares left at the end,
  quotes are not rounded to the tick, and an order beyond the market trades at the market price (in the paper at its own, worse one).
  The very cautious dealer of Table 3 often trades like that, so we repeat him in the simulation only.
- **One month in three**, chosen by rule. Left out: days without trades, and days after one with trades in under half of its seconds.
- **Known when the design was written:** the rules of the exchange, and that a fee of 0.1% is many times the usual spread of bitcoin,
  so a loss after fees was expected. Also an abstract about live orders on another bitcoin contract
  ([2025](https://arxiv.org/abs/2502.18625)): the likelier a fill, the worse the return after it. No choice was based on it.
