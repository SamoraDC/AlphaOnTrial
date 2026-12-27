# Should a market maker lean against the inventory?

Avellaneda and Stoikov (2008), [High-frequency trading in a limit order book](https://doi.org/10.1080/14697680701381228), *Quantitative Finance* 8(3),
217–224. The [journal version](https://math.nyu.edu/inmemoriam/avellaneda/HighFrequencyTrading.pdf) is open on the site of the first author's
university. We found no code by the authors, neither on their pages nor by a search.

> **Summary.** Moving both quotes to work off the inventory does cut a market maker's risk: by about half in the paper's simulation, and by 57% on
> real bitcoin prices (Binance, 2018–2026). It doesn't make the business pay, though. The simulated dealer gives up only 5% of the profit to be this
> much safer, and our own run of the simulation agrees with the paper. On Binance there is no profit to give up. The same rule loses 0.52 basis points
> a trade before fees and 11 at the usual fee of 0.1%, so it can't be traded. The paper's dealer is paid by traders in a hurry, while ours is slow,
> tends to be filled as the price is passing through the quote, and ends up paying. In 2018, in 2019 and in the months without a fee (2022–2023) the
> rule almost broke even, but always before any fee.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **110%** of the effect is left (95% interval 103% to 117%). The drop is −5.05 (t = −2.79, p = 1.00).
- The estimate did not fall, and no fall fits the 95% interval either, so there is no half-life.
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 100%. The smallest effect found with a probability of 80% is 5.16.

![Fall in risk when quotes lean against the inventory over time](results/effect.svg)

Data: 44 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/market-making/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A dealer earns the spread between bid and ask but has to hold shares while the price moves. Avellaneda and Stoikov ask what one more share is worth to
a dealer who already holds some. The more the dealer holds, the less that is, so this personal price falls as the *inventory* grows. The authors put
bid and ask around the personal price, and such quotes *lean* against the inventory. *Symmetric* quotes, the alternative, are just as far apart but
sit around the market price.

In 1000 simulated sessions, leaning earns 65.0 dollars on average instead of 68.4, with a standard deviation of 6.6 instead of 12.7 (Table 1, p. 222).
That is cheap insurance, if it also works where the prices are real.

## Reproduction

The paper uses no market data, only a simulation (p. 222), so we can repeat it. At each of 200 steps the price moves up or down by a fixed amount, and
an order reaches a quote with a probability that falls with the quote's distance.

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

*Profits are in dollars and inventories in shares, per session; "inventory" marks the quotes that lean.*

Our numbers agree with the paper's, so its result was no lucky sample. The largest gap is 2.1 standard errors, about what chance gives among 24
numbers. Our t-values at the top of the page are huge because we ran 43,200 sessions and the paper 1000.

## After the sample

On real prices the cut in risk survives and the profit turns into a loss. We let both kinds of quotes trade bitcoin against dollars (BTCUSDT) on
Binance in the first month of every quarter from 2018 to 2026. The prices and the trades are real, the quotes are ours. We renew them once a second,
in sessions of 200 seconds, and compute them from market numbers of the day before. Our bid counts as filled only when somebody sells below it, our
ask only when somebody buys above it.

The sample is a simulation, while the later data are a real market and begin almost ten years after publication. So *holds* and *reversed* compare a
model with reality here, and nothing in this study says how fast an effect was lost.

Leaning cuts the risk by 56.5% (interval 52.9% to 60.2%). The cut was above 44% in every year, though only 45.6% since 2025. The model would have
promised more: fed with bitcoin's averages, the paper's simulation gives 71.5% ([table](results/assumption.csv)). Two side results are smaller than in
the simulation (*decayed*), the cut in the inventory left at the end and the cut in risk for a dealer who hardly minds risk.

The dealer in the simulation earns 87 half-spreads a session. On Binance the same rule loses 95, before any fee. Leaning doesn't even cost anything
here, because symmetric quotes lose 9.9 half-spreads more. But all it does is make a losing business steadier.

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

*One basis point (bp) is 0.01%. "Kept" is the part of the half-spread that symmetric quotes keep: 100 in the model, 0 where the dealer breaks even.
"Profit" is what the quotes that lean earn, in half-spreads. Half-spreads are tiny now, so these numbers are huge. Over all years such quotes lose
0.52 bp per trade.*

It was the narrower spread that multiplied the loss, and not a wilder price. With the half-spread of 2026, the average fills of 2019 would have lost
more than six half-spreads each.

Only one change can be tied to the result, and the exchange made it. Binance charged no fee for this pair from [8 July
2022](https://www.binance.com/en/support/announcement/binance-launches-zero-fee-bitcoin-trading-10435147c55d4a40b64fcbf43cb46329) to [22 March
2023](https://www.binance.com/en/support/announcement/updates-on-zero-fee-bitcoin-trading-busd-zero-maker-fee-promotion-be13a645cca643d28eab5b9b34f2dc36).
In those months (83 days of our data), with our rule for fills unchanged, symmetric quotes kept 4.13% of the half-spread (t = 2.8). The quotes that
lean earned 2.53 half-spreads, which is not clearly above zero (t = 1.9; [table](results/checks.csv)). Galati
([2024](https://doi.org/10.1016/j.jbankfin.2024.107222), Table 2) compares the week before the start with the week after it. What dealers kept went
from −1.86 to 0.51 basis points and the spread from 0.29 to 1.70, while these numbers moved far less on two other exchanges.

In 2018 and 2019 symmetric quotes also kept a little, and for this we have only a hypothesis and a date that fits. The perpetual opened in [September
2019](https://www.binance.com/en/blog/all/leverage-and-derivatives-overview-of-binance-futures-in-2019-421499824684900356) and soon outgrew spot
trading, so since then news may reach the perpetual first and the spot price only afterwards. Our numbers can't separate the effects of faster rivals,
narrower spreads and the perpetual, or say what readers of the paper did.

## Can it be traded?

No. A trade loses 0.52 basis points before any fee, and the fee comes on top. At the [rate of a regular
customer](https://www.binance.com/en/support/announcement/28356ec3f2e241eeb8aa0d9c5c524df5), 0.1% per trade and also on the shares left at the end,
the loss grows to 11.1. The largest customers have paid 0.012% since June 2023, and for them it is still 1.90. Quotes placed further from the market
to cover the fee lose as well ([table](results/fees.csv)). The amount of data is not the problem.

We reject this rule with these inputs, and not market making in general. Quotes that are set on the true mid-price, renewed faster, or computed from
the last few minutes instead of the day before could overturn the result. There is a hint that old inputs hurt: four of the six worst days are
Mondays, when the quotes used the numbers of a quiet Sunday ([table](results/worst_days.csv)). But there isn't much room to be faster, since two new
orders a second are already close to Binance's limit of [200,000 orders](https://data-api.binance.vision/api/v3/exchangeInfo?symbol=BTCUSDT) a day.
And two variants that we tried lose too. Symmetric quotes that arrive one second late keep −149% of the half-spread, and quotes for ether have kept
−227% since 2025.

## Who pays

On Binance the dealer who follows the rule pays. The traders who hit these quotes gain, before the fee for their market order. Orders that know
nothing about the next move would leave the dealer the whole half-spread, but symmetric quotes keep −354% of it. By the end of the second in which the
trade happens the price is already two half-spreads beyond the quote, and it moves on in the same direction ([table](results/after_the_trade.csv)).
Our guess is that fast traders hit stale quotes before the dealer can change them. We can't check it, because our data show no names.

Real orders show the same pattern. Albers and others ([2025](https://arxiv.org/abs/2502.18625)) sent 232,897 small live orders to Binance's bitcoin
perpetual and found that the likelier an order is to be filled, the worse the return after it. Simple two-sided quotes lost almost 60% there in about
three days. On the London stock market, races to hit stale quotes make up about 20% of the trading volume (Aquilina, Budish and O'Neill,
[2022](https://doi.org/10.1093/qje/qjab032)).

The paper itself doesn't say who loses. Its dealer trades with a stream of market orders, from traders who accept a worse price to trade at once and
know nothing about the next move, and so keeps the whole distance between the quote and the market price. The authors name the other danger, "the
asymmetric information risk arising from informed traders", and leave it out (p. 217).

Why would a dealer go on losing? In the market that Albers and others studied, the most common round trip ends in a small gain, and larger losses eat
it up. That this misleads slow dealers is our guess, and so is the idea that those who stay in business cancel their quotes faster.

## What Lean proves

Risk and profit depend on different things in this model, which may be why the cut in risk survived and the profit didn't. For the risk,
[`MarketMaking.lean`](MarketMaking.lean) takes a risk-averse dealer (exponential utility) who values the shares held as if they were kept to the end.
This dealer has one best bid and one best ask, equations (29) and (30). With these quotes the average squared holdings are at every step no larger
than with symmetric quotes of the same spread. If the price also has no drift, which means that its expected move is zero, the variance of what the
holdings gain and lose is no larger either. Fills may predict the price move of their own step, but the chance of a fill must depend only on the
shares held.

For the profit it matters how far an order pushes the price and what part of that distance stays in the price. If orders reach as far as in the paper,
1/k on average, a bid at distance d earns money if, and only if, that part is less than kd / (1 + kd). The proofs don't cover the risk of the whole
profit, or the best quotes of a dealer who trades on.

[`MarketMakingOutcome.lean`](MarketMakingOutcome.lean) looks at our loss. It splits any profit into what is earned by the end of the second in which
the fill happens and what comes later, and without drift the later part is zero on average. On Binance two half-spreads were lost by the end of that
second and 1.5 later, so real prices did drift. The comparison of 2019 with 2026 above is proved there too. As for the fee: if the price has no drift
overall and fills are not likelier before good moves than before bad ones, a quote keeps at most its distance from the market price minus the fee. In
the year with the widest quotes that is 5.14 basis points against a fee of 10.

## Deviations and limits

- Known before the design: the abstract of Albers and others, and that the fee is many times the spread, so a loss after fees was expected.
- Our fills are simulated, and the market doesn't react to our quotes. The last trade stands in for the mid-price.
- The paper is about stocks, for which there is no free record like that of [Binance](https://data.binance.vision/). Its number for risk aversion has
  no meaning at another price level, so we keep its effect instead: at the start of a session, one share held moves the quotes by 0.6 times the
  average distance that an order reaches.
- An order of ours that lies beyond the market price trades at the market price, but in the paper at its own, worse price. The dealer of Table 3 often
  sends such orders, so we tested this one only in the simulation.
- We charge nothing for borrowing bitcoin, which flatters the rule, and we don't know how much money it could take.
- Days left out, by rule: two months in three, the first day of each month, and every day that follows one with trades in fewer than half of its
  seconds.
