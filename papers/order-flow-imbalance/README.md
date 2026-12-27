# Do all orders move the price, or only trades?

Cont, Kukanov and Stoikov (2014), [The Price Impact of Order Book Events](https://doi.org/10.1093/jjfinec/nbt003), *Journal of Financial Econometrics*
12(1), 47–88. We read the [open working paper](https://arxiv.org/abs/1011.6402) in its third version of April 2011 (the first dates from November
2010), and the tables and pages below are those of that version. We searched for code by the authors and found none.

> **Summary.** A price can move without a single trade, because orders that wait at the best price can be withdrawn. Count everything that enters or
> leaves the two best queues, trades included, and this *order flow* explains about two thirds of the price change of the same ten seconds, but not of
> the next ten. It was 65% in the paper's US stocks. Years later, in crypto futures, it is 67.7% on Binance (2023 to 2024) and 62.2% on Bybit (up to
> December 2026). So the law is still there, and it pays nobody. Traders who follow the flow with market orders gain 0.41 basis points before paying
> about 10 in fees. After a fill the price tends to keep moving against a resting order, and its owner loses 0.62 basis points per trade before fees.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- The distance from "no effect" (0.56) is 104% of the same distance in the paper (95% interval 100% to 108%). It comes from another market or period, so a difference need not be decay.

![Price changes explained by order flow imbalance over time](results/effect.svg)

Data: 942 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/order-flow-imbalance/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A trade is only one way to empty a queue. The orders that wait at the best price can also be withdrawn, and then the price moves although nothing was
bought or sold. So the authors add up everything that changes the two best queues of the book. Shares that join the best bid or leave the best ask
count as plus, the opposite as minus, whether by new orders, cancellations or trades. The sum is the *order flow imbalance* (OFI). In 50 US stocks in
April 2010 it explained 65% of the variance of price changes over ten seconds (Table 2). The imbalance of trades alone explained 32% (Table 4).

They also measured how hard one share pushes. Its impact falls with depth, the number of shares waiting at the best prices, with an exponent of 0.98
(Table 3). An exponent of 1 means that twice the depth halves the impact.

All of this is contemporaneous. The flow and the price change belong to the *same* ten seconds, and the flow isn't known until these seconds are over.

## Reproduction

