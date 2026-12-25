# If the order book tells the next price, why do takers and makers both lose?

Albers, Cucuringu, Howison and Shestopaloff (2025), [The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns
Trade-Off](https://doi.org/10.48550/arXiv.2502.18625), working paper, February 2025. We read [version 2](https://arxiv.org/pdf/2502.18625v2) of November
2025. We found no journal version and no code.

> **Summary.** The imbalance of the Bitcoin order book (is more volume waiting to buy or to sell?) is usually right about the next price and still
> loses money on both sides: whoever trades at the market earns 1.04 basis points (0.01%) a round trip and pays 3 in fees; whoever leaves an order
> waiting is filled when the price turns against it. We reproduced both losses (the first: 1.91 against 1.96), but not the paper's strategy that
> gained. From 2024 to 2026, on another exchange, the first loss was still 1.93; this "holds" is almost all fee, and the gain before it also stayed:
> 1.07. It cannot be traded: in eight contracts, 0.1 second late and at the usual fee, it loses 22.6 a round trip. The payer, by our estimate of the
> queues, is the order waiting in the middle or at the end, and the exchange charges both.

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
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall (95% interval 20.1 to never).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 0.15. The loss of half of it would show as a drop with probability 100%, and as *decayed* less often, since it must also stay above zero.

![Loss of the imbalance taker after the paper's fees over time](results/effect.svg)

Data: 1552 public files, addresses and hashes in `results/results.json`. The design was public in commit `6cc00ca` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim
**The headline number is a loss, mostly fees; the number to watch is the gain before them.** The *imbalance* compares the two best queues of an order
book: +1 when all size waits to buy, −1 when all waits to sell. The authors sent 232,897 small orders to Binance's Bitcoin future, 12 to 19 February
2024, and tested simple rules on 79 hours of that week (p. 22, Table 2). A *taker*, who trades at once, then paid at best 1.5 basis points (bp,
0.01%); a *maker*, whose order waits, got a rebate of 0.5.
- **The taker** buys when the imbalance is above 0.5 and sells below −0.5: 1.04 bp earned per round trip, 3 paid, 1.96 lost.
- **The basic maker** quotes on both sides, or only to close an open position, and loses 0.43; those who follow the imbalance lose no less. The
  *dilemma*: a waiting order is filled when the price turns against it and left behind when it runs its way.
- **The way out** would be quotes against the imbalance when a model of 173 signals expects a *reversal*; this earned 0.71 to 1.21 at the three
  highest of 15 thresholds (Table 4).

## Reproduction
**The taker and the makers are matched, the reversal is not.** We replayed that week's free quotes and trades, not the authors' orders.
- **The taker** ([table](results/taker.csv)): 1.09 before fees against 1.04 (1.06 to 1.12 in any 79 hours). Ours looks ten times a second and makes
  three times as many round trips (16,960 a day against 5,750). Looking every two seconds, our taker makes about as many as the paper's and gains 1.08;
  reacting to every single quote would bring only 0.33. A delay of 0.1 second, ignored in the paper (footnote 14), takes a quarter.
- **The makers.** Our data show no places in the queue, so there are four rules for a fill: first in the queue (the kindest), a *middle* estimate
  (cancelled orders leave evenly around it), its end, and only when the price passes. With the middle, named in the design, the basic maker loses
  0.48 (average over blocks) against 0.43, but trades [more often](results/counts.csv): 15,613 round trips a day against 3,835 (Table 2) or 7,690
  (Table 4).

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
*The paper's week. The last five rows include two rebates of 0.5.*
- **The reversal.** Our model, fitted on four days and tried on the other four, picks slightly better orders than average, as in the paper (Table 3),
  but its round trips lose 0.78 (95% interval −2.04 to 0.48). The paper's 0.71 is not clear either: t = 1.8 against zero by its Table 4.

## After the sample
***Holds* means that the taker still loses: 1.93 bp per round trip with the paper's fees, on 69 days of another exchange, Bybit.** The gain before
them holds too: 1.07 (interval 0.96 to 1.18), 98% of the sample's (88% to 108%). It was 1.14 until the paper came out, 1.03 since (not tested); the
loss of half could not have been missed.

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
*Bitcoin on Bybit, after the paper's week. Here all fills are added up; the table at the top averages days.*

- **The dilemma in two numbers.** Five seconds after a fill the price is 0.87 against the order; an order cancelled unfilled would have been 1.04
  ahead. All orders together are worth about nothing, −0.03: the prices are not against the maker, the choice of the fills is.
- **The basic maker** loses 0.78, after 0.48 in the paper's week. Much of that is probably the exchange: on the [one day
  compared](results/same_day.csv) the maker lost 0.49 on Binance and 0.73 on Bybit; the taker gained 1.08 and 1.06.
- **On Bybit itself both shrank** ([half-years](results/calendar.csv), not tested; the code was written on early 2023): the maker's loss from 1.22 in
  early 2023 to 0.67 in late 2026, the taker's gain from 1.44 to 0.92. The "change per year" of +6.7% (t = 1.1) covers eight contracts, 0.1 s late,
  after the paper's week. Their gain fell before that, from 2.58 to 0.91 in early 2024; no change is shown since.
- **The reversal is neither shown nor refuted.** Later it makes −0.30 (t = −0.2, interval −3.44 to 2.85), with the paper's 0.71 well inside. The test
  is weak: few orders pass, and our model, fitted once on ten days of 2023, chose worse fills than the average. "Nothing to follow" judges our copy.

## Can it be traded?
**No: the costs are many times the gain, and more data would not change that.**
- **Taking.** On eight contracts, 0.1 second late, the rule gains 1.07 at mid-prices. With 10,000 dollars through the book and two
  [fees](../../catalogue/fees.csv) of a regular client, 5.5 each, −22.6 is left (interval −27.4 to −17.8): 51 lost in each of two thin books, ENJ and
  ROSE, 10.3 to 18.4 in the other six ([table](results/contracts.csv)). In Bitcoin tiny orders like the paper's keep 0.79 before fees, 10,000 dollars
  0.69. That needs a fee below 0.4 a side; the lowest public one is 1.25.
- **Speed** does not save it. Half of the ten-second move is over after one second, and it does not come back within an hour
  ([table](results/horizon.csv)), but even at once the taker in Bitcoin gains only 1.07.
- **Waiting.** The first in the queue earned 0.63 always quoting, 1.30 and 1.53 with the imbalance (not tested). Without the two rebates −0.37, 0.30
  and 0.53 are left. A regular client pays 2 per filled order instead and loses in every row. Further back these rules lose even with the rebates.
- **Capacity.** The authors call their reversal profits "likely not scalable" (p. 36).

## Who pays
**In the authors' view.** The maker who quotes without looking, on "a quick path to bankruptcy due to negative price drift" (p. 20): novices seduced
by rebates (p. 22). The exchange earns from all (p. 36).

**In the data** the waiting order pays the taker, and both pay the exchange. Five seconds after a Bitcoin trade with an order from the middle of the
queue the taker is 0.87 ahead (*evidence*, by our fill rule). Both lose when that lies between rebate and taker's fee, a gap as wide as what the
exchange keeps:
- *the paper's fees*, a gap of 1 bp: the maker loses 0.37, the taker 0.63;
- *best public tier*, December 2026, 1.25: 0.87 and 0.38;
- *regular clients*, 7.5: 2.87 and 4.63.

That is per *filled* order; with the paper's rebate an order *sent* loses 0.21, for 44% are never filled. **First the place in the queue decides, then
the signal**, by our fill rules. The first loses only 0.28 after a fill, less than the rebate, and the imbalance adds to the gain; in the middle it
adds none. The authors' real orders agree: in a long queue with the imbalance on their side they lost 0.06 within a second in the first tenth and 0.78
in the last quarter, before the rebate; in short queues the place mattered less (Table 1). [Another rule](../imbalance-market-making) shows the same
order of places on the same days; the first one's gain there may be luck.

**Why they accept it.**
- *Novices* take the rebate for income, say the authors, without data.
- *Whoever has to trade anyway* pays [20% to 30%](../realized-spread-term) less by waiting first, by our simulated orders. How many do is unknown.
- *Hypotheses:* losses at the back buy the first places, which are earned by waiting while the imbalance is against the order (p. 25); the taker needs
  the trade now, or earns on another position.

**What changed.** Little, and so the loss stayed. *Luck* did not make the taker's number: it came again on another exchange. *Readers* cannot be seen:
the fall on Bybit began before the paper. *Costs* fell only for large clients. *The loser* is still there, but on Bybit loses less than in early 2023,
perhaps because prices move less (*a hypothesis*): the move after a strong imbalance fell from 1.83 to 1.04 (eight contracts).
- *Taker's fees.* The best public tier paid 2.5 at the end of 2023, 1.8 from [August
  2024](https://announcements.bybit.com/en/article/updates-on-trading-fee-structure-new-pro-6-level-and-reduced-taker-fees-blt3feaedeb0f604f56/), 1.5
  from [August 2025](https://announcements.bybit.com/en/article/bybit-fee-structure-update-for-pro-and-market-maker-clients-blt06875b6d623e7581/) and
  1.25 from [December
  2026](https://announcements.bybit.com/en/article/new-fee-structure-rpi-phase-out-passive-liquidity-protection-plan--arta469efa4263c/). All exceed
  the gain per side.
- *Rebates.* The largest makers got 0.25 in Bitcoin from August 2025, later 0.40, and get
  [0.50](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) only since 7 December 2026 (announcements
  above). From August 2025 to then the paper's 0.5 was kinder than Bybit's; the middle of the queue needs 0.87.
- *Speed.* Round trips for institutions fell from 30 to 5 milliseconds, announced on [9 December
  2025](https://www.aap.com.au/aapreleases/cision20251209ae42250). The basic maker's loss did not jump (0.68, then 0.65).

## What Lean proves
**The mechanism.** [`ImbalanceMakerTaker.lean`](ImbalanceMakerTaker.lean) needs two facts about the next price change (section 6): the price passes an
order only after filling it, and leaves it behind when it runs the other way.
1. `who_gets_the_moves`: an order sent brings the half-spread plus the rebate, times the chance of a fill, less all bad moves. The good moves go to
   the taker, who pays for them.
2. `fills_are_bad_news`: if the price can move against the order at all, the average move with a fill is a loss, and without one it is none.
3. `both_lose_iff`: maker and taker both lose exactly when the average move after the trade lies between the half-spread plus the rebate and the
   half-spread plus the fee.

The two facts speak of the *next* change. Seconds later markets break them: a missed order may fall back, a filled one recover.

**What went wrong.** [`ImbalanceMakerTakerOutcome.lean`](ImbalanceMakerTakerOutcome.lean) begins without these two facts: anything may decide who is
filled. The maker earns exactly when the rebate exceeds the average loss after a fill (`fills_decide`); what the missed orders were worth never
reaches the maker. With the measured averages a test that fills by a coin shows a gain, the orders that the market fills lose, and only a rebate above 0.87
would have helped (`the_choice_of_fills_ate_the_rebate`). *For a trader: a backtest that fills blindly can get the sign wrong, and a signal must
improve the fills, not the misses.* If a price that moved against two orders has filled both, a place further in front is worth exactly the fills that
only it gets, and none of these is bad (`worth_of_a_place`; this needs the first fact again, so it holds at the next price change and only roughly
later). At the measured moves both sides lose at all three fees above; the first in the queue gains per fill with the paper's rebate and loses without
it (`who_loses_at_which_fees`).

The data do not show that our middle place is a real one or that a position can be closed at the mid-price.

## Deviations and limits
- **What could overturn the result:** a real place near the front of long queues (ours is a rule, no measurement), a rebate above the loss after a
  fill, or signals beyond the best quotes.
- **The later days come from another exchange.** Binance's files of quotes end on 30 March 2024. *Holds* mixes time and exchange. The tradable version
  leaves out trades for which the book was too thin, which flatters it.
- **Published t-values** are ours, as if round trips were independent. **Our taker** turns from long to short at one quote; the paper's follows "the
  same inventory-balancing approach as the maker strategies" (p. 23) and may close first.
- **The reversal model** has 156 of the 173 signals and learns from all orders, not only those likely to be filled.
- **Known when the design was written:** the development days; the paper's week (12 February under all four fill rules before we chose the middle);
  later days in our studies of [order flow](../order-flow-imbalance) and [market making](../market-making); the authors' equal results of August 2024
  (p. 10).
