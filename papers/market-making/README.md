# Should a market maker lean against the inventory?

Avellaneda and Stoikov (2008), [High-frequency trading in a limit order book](https://doi.org/10.1080/14697680701381228), *Quantitative Finance* 8(3),
217–224. The [journal version](https://math.nyu.edu/inmemoriam/avellaneda/HighFrequencyTrading.pdf) is open at the university of the first author. We
found no code by the authors, neither on their pages nor by a search.

> **Summary.** The paper simulates a market maker: somebody who always offers both to buy and to sell. When they adjust these offers to the stock that
> they already hold, their risk falls by half and their profit by only 5%. We repeated the simulation and our numbers agree. With real bitcoin prices
> (Binance, 2018–2026) the rule still cuts 57% of the risk, but the profit becomes a loss: 0.52 hundredths of 1% per trade before fees, and 11
> hundredths at the usual fee of 0.1%. So the rule cannot be traded. In the model, people in a hurry pay the market maker. In the real market the slow
> market maker is the one who pays, because their offers tend to be accepted when the price is passing through them. In 2018, in 2019 and in the
> months without a fee (2022–2023) this maker almost broke even, but always before any fee.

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
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall, and the 95% interval allows no fall either.
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect that would be found with a probability of 80% is 5.16. If half of the effect were lost, this would show as a drop with probability 100%, and as *decayed* less often, since the effect must then also stay above zero.

![Fall in risk when quotes lean against the inventory over time](results/effect.svg)

Data: 44 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A market maker, or dealer, offers to buy at one price, the bid, and to sell at a higher one, the ask. The dealer earns this spread, but holds shares
while the price moves. The more shares dealers hold (their *inventory*), the less one more share is worth to them. The authors put bid and ask around
this personal price: such quotes *lean* against the inventory. *Symmetric* quotes are equally far apart, but sit around the market price. In 1000
simulated sessions leaning earns on average 65.0 dollars instead of 68.4, with a risk (standard deviation) of 6.6 instead of 12.7 (Table 1, p. 222).

## Reproduction

The paper uses no market data, so its simulation can be repeated (p. 222). At each of 200 steps the price moves up or down by a fixed amount,
and an order reaches a quote with a probability that falls with its distance.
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
Profits are in dollars and inventories in shares, per session; "inventory" marks the quotes that lean. The paper runs 1000 sessions and we run 43,200,
so our t-values (an estimate divided by its standard error) are huge. The largest gap between the paper and us is 2.1 standard errors, about what
chance gives among 24 numbers.

## After the sample

In the first month of every quarter from 2018 to 2026, both rules quote bitcoin against dollars (BTCUSDT) on Binance. They renew their quotes once a
second, in sessions of 200 seconds. Prices and trades are real. Our bid counts as filled only when somebody sells below it, our ask when somebody buys
above it. The quotes are computed from market numbers of the day before. **The sample is a simulation and the later data are a market**: "holds" and
"reversed" compare a model with reality, and nothing here says how fast an effect was lost. The data begin almost ten years after publication.

**The cut in risk holds**: more than half of it is left. It is 56.5% (interval 52.9% to 60.2%) and above 44% in every year, but only 45.6% since 2025.
Fed with the average numbers of bitcoin, the paper's simulation promises 71.5% (`results/assumption.csv`), so the market gives less than the model.
Two side results are smaller than in the simulation (*decayed*): the cut in final inventory, and the cut in risk for a dealer who hardly minds risk.
**The profit is reversed.** Instead of earning 87 half-spreads per session (one is half the distance between bid and ask) the dealer loses 95, before
any fee. Leaning gives up no profit here: it loses 9.9 half-spreads less than symmetric quotes. It makes a losing business steadier.
<!-- table by_year: Year, Half-spread (bp), Less risk %, Kept per trade %, t (kept), Profit per session -->
| Year | Half-spread (bp) | Less risk % | Kept per trade % | t (kept) | Profit per session |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2018 | 5.14 | 54.8 | 4.12 | 3.36 | −2.58 |
| 2019 | 1.91 | 65.5 | 6.82 | 3.83 | −0.87 |
| 2020 | 0.79 | 61.6 | −69.4 | −3.19 | −32.9 |
| 2021 | 1.16 | 69.0 | −55.2 | −9.12 | −44.4 |
| 2022 | 0.75 | 65.0 | −123 | −2.32 | −51.8 |
| 2023 | 0.32 | 50.5 | −763 | −4.60 | −143 |
| 2024 | 0.36 | 51.1 | −573 | −9.50 | −185 |
| 2025 | 0.32 | 46.4 | −708 | −6.60 | −189 |
| 2026 | 0.24 | 44.8 | −840 | −8.54 | −185 |
<!-- /table -->
*One bp is 0.01%. "Kept": part of the half-spread that symmetric quotes keep; it is 100 in the model, and at 0 the dealer breaks even. "Profit": what
quotes that lean earn, in half-spreads. These are tiny now, so the numbers are huge: over all years such quotes lose 0.52 bp per trade.*

## Can it be traded?

No. The strategy loses money before any fee, and the fee comes on top. Too few data are not the reason. We charge 0.1% per trade, the [rate of a
regular customer](https://www.binance.com/en/support/announcement/28356ec3f2e241eeb8aa0d9c5c524df5), also for the shares left at the end, and the loss
grows to 11.1 bp per trade. With the 0.012% that the largest customers have paid since June 2023 it is 1.90 bp. Quotes placed further from the market
to cover the fee lose as well (`results/fees.csv`). We do not know how much money the strategy could take (its capacity), and we charge nothing for
borrowing bitcoin.

## Who pays

**In the authors' view.** They do not say who loses. The other side is a stream of market orders: traders who accept a worse price to trade at once.
In the model these orders know nothing about the next move, so the dealer keeps the whole distance between the quote and the market price. The authors
name the other danger, "the asymmetric information risk arising from informed traders", and leave it out (p. 217).

**In the data** the loser is the dealer who follows the rule. Whoever trades against these quotes gains, before the fee of a market order. Orders that
know nothing would leave the dealer the whole half-spread. Symmetric quotes keep −354% of it: at the end of the second in which the trade happens, the
price is already two half-spreads beyond the quote, and it moves on in the same direction (`results/after_the_trade.csv`). *Evidence.* That fast
traders hit outdated quotes before the dealer can change them is a *hypothesis*, since our data show no names. Others saw the same pattern with real
orders. With 232,897 small live orders on Binance's bitcoin perpetual (a future without an end date), Albers and others
([2025](https://arxiv.org/abs/2502.18625)) find that the likelier an order is to be filled, the worse the return after it. Simple two-sided quotes
lost almost 60% in about three days. On the London stock market, races to hit outdated quotes make up about 20% of the trading volume (Aquilina,
Budish and O'Neill, [2022](https://doi.org/10.1093/qje/qjab032)).

**Why they accept it.** Impatient traders pay for speed, as the model assumes. A slow dealer may be misled by what is easy to see (*hypothesis*): the
most common round trip ends in a small gain, and larger losses eat it up (Albers and others, *evidence from another market*). Dealers who stay in
business probably cancel their quotes faster (*hypothesis*).

**What changed.** Only one change can be tied to the result: a rule of the exchange. Binance charged no fee for this pair from [8 July
2022](https://www.binance.com/en/support/announcement/binance-launches-zero-fee-bitcoin-trading-10435147c55d4a40b64fcbf43cb46329) to [22 March
2023](https://www.binance.com/en/support/announcement/updates-on-zero-fee-bitcoin-trading-busd-zero-maker-fee-promotion-be13a645cca643d28eab5b9b34f2dc36).
In those months (83 days of our data), with our rule for fills unchanged, symmetric quotes kept 4.13% of the half-spread (t = 2.8); quotes that lean
earned 2.53 half-spreads, not clearly above zero (t = 1.9; `results/checks.csv`). Galati ([2024](https://doi.org/10.1016/j.jbankfin.2024.107222),
Table 2) compares the week before with the week after the start: what dealers kept went from −1.86 to 0.51 bp and the spread from 0.29 to 1.70 bp,
while these numbers moved far less on two other exchanges. *Evidence.* In 2018 and 2019 symmetric quotes also kept a little. The perpetual opened in
[September 2019](https://www.binance.com/en/blog/all/leverage-and-derivatives-overview-of-binance-futures-in-2019-421499824684900356) and soon outgrew
spot trading (the purchase of bitcoin itself). Since then news may reach the perpetual first and the spot price only afterwards. *Hypothesis: only the
dates agree.* Our numbers rule out that the paper's result was a lucky sample, since the simulation can be repeated. They cannot separate the effects
of faster rivals, narrower spreads and the perpetual, and they cannot say what readers of the paper did.

## What Lean proves

[`MarketMaking.lean`](MarketMaking.lean): a risk-averse dealer (exponential utility) who values the shares held as if they were kept to the end has
one best bid and ask, equations (29) and (30). With these quotes the average squared holdings are at every step no larger than with symmetric quotes
of the same spread. If the price has no drift (its expected move is zero), the variance of what the holdings gain and lose is no larger either. Fills
may predict the price move of their own step, but the chance of a fill must depend only on the shares held. That may be why the cut in risk survived.
The profit depends on something else: an order pushes the price some distance away, and a part of this distance stays in the price. If orders reach as
far as in the paper, 1/k on average, a bid at distance d earns money only when that part is less than kd / (1 + kd). Not proved: a cut in the risk of
the whole profit, or the best quotes of a dealer who trades on.

**What went wrong.** [`MarketMakingOutcome.lean`](MarketMakingOutcome.lean) splits any profit in two: what is earned by the end of the second in which
the fill happens, and what comes later. Without drift the later part is zero on average. Here two half-spreads were lost by the end of that second and
1.5 later, so real prices did drift. With the half-spread of 2026, the average fills of 2019 would have lost six half-spreads each. So the narrow
spread, and not a wilder price, multiplied the loss. If the price has no drift overall and fills are not likelier before good moves than before bad
ones, a quote keeps at most its distance from the market price minus the fee. In the year with the widest quotes that is 5.14 bp against a fee of 10.

## Deviations and limits

- **What could overturn the result:** quotes set on the true mid-price, renewed faster, or computed from the last minutes instead of the day before.
  Four of the six worst days are Mondays, when the quotes used the numbers of a quiet Sunday (`results/worst_days.csv`). Symmetric quotes that arrive
  one second late also lose (they keep −149% of the half-spread), and so do quotes for ether (−227% since 2025). We reject this rule with these
  inputs, not market making.
- **Another market.** The paper is about stocks, for which there is no free record like that of [Binance](https://data.binance.vision/). Its number
  for risk aversion has no meaning at another price level. We keep its effect instead: at the start of a session, one share held moves the quotes by
  0.6 times the average distance that an order reaches. Two new orders a second are close to the limit of [200,000
  orders](https://data-api.binance.vision/api/v3/exchangeInfo?symbol=BTCUSDT) a day.
- **Fills are simulated.** Nobody reacts to our quotes. The last trade stands for the mid-price (the middle between the best bid and the best ask). An
  order of ours that lies beyond the market price trades at the market price, but in the paper at its own, worse price. The dealer of Table 3 often
  sends such orders, so we tested this dealer only in the simulation and not on real prices.
- **Days left out:** by rule, two months in three, the first day of each month, and every day that follows a day with trades in fewer than half of its
  seconds.
- **Known when the design was written:** the abstract of Albers and others, and that the fee is many times the spread, so a loss after fees
  was expected.
