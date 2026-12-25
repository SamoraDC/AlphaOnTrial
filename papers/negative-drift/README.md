# Is a waiting order filled just when the price turns against it?

DeLise (2024), [The Negative Drift of a Limit Order Fill](https://doi.org/10.48550/arXiv.2407.16527), arXiv working paper, version 1, July 2024. We read
[all of it](https://arxiv.org/pdf/2407.16527); no journal version was found. It links no code, and we found none by the author on the web or on GitHub.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2023-11-21 to 2023-11-30 |
| **Move against a waiting order in the second of its fill**, price steps | 0.45 |
| The same move from the paper's formula and the measured chances, price steps | 0.48 |
| The same move for the first order in the queue, price steps |  |
| What the first in the queue keeps per fill beyond the last, after a second, price steps |  |
| Profit of the paper's maker at the end of the queue, basis points per fill |  |
| Change per year of the move against the order, % of the average |  |

\* the 95% interval excludes “no effect”.

![Move against a waiting order in the second of its fill over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A *limit order* waits at the best price and hopes to earn half of the spread, the gap between the best bid and the best ask. Many models fill it by the throw of a coin, whatever the
price does. DeLise objects: if the spread is one price step and the price falls, the best bid becomes the best ask, and a waiting buy order is filled for certain (p. 9); if not, only
when its turn in the queue comes. So a fill comes with a move against the order, the *negative drift*. In a simulator, on 10-year Treasury futures, 99% of the seconds with such a move
brought a fill and 1.8% of the others; the price moved 0.45 steps against the orders on average (Tables 1 and 2, p. 20), nearly the half step they hoped to earn. A third were never
filled (p. 16). On another day, tests with blind fills made a profit that the simulator did not (Figure 7, p. 25).

## Reproduction

The simulated orders are not public. We run the same naive maker on crypto futures of Bybit: one order at the best bid, one at the best ask, after a fill only the order that brings him
back to zero. The code was written on ten days of January to June 2023. The spread is one step nearly all the time, as in the paper, but a move of Bitcoin spans many steps. *Wide
steps* are the four contracts a day with the largest price step against the price, *narrow steps* the other four.
<!-- table model: Average, Paper, Development: wide steps, Development: narrow steps -->
| Average | Paper | Development: wide steps | Development: narrow steps |
| --- | ---: | ---: | ---: |
| Price against the order, chance per second | 0.017 | 0.046 | 0.083 |
| Fill in a second without such a move (R) | 0.018 | 0.012 | 0.033 |
| Fill in a second with such a move, % | 99.0 | 95.2 | 99.6 |
| Loss from the formula, price steps | 0.48 | 0.76 | 0.72 |
| … with moves of their average size |  | 0.99 | 7.87 |
| Loss seen in the seconds with a fill, price steps | 0.45 | 0.96 | 6.60 |
| Loss in the second from the last book before the fill, price steps | 0.42 | 1.03 | 9.05 |
<!-- /table -->
*The last row, the main effect, begins with the last book before the fill; the paper's 0.42 covers the 100 events after the fill (0.0065 points, p. 16). The row above is cut by the clock, as Table 1.*

- **The mechanism is there, and larger.** The formula gives 0.76 steps against 0.48 in the paper: moves against the order are more frequent, and other fills rarer (1.2% a second).
  A move is often more than one step (`results/contracts.csv`). With its average size the formula comes close to what we see where steps are wide.
- **Sure fills are assumed, not found.** Every rule here fills an order that the price passes (95%: not every fall of the mid-price does), so a drift above zero is nearly built in; its
  size is not. Orders filled without such a move are a free test: they lose 0.28 steps in the rest of the second (`results/after_fill.csv`), on average nothing in the paper's model.
- **The half step is no constant.** With the rates of the paper's second day, event by event (Tables 3 and 4), its own formula gives 0.75.
<!-- table rules: An order is filled, Filled % (paper), Filled %, Fills a day, Drift (steps), Profit per fill (bp), After fees (bp) -->
| An order is filled | Filled % (paper) | Filled % | Fills a day | Drift (steps) | Profit per fill (bp) | After fees (bp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Every market order fills it (technique 1) | 85 | 51.5 | 16,043 | 0.71 | 0.0040 | −1.76 |
| First market order after a random time (technique 2) | 30 | 21.2 | 2,416 | 0.75 | −0.11 | −2.15 |
| Adverse moves and a coin (technique 3) | 65 | 50.1 | 6,440 | 0.99 | −1.41 | −3.18 |
| Estimated place in the queue | 60 | 47.5 | 6,170 | 1.03 | −1.84 | −3.64 |
| First in the queue |  | 64.0 | 18,987 | 0.65 | −0.080 | −1.79 |
| Last in the queue |  | 44.8 | 5,728 | 1.17 | −2.38 | −4.19 |
| Only when the price passes |  | 43.7 | 5,486 | 1.24 | −2.67 | −4.48 |
<!-- /table -->
*Wide steps; bp: hundredths of a percent. The paper has no fees. The clock of technique 2 (our reading of a short text) and the coin of technique 3 are fitted to the same day.*

- **The rule for the fill decides the result, as the paper says, but none earns here.** Blind fills made a profit in the paper (Figure 7). Here the maker breaks even before fees if every
  market order fills him, and loses 1.8 bp per fill with an estimated place in the queue. The paper's own technique comes near that (1.4) but is still too kind.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** The maker pays: the drift is a penalty about as large as the half step that a trader in a hurry pays (p. 16). The paper does not say who gains. It considers
the objection that only naive traders lose, since "an informed trader will be able to move or remove their limit orders in time" (p. 26), and answers that forecasts are often wrong.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`NegativeDrift.lean`](NegativeDrift.lean) has one waiting order. A move against it, of any size, always fills it, any other move with a fixed chance *R*. Such markets exist (`ofCoin`).
1. *The paper's equation 3* (`equation_three`): with moves of one step, the average move at a fill. It goes against the order whenever both directions are equally likely and *R* < 1.
2. *A test with blind fills is too good* (`blind_test_is_too_good`). Without a trend it shows the whole half-spread; *R* and the chance and size of the adverse moves fix how much is false.
3. *Gain or loss* (`maker_earns_iff`), again without a trend. With a fee below the half-spread the order earns exactly when *R* exceeds a threshold that grows with the losses; with a fee as large as the
   half-spread, no place in the queue helps. In the paper's market, without a fee, that threshold is 1.7% a second (`one_step_threshold`) and its *R* was 1.8%: its maker is at the edge.

Not proved: that a price that passes fills every order, or that other fills ignore the next move. In our data they do not: the price goes on against them (see Reproduction).

## Deviations and limits

- **Another market** and other years: a difference is no decay. The widest steps are chosen from the sampled day before. A drift in steps also changes with the step (`results/calendar.csv`).
- **The place in the queue is not seen.** The main effect estimates it, as the paper does (p. 14): cancelled orders leave evenly around ours. The last place counts for the strategy.
- **Our maker** acts 0.1 second late, in half-hours without a position at the ends. Nobody reacts to him, and a fill ignores his size of 10,000 dollars, sometimes more than all that waits.
- **What could overturn the result:** an old place deep in the book, a forecast that withdraws orders in time, a delay below 0.1 second, or a rebate.
- **Known when the design was written:** the development days; the designs of our studies of [realized spreads](../realized-spread-term) and [queue imbalance](../imbalance-market-making)
  on them; that simple quotes lost on average on Binance's spot market from 2018 to 2026, before fees ([our study](../market-making)); and that real orders on Binance's Bitcoin future
  showed "a negative correlation between maker fill likelihood and post-fill returns" (Albers and others, [2025](https://arxiv.org/abs/2502.18625)). So a drift was expected.