The paper's quotes have to be bought, so we couldn't recompute its number: *not testable*. To check our code we used two substitutes. One is a set of
quotes of Bank of America and Chevron from March 2011, one per second, which Stoikov [published](https://github.com/sstoikov/microprice) with a later
paper. The other is our three development days in May and June 2023, with every quote of ten crypto futures of Binance (USDT perpetuals). As in Tables
2 to 4 of the paper, the numbers are averages over half-hour regressions:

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

The size is about right. In the crypto futures the OFI explained 69%. With only one quote per second it explains 15 points less there, which agrees
with the 58% in the two US stocks. Some of this is arithmetic, because a quote that changes a price is itself part of the OFI. But without such quotes
59% is left, and the paper reports 35% to 60% for some of its stocks (footnote 3).

Trades matter more here than in the paper. Alone they explain 49%, and they add 11 points to what the OFI explains, where the paper has 2. One likely
reason is that the OFI counts only the first of the price levels that a large order sweeps.

## After the sample

Order flow explains about as much as in the paper, so there is no fall from its 65% to account for. In the same ten contracts on Binance it was 67.7%
of the price changes over ten seconds (interval 65.0% to 70.4%), measured on every eighth day from 10 June 2023 to 24 March 2024, the month in which
the files end. On Bybit it was 62.2% (55.1% to 69.2%), in five of them and on every 48th day until December 2026. The two exchanges run on different
clocks, though. Bybit sends about ten books per second, and with ten quotes a second the same five contracts give 63% to 64% on Binance.

All this is 13 years later and in another market. The verdict *present* means only that the relation is clearly stronger than chance there. It does
not say that nothing was lost, and with the market and the years both different we couldn't have split a loss into its causes. Only the 27 later days
on Bybit show the effect of time alone:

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

We see no clear decline, but we can't rule out a slow one. On Bybit the two half-years of 2026 are below the three before them, with four days each.
On Binance a line through the later days of all ten contracts points down, but we drew it only after seeing the data.

The Binance average also hides that the contracts moved apart. From the three development days to the later ones the share fell for Solana (from 71%
to 58%) and Injective, while it rose for Ethereum (from 49% to 62%) and Bitcoin ([table](results/contracts.csv)). The prices of Solana and Injective
rose several times in these months while their price step stayed the same, so the step became small compared with the price. Perhaps that is why their
order flow explains less now, but this is a hypothesis.

The other findings are there as well. Order flow explains 26 points more than trades alone. Twice the depth cuts the impact by a little more than
half: the exponent is 1.15 (1.04 to 1.27). Bitcoin (2.08), Solana and Ethereum push it up, and for the seven contracts with coarser prices it is close
to 1. The move also lasts, at least for the one minute that we looked at. After that minute 107% of it is still there (103% to 111%).

The paper derives this law from how a book works, not from a mistake that investors could discover and correct. That may be why it lasts, but we can't
prove it.

## Can it be traded?

We looked at two ways to use the law, and neither makes money. Following the flow gains 0.41 basis points against about 10 in fees. Waiting in the
book loses 0.62 even before the fee of 2. (There is no verdict, because the paper proposes no trade.) These are the later Binance days, in basis
points of the value traded:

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

The follower trades when the imbalance is larger than nine in ten of those in the half-hour before. In the next minute the price moves on in the same
direction by 0.41 basis points (t = 4.3), so the flow does say a little about the future. But this is measured at mid-prices and without delay, while
a real trader comes later, pays the spread and sends two market orders, which cost about 10 in
[fees](https://www.binance.com/en/support/faq/360033544231). The gain is far too small for that, and more days of data wouldn't make it larger.

The resting order begins with an advantage. When a trade hits it, its price is on average 2.31 better than the mid-price just before. Ten seconds
later the price has moved 2.93 against it. In every one of the ten contracts this adverse selection is larger than what the fill earned, which leaves
a loss of 0.41 to 0.83. The 2.31 is more than half of the usual spread, because large orders use up several price levels. (For Bitcoin the spread is
only 4.6 steps of 0.022 basis points.) How the loss is split into these two parts makes no difference to its size.

A larger order would also move the price itself, and no line of the table includes that. Depth here is only what waits at the best price, on average
303 thousand dollars for Bitcoin and less than 2 thousand for Injective.

## Who pays

It is the owner of the resting order. Their loss of 0.62 basis points (t = 8.4) is what the traders on the other side gain, before fees. The loss is
larger when the trade goes with the flow of the last seconds (0.77) than when it goes against it (0.44). But the other side doesn't keep the money,
because a market order pays 5 to the exchange.

The working paper proposes no trade and measures nobody's loss. It does say who is exposed: when the spread is narrow, "limit order traders may avoid
being 'picked off' only by lowering the number of submitted orders" (p. 15). The book then becomes thinner, and the next order moves the price more.
The abstract of the journal version adds that the OFI can measure this risk of resting orders.

So why do they wait? For a client who has to trade in any case it is still the cheaper way: 0.62 and a fee of 2 make 2.62 basis points. The average
market order costs 4.38, the fee of 5 minus the 0.62 that it gains in ten seconds, and more for a trader who knows nothing about the next seconds.
This leaves out the times when the price runs away and the order is never filled. Dealers pay less and may hedge elsewhere. That these are the reasons
is a hypothesis, because our data show no names.

Even the rebate is not enough for a dealer with average fills. Since [January 2024](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) Binance
pays its largest market makers up to 0.5 basis points of the value filled in USDT contracts, less than the average loss of 0.62. To earn something
they would need better fills than the average, from a place at the front of the queue or from a faster withdrawal. Our data show no queue, so we can't
check this either. The fee that a regular client pays for a market order went up in these months, from 4 basis points in May 2023 to 5 by May 2024. We
don't know the day and use 5, but at 4 the follower would still pay 8 for a gain of 0.41.

## What Lean proves

Imagine a book in which every price level behind the best one holds the same number of shares, *D*, and orders arrive only at the best prices (section
2.2). In such a book the price has to follow the flow, almost by counting, and [`OrderFlowImbalance.lean`](OrderFlowImbalance.lean) proves it. If the
best bid holds *D* shares at the start, the bid price moves by the net number of shares added there, divided by *D* and rounded up (p. 6).

This stays true when one order takes several levels at once, a *sweep*. But then the OFI has a blind spot. The paper counts every share, while the OFI
computed from quotes counts only the shares of the first queue. Let *U* be the number of shares that sweeps took behind the first queue, those of
buyers minus those of sellers. The mid-price then changes by (OFI + *U*)/(2*D*) price steps, with an error below one step. Without sweeps this is
equation 1 of the paper. And if *U* is worth at most *s* levels in every interval, the R² is at least 1 − (1 + *s*/2)² over the variance of the price
changes in steps, and the slope is near 1/(2*D*).

Real books break this picture somewhere. Without sweeps the law must fit well where prices move by many steps, and we see the reverse: on the later
days it fits worst for the four contracts with the finest price steps (Bitcoin, Ethereum, Solana, Injective). Trades, which count all swept shares,
add 13 to 18 points for these four and 3 to 7 for the others ([table](results/contracts.csv)). Sweeps would explain this. So would uneven or empty
levels, and we can't tell which it is.

[`OrderFlowImbalanceOutcome.lean`](OrderFlowImbalanceOutcome.lean) shows why such a strong law pays nobody. Take the forecaster first. If the present
flow predicts nothing of what the law leaves unexplained, the R² of a forecast is that of the law times the squared correlation of one flow with the
next. With our 67.7%, a correlation of 0.1 leaves less than 0.7%. The paper calls that correlation small (p. 7). We tested neither the correlation nor
the condition, and without the condition a flow that never repeats could still forecast up to the third that the law leaves open. If the law is exact
and the next flow is balanced and independent of the present one, no rule gains anything on average.

A follower gains on average if, and only if, the slope of the law times the flow that they catch, plus what they predict of the rest, exceeds the
costs. Even 24 times our 0.41 would not pay two fees of 5. For the owner of a resting order, suppose that each kind of fill loses what we measured.
Then the highest rebate, 0.5, is enough only if less than a fifth of the filled value comes from trades in the direction of the flow. In the whole
market it was 56%.

## Deviations and limits

- Known before the design: the US quotes of 2011, the development days and 1 June 2023, on which we chose the effects that have no published number,
  and two abstracts. They say that on BitMEX trades explain more than the OFI (Silantyev, [2019](https://doi.org/10.1007/s42521-019-00007-w)), and
  that in stocks an OFI from several price levels explains more (Cont, Cucuringu and Zhang, [2023](https://doi.org/10.1080/14697688.2023.2236159)). A
  search showed a page on Binance futures, which we did not open.
- We did not read the journal version, only its [abstract](https://ideas.repec.org/a/oup/jfinec/v12y2014i1p47-88..html). Its tables may differ.
- The choice of contracts decides the average. On the development days the R² ran from 49% for Ethereum, whose price step is about 0.05 basis points,
  to 82% for XRP with about 2. We took the ten contracts with the largest traded value in April 2023, before the first quote file.
- The published t-values are ours, the average of the 50 printed stocks divided by its standard error. For an R² they start from the 0.56% that pure
  chance explains. That is a low bar, and the distance to 65% says more.
- Our days are few. In [simulations](../../tests/papers/test_order_flow_imbalance.py) with 37 days, the 95% intervals of the depth exponent contain
  the true value 98% to 99% of the time, so they are too wide.
- Half-hours that touch a minute without any quote are left out. On 17 May 2023 the files have no quotes until 08:46, although they do have trades. We
  don't use the paper's filter, which drops the 5% of quotes with the widest spreads (p. 26).
