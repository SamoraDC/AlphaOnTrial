# If the order book tells the next price, why do takers and makers both lose?

Albers, Cucuringu, Howison and Shestopaloff (2025), [The Market Maker's Dilemma: Navigating the Fill Probability vs. Post-Fill Returns
Trade-Off](https://doi.org/10.48550/arXiv.2502.18625), working paper. We read [version 2](https://arxiv.org/pdf/2502.18625v2) of 23 November 2025 (its tables and pages);
version 1 is of February 2025. We found no journal version (Crossref) and no code (the article, GitHub, a web search).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 2024-02-12 to 2024-02-19 | 2024-02 to 2024-02 |
| **Loss of the imbalance taker after the paper's fees**, basis points per round trip | 1.96 (124.7)\* | 1.91 (131.2)\* |
| Gain of the imbalance taker before fees, basis points per round trip | 1.04 (65.9)\* | 1.09 (75.0)\* |
| Loss of the maker who always quotes, after the paper's rebate, basis points per round trip | 0.43 (18.3)\* | 0.48 (17.8)\* |
| Gain of the maker who waits for a reversal, after the paper's rebate, basis points per round trip | 0.71 (1.8) | −0.78 (−2.7) |
| Gain of the imbalance taker 0.1 s late, eight contracts, at mid-prices, basis points per round trip |  |  |
| Change per year of that gain, % of the average |  |  |

\* the 95% interval excludes “no effect”.

![Loss of the imbalance taker after the paper's fees over time](results/effect.svg)

Data: 176 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim
The *imbalance* compares the two best queues of an order book: +1 when all size waits to buy, −1 when all waits to sell. It foretells the next price change. The authors sent 232,897 small orders of
their own to the Bitcoin future of Binance, 12 to 19 February 2024, and ran simple rules on them for 79 hours (Table 2, with the best fees of that time: 1.5 basis points for a *taker*, who trades at
once, and a rebate of 0.5 for a *maker*, whose order waits):
- **The taker** buys when the imbalance is above 0.5, sells below −0.5 and holds one unit at most. He earns about 1 basis point (0.01%) per round trip, pays 3 and loses 1.96.
- **The basic maker** quotes on both sides, or only to close the unit he holds, and loses 0.43. Makers who follow the imbalance lose 0.47 and 0.49. This is the *dilemma*: an order in the queue is
  filled when the price turns against it and left behind when the price runs its way.
- **The way out** would be quotes against the imbalance when a model of 173 signals expects a *reversal*. That earned 0.71 to 1.21 at the three highest of 15 thresholds (Table 4).

## Reproduction
The quotes and trades of that week are free, the authors' own orders are not. We replayed all eight days from Binance's archive.
<!-- table taker: The taker looks and trades, Paper, Our week, After the paper's fees, Lowest 79 hours, Highest 79 hours, Trades a day (ours) -->
| The taker looks and trades | Paper | Our week | After the paper's fees | Lowest 79 hours | Highest 79 hours | Trades a day (ours) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ten times a second, at once | 1.04 | 1.10 | −1.90 | 1.06 | 1.12 | 16,960 |
| … 0.1 s later |  | 0.81 | −2.19 | 0.77 | 0.87 | 16,960 |
| … 0.5 s later |  | 0.47 | −2.53 | 0.39 | 0.60 | 16,960 |
| every 2 s, at once |  | 1.08 | −1.92 | 1.03 | 1.12 | 6,549 |
| every 10 s, at once |  | 1.02 | −1.98 | 0.96 | 1.09 | 2,001 |
| at every quote, at once |  | 0.33 | −2.67 | 0.32 | 0.36 | 61,773 |
<!-- /table -->
- **The taker is matched**: 1.09 before fees against 1.04, and a loss of 1.91 against 1.96, averages over blocks of eight hours. The paper does not date its 79 hours; any such window gives much the
  same. The loss alone says little, since 3 of it are fees; the gain is the test.
- **How often he looks** the paper does not say. It has 5,750 trades a day. Who looks every two seconds has 6,549 and earns the same as with ten looks a second, 1.08. Only who reads every quote
  earns less, 0.33: he follows every flicker. **Delay matters**: 0.1 second takes a quarter of the gain, 0.5 more than half; the paper ignores it (footnote 14).

Our data show no places in the queue, so every maker has four rules for his fills: first in the queue, a *middle* estimate (cancelled orders leave evenly from before and behind him), the end of the
queue, and only when the price passes him. The round trips include two rebates of 0.5.
<!-- table makers -->
| Maker | Paper | Filled: front | Filled: middle | Filled: back | Filled: through |
| --- | ---: | ---: | ---: | ---: | ---: |
| Orders that are filled, % | 54.6 | 89.6 | 60.1 | 58.1 | 50.4 |
| Price five seconds after a fill, bp | −0.80 | −0.12 | −0.71 | −0.75 | −0.92 |
| … after an order that was not filled |  | 0.96 | 0.96 | 0.96 | 0.96 |
| … after a fill on the days the model has not seen | −0.74 | −0.10 | −0.67 | −0.71 | −0.89 |
| … if it expects a reversal | −0.62 | −0.40 | −0.57 | −0.58 | −0.74 |
| Always quotes, bp per round trip | −0.43 | 0.89 | −0.49 | −0.60 | −0.96 |
| Follows the imbalance | −0.47 | 1.78 | −0.55 | −0.74 | −1.14 |
| … and cancels when it turns | −0.49 | 1.82 | −0.55 | −0.64 | −0.97 |
| Waits for a reversal | 0.71 | −0.24 | −0.68 | −0.69 | −1.10 |
| … with orders 0.1 s late |  | −0.074 | −0.74 | −0.76 | −1.27 |
<!-- /table -->
- **The makers are matched** under the middle rule: the basic one loses 0.48 on average over the blocks, against 0.43. He would earn if he were always first. He makes 15,612 round trips a day. The
  paper has 3,835 in Table 2 but 7,690 in Table 4; it sent 33,271 orders a day, ours, who need no time for a new one, 161,811. Orders that were not filled would have earned 0.96: the dilemma is
  there.
- **The reversal is not matched.** Our model, fitted on the first four days and tried on the last four, picks slightly better orders than all of these days, −0.57 against −0.67 after five seconds;
  the paper has −0.62 against −0.74 (Table 3). But its round trips lose 0.78 (95% interval −2.04 to 0.48). The paper's 0.71 is not clear either: 327 a day with a standard deviation of 13.69 over 3.5
  days give a t of 1.8 against zero. Its p-value of 0.016 compares with the basic maker.

## After the sample
TODO after opening

## Can it be traded?
TODO after opening

## Who pays
**In the authors' view.** The maker who quotes without looking. It is "a quick path to bankruptcy due to negative price drift" (p. 20), taken by newcomers whom the rebates seduce (p. 22). The taker
who hits him loses too, to "the persistent wealth extraction via exchange fees" (p. 36). TODO after opening: in the data, why they accept it, what changed.

## What Lean proves
[`ImbalanceMakerTaker.lean`](ImbalanceMakerTaker.lean) takes two facts from section 6: the price passes an order only after filling it, and leaves it behind when it runs the other way.
1. *Who gets the moves* (`who_gets_the_moves`). The expected profit of an order sent is the half-spread plus the rebate, times the chance of a fill, less all bad moves. Good moves do not appear in
   it: a signal that finds more of them is worth nothing to the maker. The taker gets them and pays.
2. *A fill is bad news* (`fills_are_bad_news`). If the price can move against the order at all, the average move after a fill is a loss, and after a missed order it is none.
3. *When both lose* (`both_lose_iff`). Maker and taker of a trade together lose the fee less the rebate. Both lose exactly when the average move after the trade lies between the half-spread plus the
   rebate and the half-spread plus the fee. With the paper's fees the gap is 1 basis point.

Not proved: that the two facts hold beyond the next price change, that the average move lies in the gap (the tables measure it), and anything about a maker who can foresee reversals.

## Deviations and limits
- **The later days come from another exchange.** Binance's files of quotes end on 30 March 2024, so later days are the shared days of Bybit. Only 13 February 2024 is on both (`results/same_day.csv`,
  complete after the opening): a verdict such as *decayed* or *holds* mixes time and exchange. Published numbers are compared for Bitcoin; the version that can be traded runs on eight perpetuals.
  Their price steps run from 0.06 to 12 basis points, so the coarsest, ENJ, weighs most in the average gain; `results/calendar.csv` shows both groups.
- **Published t-values** are ours, as if round trips were independent. **Our taker** closes and opens the opposite unit at the same quote; the paper does not say how its taker turns.
- **The reversal model** has 156 signals, not 173: without the cost of an order of 500,000 dollars and the time between trades. It learns from all orders, not only those likely to be filled, and
  lets the paper's share of them through, 2.65%. On Bybit it is fitted once, on the ten development days.
- **What could overturn the result:** a real place near the front of long queues, a rebate above the drift after a fill, or signals that the best quotes do not show.
- **Known when the design was written:** the development days and the paper's week (12 February under all four rules before we named the middle one); our studies of [order
  flow](../order-flow-imbalance) and [market making](../market-making), with later days; the authors' run of August 2024 with "essentially identical" results (p. 10). The shared days between were
  not read. The taker who looks every 2 or 10 seconds was added after seeing 12 February.
