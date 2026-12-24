# Can a market maker earn by reading the queues, or only by standing first in them?

Cartea, Donnelly and Jaimungal (2018), [Enhancing trading strategies with order book signals](https://doi.org/10.1080/1350486X.2018.1434009), *Applied Mathematical Finance*
25(1), 1–35. We read the [accepted manuscript](https://ora.ox.ac.uk/objects/uuid:006addde-3a03-4d75-89c1-04b59026e1c0) (its tables and pages); a [working paper](https://doi.org/10.2139/ssrn.2668277)
was public in 2015. No code by the authors was found, also not in the [notebooks of their book](https://sebastian.statistics.utoronto.ca/books/algo-and-hf-trading/code/).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2014-07 to 2014-12 |
| **What the imbalance adds to the best quoting rule, when every market order fills the quote**, Sharpe ratio a year | 13.0 (3.4)\* |
| The same rule with the paper's cautious fills, Sharpe ratio a year | 3.49 (2.9)\* |
| Loss of the maker who always quotes on both sides, minus the Sharpe ratio a year | 10.1 (21.1)\* |
| Loss of the first order in a queue that is the short one, ten seconds after its fill, basis points per fill |  |
| Profit of the rule at the end of real queues, 0.1 s late, basis points per fill |  |
| Change per year of what the imbalance adds, % of the average |  |

\* the 95% interval excludes “no effect”.

![What the imbalance adds to the best quoting rule, when every market order fills the quote over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A *market maker* waits with a buy order at the best bid and a sell order at the best ask and hopes to earn the *spread* between them. His enemy is *adverse selection*: orders are
filled just when the price is about to pass them. The authors watch the *imbalance*, the size waiting at the best bid minus that at the best ask, over their sum. When most waits
at the bid, the next market order is more often a purchase, and the price rises more after it. They put five levels of the imbalance and two of the spread into a model, solve for
the best rule (quote bid, ask, both or neither, given the units held) and run it in sessions of half an hour on eleven Nasdaq stocks, July to December 2014. On average, at the
strongest penalty for holding units, the annual Sharpe ratio (mean profit over its standard deviation) is 19.8 with the imbalance and 6.8 without it; always quoting gives −10.1
(Tables 5, 3 and 2). There every market order fills the quote. With cautious chances of a fill 3.5 is left (Table 7). Fees and delay are not in the paper.

## Reproduction

Nasdaq sells the messages of 2014, so the numbers cannot be recomputed. We rebuilt the model and ran it on crypto futures of Bybit: ten development days of 2023 (the rules need the
first four), averages over the four contracts a day with the widest price step. The last three rows look 0.01 s ahead in the paper (Table B.10), 0.1 s here.

<!-- table paper -->
| Average | Paper, Intel | Paper, 11 stocks | Development |
| --- | ---: | ---: | ---: |
| Sharpe ratio, always quoting | −12.0 | −10.1 | 16.4 |
| … best rule without the imbalance | −9.42 | 6.77 | 33.4 |
| … best rule with five imbalance states | 24.4 | 19.8 | 51.0 |
| … the same with cautious fills | 2.40 | 3.49 | 1.46 |
| What the imbalance adds, all sessions of a contract in one ratio | 33.9 | 13.0 | 11.6 |
| Market orders that take the whole queue, imbalance against them % | 5.00 | 13.4 | 1.92 |
| … imbalance with them % | 32.0 | 54.9 | 38.8 |
| Price change after a market order, imbalance against it, steps | 0.044 |  | 0.14 |
| Price change after a market order, imbalance neutral, steps | 0.21 |  | 0.29 |
| Price change after a market order, imbalance with it, steps | 0.46 |  | 0.79 |
<!-- /table -->

- **The mechanism is there.** Orders that come with the imbalance move the price more and more often take the whole queue. With certain fills the imbalance adds 17.6 to the
  Sharpe ratio, on average over single days. All sessions of a contract in one ratio, the paper's way, give 11.6, because the difference between good and bad days then counts
  as risk too; the published average is 13.0. Cautious fills cost most of it, as in the paper.
- **Always quoting did not lose here.** It earned in XRP and ENJ and lost in ETC and ROSE. In XRP most market orders are tiny beside the queue and do not move the price, so a
  maker whom every order fills earns.
- **The solver** gives the pattern of Figure 6 with the parameters of Appendix C.1: a maker without units sells in a sell-heavy book and not in a buy-heavy one.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** Senders of market orders pay the spread to trade at once. Whoever quotes without looking pays them back: he is "driven out of business due to the
strategy's exposure to severe adverse selection costs" (p. 6). The authors do not say who fills the maker when the imbalance is on his side, nor why.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`ImbalanceMarketMaking.lean`](ImbalanceMarketMaking.lean) has three theorems.
1. *The best rule* (`no_rule_earns_more`, the paper's Theorem 3 in steps of time). In a book with finitely many states that decide the chances of the next orders and price moves,
   equation (12) gives the best expected value, and no way of quoting beats it, even with a full memory. The rule is as good as its picture of the market and of who gets filled.
2. *Who is filled decides the profit* (`fills_choose_the_moves`). If a coin decides, the profit per fill is the same as with certain fills. Table 7 throws such a coin within a state,
   but its chance is highest in the states with the imbalance against the order (Table 6), and the last order in a queue is filled when all of the queue is gone. If fills are
   likelier before larger moves against the order, the profit per fill is lower, by the covariance of fill and move over the chance of a fill.
3. *Gain or loss* (`quoting_gains_iff`). A session gains exactly when the half-spread earned per fill exceeds what the price took back, plus the fee, plus the share of the
   closing cost: the columns of `results/fills.csv`.

Not proved: that the book is such a chain, that its chances last for sixty days, or that the last in the queue meets the larger moves. That file measures the last point.

## Deviations and limits

- **Another market and clock.** Crypto trades day and night, 48 sessions a day. Sharpe ratios are averages of single days on the paper's scale of 11 sessions on 252 days (our
  reading: it prints no factor). A rule that never trades gets zero. Published t-values are ours: the average of the stocks over its error across them.
- **Contracts.** The paper chose stocks with a wide price step; each day we take the four of eight with the widest step against the price. Its own test, a spread of one step,
  would let in Bitcoin, whose step is below 0.1 basis points. The other four are in `results/contracts.csv`.
- **An older model.** The paper forecasts each half-hour from the one before. We count on the four sampled days before, 15 to 60 days old, or those with the same price step.
- **Steps of 0.1 s.** At most one unit is filled per side and step. The paper looks 0.01 s ahead and says that up to 0.1 s changes nothing (p. 9).
- **Our queues.** The paper has no delay and no queue. Ours: decisions arrive 0.1 s late, and an order starts at the end again whenever the best price moves. We see sizes but no
  places, so `results/fills.csv` has four answers. The rule still counts on certain fills, as in Table 7; one solved for the end of the queue could do better.
- **The penalty** is the paper's strongest and its best, 0.00001, read as dollars a second at a step of one cent; the paper names no unit.
- **Small guests.** Nobody reacts to us, and a fill ignores our size of 10,000 dollars, usually more than all that waits at the best price of ROSE.
- **What could overturn the result:** old places kept deep in the book, as the authors suggest (p. 15), a delay under 0.1 s, or a maker rebate.
- **Known when the design was written:** the development days, where the place in the queue decided the sign; our studies of [order flow](../order-flow-imbalance) and [market
  making](../market-making), which show later data; and that live makers on Binance lost (Albers and others, [2025](https://arxiv.org/abs/2502.18625)). The effects without a
  published number were chosen after a look at the development days; the last place in the queue because a newcomer can count on it.
