# Do all orders move the price, or only trades?

Cont, Kukanov and Stoikov (2014), [The Price Impact of Order Book Events](https://doi.org/10.1093/jjfinec/nbt003), *Journal of Financial Econometrics*
12(1), 47–88. We read the [open working paper](https://arxiv.org/abs/1011.6402) (third version, April 2011; the first dates from November 2010).
Tables and pages below refer to that third version. We searched and found no code by the authors.

> **Summary.** The price moves when the balance between buy and sell orders in the order book (the list of waiting orders) changes, even without a
> trade. In the paper this *order flow* explained 65% of the price changes over ten seconds in US stocks. In crypto futures it explains 67.7% from
> 2023 to 2024 on Binance and 62.2% up to December 2026 on Bybit. But it explains the price change of the same ten seconds, not of the next ten.
> Traders who follow the flow with market orders, which are filled at once, gain 0.41 basis points (hundredths of 1%) before paying about 10 in fees.
> The people who pay are those who wait with orders in the book: they lose 0.62 basis points per trade before fees, because the price tends to keep
> moving against them after the fill.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **not a strategy** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2010-04 to 2010-04 | 2023-06 to 2024-03 |
| **Price changes explained by order flow imbalance**, R² in % | 65.0 (56.9)\* | 67.7 (68.1)\* |
| Explained beyond what trades alone explain, points of R² | 33.0 (28.8)\* | 26.1 (25.8)\* |
| Fall of the impact with depth (1 = half the impact at twice the depth), exponent | 0.98 (40.8)\* | 1.15 (27.9)\* |
| Part of the move still there a minute later, % |  | 107 (77.5)\* |
| Loss of a filled resting order in ten seconds, net of the half-spread it earned, basis points |  | 0.62 (8.4)\* |
| Price changes explained on Bybit, ten quotes a second, R² in % (data 2023-07 to 2026-12) | 65.0 (56.9)\* | 62.2 (27.9)\* |

\* the 95% interval excludes “no effect”.

- Distance from "no effect" (0.56), as a share of the same distance in the paper: 104% (95% interval 100% to 108%). Another market or period is used, so a difference may come from the market and not from time.

![Price changes explained by order flow imbalance over time](results/effect.svg)

Data: 942 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A price can move without a trade: it is enough that the orders waiting at the best price are withdrawn. The authors therefore add up everything that
changes the two best queues of the order book. Shares that join the best bid or leave the best ask count as plus, the opposite as minus, whether by
new orders, cancellations or trades. The sum is the *order flow imbalance* (OFI). In 50 US stocks in April 2010 it explained 65% of the variance of
price changes over ten seconds (the R² of a regression, Table 2). The imbalance of trades alone explained 32% (Table 4). The impact of one share falls
with depth, the number of shares waiting at the best prices, with an exponent of 0.98 (Table 3), where 1 means that twice the depth halves the impact.

**It explains, it does not forecast.** The flow and the price change belong to the *same* ten seconds. Nobody knows that flow before these seconds are
over.

## Reproduction

The paper's quote data must be bought, so we could not recompute its number: *not testable*. We checked the code on two substitutes: quotes of Bank of
America and Chevron in March 2011, one per second, which Stoikov [published](https://github.com/sstoikov/microprice) with a later paper, and three
days of May and June 2023, the development days, with every quote of ten crypto futures of Binance. These are perpetual contracts: they never expire
and are settled in the dollar coin USDT. The table shows averages over half-hour regressions, as in Tables 2 to 4.

<!-- table comparison: Average, Paper, BAC and CVX 2011, Binance development -->
| Average | Paper | BAC and CVX 2011 | Binance development |
| --- | ---: | ---: | ---: |
| Half-hours | 13,650 | 572 | 1,240 |
| R² of order flow, every quote % | 65.0 |  | 68.7 |
| … ten quotes a second % |  |  | 62.7 |
| … one quote a second % |  | 58.3 | 53.9 |
| … without the quotes that change a price % |  |  | 58.9 |
| R² of trades alone % | 32.0 |  | 49.4 |
| R² of both % | 67.0 |  | 79.4 |
| Exponent of depth | 0.98 | 1.12 | 0.91 |
<!-- /table -->

- **Similar size.** The OFI explained 69% in crypto futures. With only one quote per second it explains 15 points less there, which fits the 58% in US
  stocks.
- **The fit is not only arithmetic.** A quote that changes a price is itself part of the OFI. Without such quotes, 59% is left; the paper reports 35%
  to 60% for some of its stocks (footnote 3).
- **Trades matter more here.** They explain 49% alone and add 11 points to what the OFI explains, not 2 as in the paper. One likely reason: the OFI
  counts only the first of the price levels that a large order sweeps.

## After the sample

The later data are every eighth day of the same contracts from 10 June 2023 to 24 March 2024 (Binance's files end that month), and every 48th day of
five of them on Bybit until December 2026. Bybit sends about ten books per second, so its numbers should be compared with the line "ten quotes a
second" above.

*Present* means only that the relation is clearly stronger than chance, here 13 years later and in another market. It does not say that nothing was
lost. On Binance the order flow explained 67.7% of the price changes over ten seconds, with a 95% interval from 65.0% to 70.4%. On Bybit it was 62.2%
(55.1% to 69.2%); the same five contracts give 63% to 64% on Binance with ten quotes a second.

<!-- table calendar -->
| Half-year | Binance days | Binance % | Bybit days | Bybit % |
| --- | ---: | ---: | ---: | ---: |
| 2023, first half | 6 | 62.9 | 1 | 61.7 |
| 2023, second half | 23 | 63.3 | 4 | 58.9 |
| 2024, first half | 11 | 63.9 | 4 | 59.6 |
| 2024, second half |  |  | 4 | 67.2 |
| 2025, first half |  |  | 4 | 67.9 |
| 2025, second half |  |  | 3 | 65.7 |
| 2026, first half |  |  | 4 | 59.8 |
| 2026, second half |  |  | 4 | 57.1 |
<!-- /table -->

*Five contracts, ten quotes a second. The first line includes the development days: three on Binance and the only one on Bybit.*

**How fast does it fade?** We see no clear decline, but we cannot rule out a slow one. On Bybit the two half-years of 2026 are below the three before
them, with four days each. On Binance the contracts moved apart, which the average hides: from the three development days to the later ones the order
flow went from 71% to 58% for Solana and from 65% to 56% for Injective, but from 52% to 61% for Bitcoin and from 49% to 62% for Ethereum
([table](results/contracts.csv)). A line through the later days of all ten contracts points down, but we drew it only after seeing the data.

The other findings are present as well. Order flow explains 26 points more than trades alone. Twice the depth cuts the impact by a little more than
half: the exponent is 1.15 (1.04 to 1.27), because of Bitcoin (2.08), Solana and Ethereum; for the seven contracts with coarser prices it is close
to 1. And the move is still there after a minute: 107% of it (103% to 111%). We did not look further than a minute.

**What the numbers can separate.** An effect can shrink because the first estimate was lucky, because investors learned of it, because costs or rules
changed, or because a risk or a loser went away. Here there is no fall from the paper's 65% to explain, and because both the market and the years are
different, we could not split a fall into these causes. Only the 27 later days on Bybit show the effect of time alone.

## Can it be traded?

The paper proposes no trade, so there is no verdict. The table shows two ways to use the law on the later Binance days, in basis points (hundredths of
1%) of the value traded:

<!-- table sides -->
| Who | Share of value % | Half-spread earned | Price moves against it | Result | t |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resting order, any trade | 100 | 2.31 | 2.93 | −0.62 | −8.40 |
| … hit by a trade with the last imbalance | 56.0 | 2.43 | 3.20 | −0.77 | −4.89 |
| … hit by a trade against it | 44.0 | 2.16 | 2.60 | −0.44 | −3.68 |
| Follower of a strong imbalance, one minute |  |  |  | 0.41 | 4.32 |
| Fee of a market order |  |  |  | −5.00 |  |
| Fee of a resting order |  |  |  | −2.00 |  |
<!-- /table -->

**Following.** The signal is an imbalance larger than nine in ten of those in the half-hour before. In the next minute the price moves on in the same
direction by 0.41 basis points (t = 4.3; the t-value is an estimate divided by its standard error). This is measured without delay and at mid-prices,
halfway between the best bid and the best ask. A real trader also pays the spread and trades later. Two market orders cost about 10 in
[fees](https://www.binance.com/en/support/faq/360033544231). So following fails because the gain is small, not because data are lacking.

**Waiting.** A resting order is a standing offer in the book. When somebody trades with it, its price is on average 2.31 better than the mid-price
just before. Ten seconds later the price has moved 2.93 against it. That is a loss of 0.62 before a fee of 2, in every one of the ten contracts (0.41
to 0.83). The 2.31 is more than half of the usual spread, because large orders use up several price levels; for Bitcoin the spread is only 4.6 steps
of 0.022 basis points. The loss does not depend on how it is split into these two parts.

**The book matters.** Depth here is only what waits at the best price: on average 303 thousand dollars for Bitcoin, less than 2 thousand for
Injective. A larger order moves the price itself, and no line of the table includes that.

## Who pays

**In the authors' view.** The version that we read proposes no trade and measures nobody's loss. It says who is exposed: when the spread is narrow,
"limit order traders may avoid being 'picked off' only by lowering the number of submitted orders" (p. 15). The book then becomes thinner, and the
next order moves the price more. The abstract of the journal version adds that the OFI can measure this risk of resting orders.

**In the data** the loser is indeed the owner of the resting order. This loss of 0.62 basis points (t = 8.4) is the gain of those who trade against
the order, before fees. It is larger when the trade goes with the flow of the last seconds (0.77) than when it goes against it (0.44). The gain does
not stay with the other side either: a market order pays 5 to the exchange. *Evidence.*

**Why they accept it.** For somebody who has to trade anyway, waiting is cheaper: 0.62 and a fee of 2 make 2.62 basis points. The average market order
costs 4.38, a fee of 5 minus the 0.62 that it gains in ten seconds, and more for a trader who knows nothing about the next seconds. This comparison
leaves out the times when the price runs away and the order is never filled. Dealers pay less and may hedge elsewhere; our data show no names.
*Hypothesis.*

**What changed.**
- *Rebates.* Since [3 January 2024](https://www.binance.com/en/support/announcement/detail/f5d3200b65104308b8349cee59a2296e) Binance pays its largest
  dealers a rebate, a fee in reverse, of up to 0.5 basis points of the value filled in USDT contracts. That is less than the average loss of 0.62. To
  earn money, a dealer needs better fills than the average: a place at the front of the queue, or a faster withdrawal. *Our data show no queue:
  hypothesis.*
- *Fees.* The market order of a regular client cost 4 basis points on 31 May 2023 and 5 on 1 May 2024 ([our list](../../catalogue/fees.csv)). The day
  of the change is unknown, so we use 5. At 4 the follower would still pay 8 for a gain of 0.41.
- *Price steps.* The prices of Solana and Injective rose several times in these months while their price step stayed the same, so the step became
  small compared with the price, and their order flow explained less. *That one causes the other is a hypothesis.*
- *The law itself.* The paper derives it from how a book works, not from a mistake that investors could discover and correct. *That may be why it
  lasts (hypothesis).*

## What Lean proves

[`OrderFlowImbalance.lean`](OrderFlowImbalance.lean) takes the stylised book of section 2.2: every price level behind the best one holds *D* shares,
and orders arrive only at the best prices. The paper counts every share. But when one order takes several levels at once (a *sweep*), the OFI computed
from quotes counts only the shares of the first queue.

1. If the best bid holds *D* shares at the start, the bid price moves by the net number of shares added there, divided by *D* and rounded up (p. 6),
   also when an order sweeps.
2. The mid-price changes by (OFI + *U*)/(2*D*) ticks (price steps), with an error below one tick. *U* is the number of shares that sweeps took behind
   the first queue, those of buyers minus those of sellers. Without sweeps this is equation 1.
3. If *U* is worth at most *s* levels in every interval, the R² is at least 1 − (1 + *s*/2)² over the variance of the price changes in ticks, and the
   slope is near 1/(2*D*).

**Where real books break this.** Without sweeps, the law must fit well where prices move by many ticks. We see the reverse: on the later days it fits
worst for the four contracts with the finest price steps (Bitcoin, Ethereum, Solana, Injective). Trades, which count all swept shares, add 13 to 18
points for these four, and 3 to 7 for the others ([table](results/contracts.csv)). Sweeps would explain this, but so would uneven or empty levels:
*hypothesis.*

**Why the law pays nobody** ([`OrderFlowImbalanceOutcome.lean`](OrderFlowImbalanceOutcome.lean)). *Forecasting:* the R² of a forecast is that of the
law times the squared correlation of one flow with the next, if the present flow predicts nothing of what the law leaves unexplained. With our 67.7%,
a correlation of 0.1 leaves less than 0.7%. The paper calls that correlation small (p. 7); we tested neither the correlation nor the condition.
Without the condition, a flow that never repeats could still forecast up to the third that the law leaves open. If the law is exact and the next flow
is balanced and independent of the present one, no rule gains anything on average. *Following* gains exactly when the slope of the law times the flow
that the trader catches, plus what the trader predicts of the rest, exceeds the costs. Even 24 times our 0.41 would not pay two fees of 5. *Waiting:*
if each kind of fill loses what we measured, the highest rebate, 0.5, is enough only if less than a fifth of the filled value comes from trades in the
direction of the flow; in the whole market it was 56%.

## Deviations and limits

- **The journal version was not read**, only its [abstract](https://ideas.repec.org/a/oup/jfinec/v12y2014i1p47-88..html). Tables may differ.
- **We computed the published t-values**: the average of the 50 printed stocks divided by its standard error. For an R² they start from the 0.56% that
  pure chance explains. That is a low bar: what counts is the distance to 65%.
- **The contracts decide the average.** On the development days the R² ran from 49% for Ethereum, whose price step is about 0.05 basis points, to 82%
  for XRP with about 2. We took the ten contracts with the largest traded value in April 2023, before the first quote file.
- **Few days.** In [simulations](../../tests/papers/test_order_flow_imbalance.py) with 37 days, the 95% intervals of the depth exponent contain the
  true value 98% to 99% of the time, so they are too wide.
- **Holes.** Half-hours that touch a minute without any quote are left out: on 17 May 2023 the files have no quotes until 08:46, but they do have
  trades. We do not use the paper's filter, which drops the 5% of quotes with the widest spreads (p. 26).
- **Known when the design was written**: the US quotes of 2011, the development days and 1 June 2023, on which we chose the effects that have no
  published number; and two abstracts. They say that on BitMEX trades explain more than the OFI (Silantyev,
  [2019](https://doi.org/10.1007/s42521-019-00007-w)), and that in stocks an OFI from several price levels explains more (Cont, Cucuringu and Zhang,
  [2023](https://doi.org/10.1080/14697688.2023.2236159)). A search showed a page on Binance futures; we did not open it.
