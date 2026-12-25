# Is a waiting order filled just when the price turns against it?

DeLise (2024), [The Negative Drift of a Limit Order Fill](https://doi.org/10.48550/arXiv.2407.16527), arXiv working paper, version 1, July 2024. We
read [all of it](https://arxiv.org/pdf/2407.16527) and found no journal version. The paper links no code, and we found none by the author on the web
or on GitHub.

> **Summary.** The paper says that an order waiting in the book tends to be filled just when the price turns against it, and that this move takes away
> the half-spread (half the gap between the best bid and the best ask) that the order hoped to earn. The paper's data are not public, so we used
> crypto futures. There the move against the order is larger, 1.42 price steps in the second of the fill against 0.45 in the paper, and it did not
> shrink over the years. Part of it comes from our rule for fills, but even the first in the queue loses. This way of trading does not pay: whoever
> joins the end of the queue loses 1.95 hundredths of 1% per filled order before fees and 4.07 after. The payer is whoever waits in the book. Whoever
> is in a hurry gains from the move, but hands the gain to the exchange in fees.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2023-11-21 to 2023-11-30 | 2023-06 to 2026-12 |
| **Move against a waiting order in the second of its fill**, price steps | 0.45 | 1.42 (14.4)\* |
| The same move from the paper's formula and the measured chances, price steps | 0.48 | 0.81 (63.5)\* |
| The same move for the first order in the queue, price steps |  | 1.14 (10.2)\* |
| What the first in the queue keeps per fill beyond the last, after a second, price steps |  | 0.39 (10.2)\* |
| Profit of the paper's maker at the end of the queue, basis points per fill |  | −1.95 (−17.7)\* |
| … the same after trading costs |  | −4.07 (−29.4)\* |
| Change per year of the move against the order, % of the average |  | 13.0 (2.4)\* |

\* the 95% interval excludes “no effect”.

- Size against the published number: 315% (95% interval 263% to 366%). Another market or period is used, so a difference may come from the market and not from time.

![Move against a waiting order in the second of its fill over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `6cc00ca` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

A *limit order* waits at the best price and hopes to earn half of the spread, the gap between best bid and best ask. Many models let a coin decide
whether it is filled. DeLise objects: if the spread is one price step and the price falls, a waiting buy order is filled for certain (p. 9); if the
price does not fall, the order is filled only when its turn in the queue comes. So a fill comes with a move against the order, the *negative drift*.
In a simulator of 10-year Treasury futures, 99% of the seconds with such a move brought a fill, but only 1.8% of the others. The price moved 0.45
steps against the orders on average (Tables 1 and 2, p. 20), nearly the half step they hoped to earn. On another day, tests with *blind* fills, which
do not look at the price move, showed a profit, and the simulator showed a loss (Figure 7).

## Reproduction

**We cannot recompute the paper's own number, because its orders are not public.** We run its market maker on crypto futures of Bybit. The maker keeps
one order at the best bid and one at the best ask, and after a fill only the one that brings the position back to zero. This section is about the ten
days, January to June 2023, on which the code was written. The spread was mostly one step, as in the paper. *Wide steps* are the four contracts with
the largest price step relative to the price on each day, *narrow steps* the other four.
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
*The last row is our main effect; the paper's 0.42 covers the 100 events after a fill (p. 16).*

- **The mechanism is there, and larger.** The formula gives 0.76 steps against 0.48: moves against the order are more frequent, other fills rarer.
  When we put in the average size of the moves, which is often more than one step, the formula comes close to what we see where steps are wide.
- **We assume that a passing price fills the order; we did not find it in the data.** All our rules do this, except the two blind ones in the next
  section.

## After the sample

**On average waiting orders still lose, wherever they stand in the queue and whichever rule fills them.** The verdict *present* says little: because
we fill every order that the price passes, a drift above zero is nearly built in. The drift is 1.42 steps in the four contracts with the widest steps
of each day, on 86 days from June 2023 to December 2026 (interval 1.18 to 1.65). These results could have come out otherwise:

- **Even the first in the queue loses.** Every market order at this price fills it, which is the best case for the maker. The price still moves 1.14
  steps against it within a second (interval 0.88 to 1.41); the fill had earned 0.46.
- **Even fills without an adverse move are followed by one.** If the price did not move against the order in the tenth of a second of the fill, it
  still moves against it in the rest of the second, on average by 0.17 steps at the front and 0.32 at the end ([table](results/after_fill.csv), not
  tested). In the paper's model the average would be zero.
- **A good place in the queue is not enough.** The first keeps 0.39 steps more per fill than the last (interval 0.30 to 0.48), but both lose.
- **The price does not come back.** The move against the last in the queue is 1.46 steps after a second and 1.64 after a minute.

The table shows the same maker on the same days, with seven answers to the question of when an order is filled:
<!-- table rules: An order is filled, Filled % (paper), Filled %, Drift (steps), Profit per fill (bp), t, After fees (bp) -->
| An order is filled | Filled % (paper) | Filled % | Drift (steps) | Profit per fill (bp) | t | After fees (bp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Every market order fills it (technique 1) | 85 | 31.3 | 1.36 | −1.00 | −3.97 | −3.16 |
| First market order after a random time (technique 2) | 30 | 12.1 | 1.40 | −1.32 | −5.00 | −3.86 |
| Adverse moves and a coin (technique 3) | 65 | 42.8 | 1.35 | −1.67 | −15.7 | −3.78 |
| Estimated place in the queue | 60 | 41.6 | 1.42 | −1.82 | −17.4 | −3.93 |
| First in the queue |  | 49.2 | 1.14 | −1.07 | −4.38 | −3.16 |
| Last in the queue |  | 40.8 | 1.46 | −1.95 | −17.7 | −4.07 |
| Only when the price passes |  | 39.8 | 1.51 | −2.13 | −16.3 | −4.26 |
<!-- /table -->
*Wide steps; bp: hundredths of a percent. The random time (our reading of a short text) and the coin are fitted to the same day. "After fees" includes
the cost of closing what is left every half-hour.*

- **A blind test is too favourable.** In the paper it shows a false profit. Here it shows a loss too, though on the development days it broke even
  (0.00 and −0.11 in the first two rows, [before the
  opening](https://github.com/SamoraDC/AlphaOnTrial/blob/6cc00caf4bd22a650326d5d988e911459d0542ba/papers/negative-drift/results/rules.csv)). A test
  that lets every market order fill the quote still hides 0.8 to 1.1 bp per fill, compared with the estimated place, the last place and the fill only
  when the price passes. The paper's own rule, adverse moves and a coin, differs by only 0.15 from the rule with the estimated place. **For a
  backtest: use that rule or a place in the queue.**
- **Does it grow? In steps yes; in money, for the last in the queue, no.** The drift rises by 13% of its average per year (t = 2.4). That is easy to
  misread: the steps became smaller (5.4 bp on average in 2023, 1.4 to 2.5 since), so a move of the same size now has more steps. The last in the
  queue lost 2.38, 2.14, 1.63, 1.63, 1.89, 2.02, 1.94 and 2.33 bp in the eight half-years ([table](results/calendar.csv)): no visible trend (not
  tested), and no break when the article appeared in July 2024.
- **The paper's picture fits less well now.** With wide steps, 75% of the seconds with a move against the order brought a fill, down from 95% on the
  development days ([table](results/model.csv)). The reason is probably that spreads are wider: in ROSE the spread is one step only 39% of the time.
  In Bitcoin and Ether a move spans dozens of steps, so basis points are the better measure there ([table](results/contracts.csv)).

## Can it be traded?

**No, and the reason is the size of the loss, not a lack of data.** At the end of the queue, a newcomer's place, the maker loses 1.95 bp per fill
before any fee (interval 1.69 to 2.21) and 4.07 after the [fees](../../catalogue/fees.csv) of a regular client. Only 41% of these orders are filled,
so the loss per order sent is about 0.8 before fees.

- **Which rebate would save the maker?** With the cost of closing included, the last in the queue needed a rebate (a payment from the exchange) of
  0.93 (Bitcoin) to 4.12 bp (ROSE) per fill in 2026. The first needed 0.18 in XRP (none in 2023 and 2024), 0.20 in Bitcoin, 0.35 in Ether and 0.40 in
  Dogecoin, but 0.64 to 3.30 in the other four ([table](results/fees_by_year.csv)). In December 2026 Bybit [pays its largest
  makers](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) 0.50 in the most traded contracts and 0.60
  in other coins. So at most somebody who is always first in those four contracts, and gets the highest rebate, could earn money with this. Public
  data do not show the places in the queue.
- **Following the move.** Trading in the direction of the move that filled a waiting order, 0.1 second late, brings 0.20 bp in a second at mid-prices.
  Going through the book on the way in and out costs 11.0, and after regular fees the loss is 21.9 ([table](results/delay.csv)).

## Who pays

**In the authors' view.** The maker pays: the drift is a penalty about as large as the half step that a trader in a hurry pays (p. 16). The paper does
not say who gains.

**In the data** the owner of the waiting order pays, most of all the one who is last in the queue. There the fill earns 0.38 steps, and within a
second the price moves 1.46 against the order. The market order that hit it gains the difference and pays 5.5 bp in fees, more than the 1.95 that the
owner lost. The exchange earns. *Evidence, under our fill rules.* Real orders agree: other authors traded Binance's Bitcoin future, and five seconds
after their fills the price stood [0.8 bp against](../imbalance-maker-taker) them.

**Why they accept it.**
- *They must trade anyway.* Waiting first is [20% to 30% cheaper](../realized-spread-term) than hurrying for a trader without a view, by our
  simulated orders, although the filled order loses. *That most must trade is a hypothesis.*
- *They stand in front or get a rebate*, and lose less. *Who has either is not public.*
- *They believe a backtest that is too favourable.* A test in which every market order fills the quote hides half of the loss. *That this draws
  newcomers is a hypothesis.*

**What changed.** Nothing faded: the losers did not leave, and readers of the paper did not end the effect. We cannot say why our drift is larger than
the paper's (market, years, simulator or luck). Some changes have a date:
- *Finer price steps* ([our books](../predictable-horizon)): in ENJ they came in November 2023, in ETC in the weeks after. The first place in ENJ
  could pay a fee of 1.55 bp in 2023 and needed a rebate of 1.49 in 2024. On average over the contracts with wide steps, the result of the first went
  from about zero in 2023 to −1.78 in late 2026 (not tested). *That a finer step pays the first in the queue less for the same risk is a hypothesis.*
  The last in the queue lost in every half-year.
- *Fees* of a regular client rose from 1 bp per filled waiting order (March 2023) to 2 (by August).
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced that a message from an institution now needs
  5 milliseconds for the way there and back, down from 30. The last in the queue lost 2.02 in the half-year before and 1.94 in the one after: no jump.

## What Lean proves

**The mechanism.** [`NegativeDrift.lean`](NegativeDrift.lean) describes one waiting order. A move against it, of any size, always fills it; any other
move fills it with a fixed chance *R*. Such markets can exist (`ofCoin`).
1. *The paper's equation 3* (`equation_three`), for moves of one step: the average move at a fill goes against the order whenever both directions are
   equally likely and *R* < 1.
2. *A test with blind fills is too good* (`blind_test_is_too_good`). Without a trend it shows the whole half-spread, less the fee, as profit; *R* and
   the adverse moves decide how much of this is false.
3. *Gain or loss* (`maker_earns_iff`), again without a trend. The order earns exactly when *R* exceeds a threshold that grows with the losses; with a
   fee as large as the half-spread, no place helps. In the paper's market the threshold is 1.7% per second (`one_step_threshold`) and *R* was 1.8%, so
   the order was almost exactly at the threshold. On our later days the same formula requires more than 10%, and *R* was 3.3%.

Real markets break two hypotheses. First, a move against the order does not always fill it (75% above), which helps the maker. Second, market orders
are not independent of the next move, which hurts the maker; so even the "blind" tests above lose.

**What went wrong.** The paper names a way out: "an informed trader will be able to move or remove their limit orders in time" (p. 26).
[`NegativeDriftOutcome.lean`](NegativeDriftOutcome.lean) says how good the maker's forecast must be, for any forecast and any distribution of gains.
It pays exactly when the bad fills that remain, those with a move against the order, lose less than the other fills bring (`forecast_pays_iff`). The
maker must avoid at least a certain part of the loss in bad fills, and this lower bound rises with the share of bad fills
(`what_a_forecast_must_avoid`). We measured 70% bad fills for the first in the queue and 92% for the last. So the first must avoid more than 56% of
their loss, the last more than 92%, one second after the fill and before fees (`how_good_the_forecast_must_be`). *For a trader: at the end of the
queue only a nearly perfect forecast helps.* The paper's forecasts have a correlation of 15% to 25% with the next move (p. 26), and on our days
[reading the two best queues](../imbalance-market-making) was not enough to save the last in the queue.

Our tables do not show that two hypotheses of the theorem hold: that the other fills together do not lose, and that those the maker keeps bring at
most one price step each. On some days one or the other fails (we looked at the saved books; no table shows this), and then a weaker forecast may be
enough. The theorem also leaves out that an order withdrawn and sent again loses its place.

## Deviations and limits

- **What could overturn the result:** an old place near the front, a forecast as good as the proof asks for, a delay below 0.1 second, or a high
  rebate.
- **The data do not show the place in the queue.** The main effect estimates it, as the paper's simulator does (p. 14).
- **Our maker** acts 0.1 second late, in separate half-hours. Nobody reacts to these orders. A fill ignores their size of 10,000 dollars, which in
  small contracts is often more than [everything that waits](../imbalance-market-making) at the best price.
- **The tables by half-year and by year** contain no tests, their 2023 includes the development days, and the four contracts with wide steps change
  from day to day.
- **Known before the design:** the development days, also in our designs on [realized spreads](../realized-spread-term) and [queue
  imbalance](../imbalance-market-making); losses of simple quotes on [Binance's spot market](../market-making); and, for real orders, worse returns
  when a fill is likelier (Albers and others, [2025](https://arxiv.org/abs/2502.18625), abstract).
