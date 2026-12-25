# If the order book tells the next price, why do takers and makers both lose?

Albers, Cucuringu, Howison and Shestopaloff (2025), [The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns
Trade-Off](https://doi.org/10.48550/arXiv.2502.18625), working paper, February 2025. We read [version 2](https://arxiv.org/pdf/2502.18625v2) of November
2025. We found no journal version and no code.

> **Summary.** The imbalance of the Bitcoin order book says whether more volume is waiting to buy or to sell. The paper finds that it is usually right
> about the next price and that traders on both sides still lose money. Whoever follows it with market orders earns 1.04 basis points (one is 0.01%)
> per round trip, that is, for buying and selling again, and pays 3 in fees. Whoever leaves an order waiting is filled when the price turns against
> it. We reproduced both losses (the first: 1.91 against 1.96), but not the one strategy of the paper that gained. From 2024 to 2026, on another
> exchange, the first loss was still 1.93. The verdict "holds" refers to this loss, which comes entirely from fees; the gain before fees also stayed,
> at 1.07. The signal cannot be traded: in eight contracts, 0.1 second late and at the usual fee, it loses 22.6 per round trip. The losers, by our
> estimate of the queues, are the owners of orders that wait in the middle or at the end of a queue, and the exchange charges both sides.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **holds** | **no** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 2024-02-12 to 2024-02-19 | 2024-02 to 2024-02 | 2024-02 to 2026-12 | 2024-02 to 2025-02 | 2025-03 to 2026-12 |
| **Loss of the imbalance taker after the paper's fees**, basis points per round trip | 1.96 (124.7)\* | 1.91 (131.2)\* | 1.93 (42.0)\* | 1.86 (40.9)\* | 1.97 (29.9)\* |
| Gain of the imbalance taker before fees, basis points per round trip | 1.04 (65.9)\* | 1.09 (75.0)\* | 1.07 (23.2)\* | 1.14 (25.1)\* | 1.03 (15.5)\* |
| Loss of the maker who always quotes, after the paper's rebate, basis points per round trip | 0.43 (18.3)\* | 0.48 (17.8)\* | 0.78 (16.9)\* | 0.87 (15.3)\* | 0.74 (9.1)\* |
| Gain of the maker who waits for a reversal, after the paper's rebate, basis points per round trip | 0.71 (1.8) | −0.78 (−2.7) | −0.30 (−0.2) | −1.78 (−1.5) | 0.54 (0.3) |
| Gain of the imbalance taker 0.1 s late, eight contracts, at mid-prices, basis points per round trip |  |  | 1.07 (27.0)\* | 1.02 (11.7)\* | 1.10 (17.8)\* |
| … the same after trading costs |  |  | −22.6 (−11.5)\* | −18.2 (−38.1)\* | −25.1 (−11.7)\* |
| Change per year of that gain, % of the average |  |  | 6.66 (1.1) | 32.2 (2.0) | 4.36 (0.4) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **101%** of the effect in the sample (95% interval 95% to 107%). The drop is −0.023 (t = −0.48, p = 0.68).
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall (95% interval: 20.1 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect that would be found with a probability of 80% is 0.15. If half of the effect were lost, this would show as a drop with probability 100%, and as *decayed* less often, since the effect must then also stay above zero.

![Loss of the imbalance taker after the paper's fees over time](results/effect.svg)

Data: 1,552 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `6cc00ca` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim
**The main number of this report is a loss, and it comes from fees; the number to watch is the gain before fees.** The *imbalance* compares the two
best queues of an order book: it is +1 when all waiting volume wants to buy, −1 when all of it wants to sell. The authors sent 232,897 small orders to
Binance's Bitcoin future, 12 to 19 February 2024, and tested simple rules on 79 hours of that week (p. 22, Table 2). At that time a *taker*, who
trades at once, paid a fee of 1.5 basis points (bp, 0.01%) in the best case; a *maker*, whose order waits, got a rebate (a payment from the exchange)
of 0.5.
- **The taker** buys when the imbalance is above 0.5 and sells when it is below −0.5. Per round trip this earns 1.04 bp and pays 3, so 1.96 is lost.
- **The basic maker** quotes on both sides, or on one side only to close an open position, and loses 0.43; makers who follow the imbalance lose no
  less. This is the *dilemma*: a waiting order is filled when the price turns against it, and it is left behind when the price moves in its favour.
- **The way out** in the paper is to quote against the imbalance when a model of 173 signals expects a *reversal* of the price; this earned 0.71 to
  1.21 at the three highest of 15 thresholds (Table 4).

## Reproduction
**We reproduce the results of the taker and the makers, but not that of the reversal strategy.** We replayed the public quotes and trades of that
week, not the authors' own orders.
- **The taker** ([table](results/taker.csv)): 1.09 before fees against 1.04 in the paper (1.06 to 1.12 in any 79 hours). Our taker looks at the book
  ten times a second and makes three times as many round trips (16,960 a day against 5,750). If it looks only every two seconds, it makes about as
  many as the paper's and gains 1.08; reacting to every single quote would bring only 0.33. A delay of 0.1 second, ignored in the paper (footnote 14),
  takes a quarter.
- **The makers.** Our data do not show the place of an order in the queue, so we use four rules for a fill: first in the queue (the most favourable),
  a *middle* estimate (orders ahead of ours and behind it are cancelled at the same rate), the end of the queue, and filled only when the price passes
  the order. With the middle rule, which the design names as the main one, the basic maker loses 0.48 (average over blocks) against 0.43, but trades
  [more often](results/counts.csv): 15,613 round trips a day against 3,835 (Table 2) or 7,690 (Table 4).

<!-- table makers: Maker, Paper, Filled: front, Filled: middle, Filled: back -->
| Maker | Paper | Filled: front | Filled: middle | Filled: back |
| --- | ---: | ---: | ---: | ---: |
| Orders that are filled, % | 54.6 | 89.6 | 60.1 | 58.1 |
| Price five seconds after a fill, bp | −0.80 | −0.12 | −0.71 | −0.75 |
| … after an order that was not filled |  | 0.96 | 0.96 | 0.96 |
| … after a fill on the days the model has not seen | −0.74 | −0.10 | −0.67 | −0.71 |
| … if it expects a reversal | −0.62 | −0.40 | −0.57 | −0.58 |
| Always quotes, bp per round trip | −0.43 | 0.89 | −0.49 | −0.60 |
| Follows the imbalance | −0.47 | 1.78 | −0.55 | −0.74 |
| … and cancels when it turns | −0.49 | 1.82 | −0.55 | −0.64 |
| Waits for a reversal | 0.71 | −0.24 | −0.68 | −0.69 |
| … with orders 0.1 s late |  | −0.074 | −0.74 | −0.76 |
<!-- /table -->
*The paper's week. The last five rows are in bp per round trip and include two rebates of 0.5.*
- **The reversal.** Our model, fitted on four days and tried on the other four, picks slightly better orders than average, as in the paper (Table 3),
  but its round trips lose 0.78 (95% interval −2.04 to 0.48). The paper's 0.71 is not clearly above zero either: by its Table 4 the t-value, the
  estimate divided by its standard error, is 1.8.

## After the sample
**The verdict *holds* means that the taker still loses: 1.93 bp per round trip with the paper's fees, on 69 days of another exchange, Bybit.** The
gain before fees holds too: 1.07 (interval 0.96 to 1.18), 98% of that in the sample (88% to 108%). It was 1.14 until the paper came out and 1.03 since
then (this difference was not tested). If the gain had fallen to half, our test would have shown it.

<!-- table makers_bybit: Maker, Paper, Filled: front, Filled: middle, Filled: back -->
| Maker | Paper | Filled: front | Filled: middle | Filled: back |
| --- | ---: | ---: | ---: | ---: |
| Orders that are filled, % | 54.6 | 80.7 | 56.1 | 54.4 |
| Price five seconds after a fill, bp | −0.80 | −0.28 | −0.87 | −0.91 |
| … after an order that was not filled |  | 1.04 | 1.04 | 1.04 |
| … after a fill on the days the model has not seen | −0.74 | −0.28 | −0.87 | −0.91 |
| … if it expects a reversal | −0.62 | −1.23 | −1.52 | −1.54 |
| Always quotes, bp per round trip | −0.43 | 0.63 | −0.81 | −0.91 |
| Follows the imbalance | −0.47 | 1.30 | −0.87 | −1.02 |
| … and cancels when it turns | −0.49 | 1.53 | −1.03 | −1.08 |
| Waits for a reversal | 0.71 | −0.57 | −1.16 | −1.24 |
| … with orders 0.1 s late |  | −0.50 | −1.58 | −1.58 |
<!-- /table -->
*Bitcoin on Bybit, after the paper's week. This table averages over all fills together; the table at the top averages over days.*

- **The dilemma in two numbers.** Five seconds after a fill the price is 0.87 against the order; an order that was cancelled without a fill would have
  been 1.04 ahead. All orders together are worth about nothing, −0.03. So prices in general do not move against the maker; the maker loses because of
  which orders are filled.
- **The basic maker** loses 0.78, against 0.48 in the paper's week. Much of the difference probably comes from the other exchange: on the [one day
  compared](results/same_day.csv) the maker lost 0.49 on Binance and 0.73 on Bybit; the taker gained 1.08 and 1.06.
- **On Bybit itself both shrank** ([half-years](results/calendar.csv), not tested; the code was written on early 2023): the maker's loss from 1.22 in
  early 2023 to 0.67 in late 2026, the taker's gain from 1.44 to 0.92. The "change per year" of +6.7% (t = 1.1) covers eight contracts, 0.1 s late,
  after the paper's week. Their gain had fallen before that, from 2.58 to 0.91 in early 2024; since then no change is shown.
- **The reversal strategy is neither confirmed nor refuted.** On the later days it makes −0.30 (t = −0.2, interval −3.44 to 2.85), and the paper's
  0.71 lies well inside this interval. The test is weak: only few orders pass the threshold, and our model, fitted once on ten days of 2023, chose
  worse fills than the average. So this result judges our copy of the model, not the authors' own.

## Can it be traded?
**No: the costs are many times the gain, and more data would not change that.**
- **Taking.** On eight contracts, 0.1 second late, the rule gains 1.07 at mid-prices. With orders of 10,000 dollars that walk through the book and two
  [fees](../../catalogue/fees.csv) of a regular client, 5.5 each, −22.6 is left (interval −27.4 to −17.8). The loss is 51 in each of the two contracts
  with thin books, ENJ and ROSE, and 10.3 to 18.4 in the other six ([table](results/contracts.csv)). In Bitcoin, tiny orders like the paper's keep
  0.79 before fees, orders of 10,000 dollars 0.69. For a gain, the fee would have to be below 0.4 a side; the lowest public one is 1.25.
- **Speed** does not make it pay. Half of the ten-second move is over after one second, and the price does not come back within an hour
  ([table](results/horizon.csv)). But even without any delay the taker in Bitcoin gains only 1.07.
- **Waiting.** By our rule for the first place in the queue, a maker who always quotes earned 0.63, and one who uses the imbalance 1.30 or 1.53 (not
  tested). Without the two rebates −0.37, 0.30 and 0.53 are left. A regular client gets no rebate but pays 2 per filled order, and so loses in every
  row. Further back these rules lose even with the rebates.
- **Capacity.** The authors call their reversal profits "likely not scalable" (p. 36).

## Who pays
**In the authors' view.** The loser is the maker who quotes without looking at the signal, on "a quick path to bankruptcy due to negative price drift"
(p. 20). The authors think of novices who are attracted by rebates (p. 22). The exchange earns from everybody (p. 36).

**In the data** the waiting order pays the taker, and both pay the exchange. Five seconds after a Bitcoin trade with an order from the middle of the
queue the taker is 0.87 ahead (*evidence*, by our fill rule). Both sides lose when this number lies between the maker's rebate and the taker's fee.
The gap between the two is what the exchange keeps:
- *the paper's fees*, a gap of 1 bp: the maker loses 0.37, the taker 0.63;
- *the best public tier* in December 2026, a gap of 1.25: they lose 0.87 and 0.38;
- *regular clients*, a gap of 7.5: they lose 2.87 and 4.63.

These are losses per *filled* order. With the paper's rebate an order *sent* loses only 0.21, because 44% are never filled. By our fill rules, **the
place in the queue decides first, and only then the signal**. The first order in the queue loses only 0.28 after a fill, less than the rebate, and
there the imbalance adds to the gain; in the middle it adds nothing. The authors' real orders agree. In a long queue with the imbalance on their side,
these orders lost 0.06 within a second if they were in the first tenth of the queue and 0.78 if they were in the last quarter, before the rebate; in
short queues the place mattered less (Table 1). On the same days [another rule](../imbalance-market-making) ranks the places in the same way; the gain
of the first place there may be luck.

**Why they accept it.**
- *Novices* think that the rebate is income. The authors say this without data.
- *Whoever has to trade anyway* pays [20% to 30%](../realized-spread-term) less if they wait first, according to our simulated orders. We do not know
  how many makers are in this position.
- *Hypotheses:* makers accept losses at the back of the queue in order to reach the first places, and an order gets there by waiting while the
  imbalance is against it (p. 25); the taker needs the trade now, or earns on another position.

**What changed.** Little changed, and so the loss stayed. *Luck* does not explain the taker's number, because it appeared again on another exchange.
We see no effect of the paper's *readers*: the fall on Bybit began before the paper. *Costs* fell only for large clients. *The loser* is still there,
but loses less on Bybit than in early 2023, perhaps because prices move less (*a hypothesis*): the move after a strong imbalance fell from 1.83 to
1.04 (eight contracts).
- *Taker's fees.* The best public tier paid 2.5 at the end of 2023, 1.8 from [August
  2024](https://announcements.bybit.com/en/article/updates-on-trading-fee-structure-new-pro-6-level-and-reduced-taker-fees-blt3feaedeb0f604f56/), 1.5
  from [August 2025](https://announcements.bybit.com/en/article/bybit-fee-structure-update-for-pro-and-market-maker-clients-blt06875b6d623e7581/) and
  1.25 from [December
  2026](https://announcements.bybit.com/en/article/new-fee-structure-rpi-phase-out-passive-liquidity-protection-plan--arta469efa4263c/). All of these
  fees exceed the gain per side.
- *Rebates.* The largest makers got 0.25 in Bitcoin from August 2025, later 0.40, and get
  [0.50](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) only since 7 December 2026 (announcements
  above). Between August 2025 and that day the paper's 0.5 was more generous than Bybit's rebate. The middle of the queue would need 0.87.
- *Speed.* The time for a message from an institution to the exchange and back fell from 30 to 5 milliseconds, as announced on [9 December
  2025](https://www.aap.com.au/aapreleases/cision20251209ae42250). The basic maker's loss did not jump (0.68, then 0.65).

## What Lean proves
**The mechanism.** [`ImbalanceMakerTaker.lean`](ImbalanceMakerTaker.lean) needs two facts about the next price change (section 6): the price passes an
order only after filling it, and it leaves the order behind when it moves in the order's favour.
1. `who_gets_the_moves`: an order that was sent brings the half-spread (half of the gap between best bid and best ask) plus the rebate, times the
   chance of a fill, minus all bad moves. The good moves go to the taker, who pays half of the spread and the fee.
2. `fills_are_bad_news`: if the price can move against the order at all, the average move is a loss when the order is filled, and it is no loss when
   the order is not filled.
3. `both_lose_iff`: maker and taker both lose exactly when the average move after the trade lies between the half-spread plus the rebate and the
   half-spread plus the fee.

The two facts are about the *next* change only. Seconds later they need not be true in real markets: the price may return to a missed order, or
recover after a fill.

**What went wrong.** [`ImbalanceMakerTakerOutcome.lean`](ImbalanceMakerTakerOutcome.lean) does not need these two facts: anything may decide who is
filled. The maker earns exactly when the rebate exceeds the average loss after a fill (`fills_decide`); what the missed orders were worth never
reaches the maker. Take our measured averages. With the paper's rebate, a test in which a coin decides about the fills shows a gain, but the orders
that the market fills lose, and only a rebate above 0.87 basis points would have helped (`the_choice_of_fills_ate_the_rebate`). *For a trader: a
backtest (a simulation on past data) that fills orders blindly can get the sign wrong, and a signal must improve the fills, not the misses.* The next
theorem compares two places in the queue. If a price that moved against two orders has filled both, a place further in front is worth exactly the
fills that only it gets, and none of these is bad (`worth_of_a_place`; this needs the first fact again, so it holds at the next price change and only
roughly later). At the measured moves both sides lose at all three fee levels above. The first in the queue gains per fill with the paper's rebate and
loses without it (`who_loses_at_which_fees`).

The data do not show that our middle place is a real one or that a position can be closed at the mid-price.

## Deviations and limits
- **What could overturn the result:** a real place near the front of long queues (ours is a rule, not a measurement), a rebate above the loss after a
  fill, or signals beyond the best quotes.
- **The later days come from another exchange.** Binance's files of quotes end on 30 March 2024. So the verdict *holds* mixes the effects of time and
  of the exchange. The tradable version leaves out trades for which the book was too thin, which makes it look better than it is.
- **Published t-values** are our calculation, as if round trips were independent. **Our taker** turns from long to short in one step, at a single
  quote; the paper's follows "the same inventory-balancing approach as the maker strategies" (p. 23) and may close first.
- **The reversal model** has 156 of the 173 signals and learns from all orders, not only those likely to be filled.
- **Known when the design was written:** the development days; the paper's week (12 February under all four fill rules before we chose the middle);
  later days in our studies of [order flow](../order-flow-imbalance) and [market making](../market-making); the authors' almost identical results of
  August 2024 (p. 10).
