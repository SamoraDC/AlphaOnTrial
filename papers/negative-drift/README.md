# Is a waiting order filled just when the price turns against it?

DeLise (2024), [The Negative Drift of a Limit Order Fill](https://doi.org/10.48550/arXiv.2407.16527), arXiv working paper, version 1, July 2024. We read
[all of it](https://arxiv.org/pdf/2407.16527); no journal version was found. It links no code, and we found none by the author on the web or on GitHub.

> **Summary.** The paper says that an order waiting in the book tends to be filled just when the price turns against it, and that this move eats the
> half-spread that it hoped to earn. The paper's data are closed; in crypto futures the loss is larger: 1.42 price steps in the second of the fill,
> against 0.45, and it did not shrink over the years. Part of it comes from our rule for fills, but even the first in the queue loses. It cannot be
> traded: whoever joins the end of the queue loses 1.95 hundredths of 1% per filled order before fees and 4.07 after. The payer is whoever waits in
> the book; whoever is in a hurry gains the move, but hands it to the exchange in fees.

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

Data: 1536 public files, addresses and hashes in `results/results.json`. The design was public in commit `6cc00ca` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

A *limit order* waits at the best price and hopes to earn half of the spread, the gap between best bid and best ask. Many models fill it by the throw
of a coin. DeLise objects: if the spread is one price step and the price falls, a waiting buy order is filled for certain (p. 9); if not, only when
its turn in the queue comes. So a fill comes with a move against the order, the *negative drift*. In a simulator of 10-year Treasury futures, 99% of
the seconds with such a move brought a fill and 1.8% of the others. The price moved 0.45 steps against the orders on average (Tables 1 and 2, p. 20),
nearly the half step they hoped to earn. On another day, tests with blind fills showed a profit, the simulator a loss (Figure 7).

## Reproduction

**The paper's own number cannot be repeated: its orders are not public.** We run its maker on crypto futures of Bybit: one order at the best bid, one
at the best ask, after a fill only the one that brings the maker back to zero. This section is about the ten days, January to June 2023, on which the code
was written. The spread was mostly one step, as in the paper. *Wide steps* are the four contracts a day with the largest price step
against the price, *narrow steps* the other four.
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
*The last row is the main effect; the paper's 0.42 covers the 100 events after a fill (p. 16).*

- **The mechanism is there, and larger.** The formula gives 0.76 steps against 0.48: moves against the order are more frequent, other fills rarer.
  With moves of their average size, often over one step, it comes close to what we see where steps are wide.
- **Sure fills are assumed, not found.** All our rules but two, the blind ones in the next section, fill an order that the price passes.

## After the sample

**On average waiting orders still lose, wherever they stand in the queue and whichever rule fills them.** *Present* says little: since a price that
passes fills the order, a drift above zero is nearly built in. It is 1.42 steps in the four contracts a day with the widest steps, on 86 days from June
2023 to December 2026 (interval 1.18 to 1.65). These results could have come out otherwise:

- **Even the first in the queue loses.** Every market order at this price fills it, the kindest case. The price still moves 1.14 steps against it
  within a second (interval 0.88 to 1.41); the fill had earned 0.46.
- **Fills that no move forced are followed by one.** If the tenth of a second of the fill brought no move against the order, the rest of the second
  takes 0.17 steps at the front and 0.32 at the end ([table](results/after_fill.csv), untested). In the paper's model the average would be zero.
- **The place does not save.** The first keeps 0.39 steps more per fill than the last (interval 0.30 to 0.48), but both lose.
- **The price does not come back.** The move against the last in the queue is 1.46 steps after a second, 1.64 after a minute.

The same maker on the same days, with seven answers to the question who is filled:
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
*Wide steps; bp: hundredths of a percent. The clock (our reading of a short text) and the coin are fitted to the same day. "After fees" includes
closing what is left every half-hour.*

- **A blind test is too kind.** In the paper it shows a false profit. Here it loses too; on the development days it broke even (0.00 and −0.11
  in the first two rows, [before the
  opening](https://github.com/SamoraDC/RustAlgorithmTrading/blob/6cc00caf4bd22a650326d5d988e911459d0542ba/papers/negative-drift/results/rules.csv)).
  Filling with every market order still hides 0.8 to 1.1 bp a fill, against the three rules without a first place. The paper's own rule, moves and a
  coin, misses the estimated place by only 0.15. **For a backtest: use that rule or a place in the queue.**
- **Does it grow? In steps yes; in money, for the last in the queue, no.** The drift rises by 13% of its average a year (t = 2.4). That is easy to
  misread: the steps became smaller (5.4 bp on average in 2023, 1.4 to 2.5 since), so the same move counts more of them. The last in the queue lost
  2.38, 2.14, 1.63, 1.63, 1.89, 2.02, 1.94 and 2.33 bp in the eight half-years ([table](results/calendar.csv)): no visible trend (untested), and no
  break at the article of July 2024.
- **The paper's picture fits less well now.** With wide steps a move against the order filled it in 75% of the seconds, after 95% on the development
  days ([table](results/model.csv)), probably because spreads are wider: in ROSE one step only 39% of the time. In Bitcoin and Ether a move spans
  dozens of steps; read basis points there ([table](results/contracts.csv)).

## Can it be traded?

**No, and the reason is the size of the loss, not a lack of data.** At the end of the queue, a newcomer's place, the maker loses 1.95 bp per fill
before any fee (interval 1.69 to 2.21) and 4.07 after the [fees](../../catalogue/fees.csv) of a regular client. Only 41% of these orders are filled, so
an order sent loses about 0.8 before fees.

- **Which rebate would save the maker?** Closing included, the last needed 0.93 (Bitcoin) to 4.12 bp (ROSE) per fill in 2026. The first needed 0.18 in XRP
  (none in 2023 and 2024), 0.20 in Bitcoin, 0.35 in Ether and 0.40 in Dogecoin, but 0.64 to 3.30 in the other four
  ([table](results/fees_by_year.csv)). In December 2026 Bybit [pays its largest makers](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) 0.50
  in the most traded contracts and 0.60 in other coins. So at most somebody always first in those four, with the top rebate, could live from this;
  public data show no places.
- **Following the move** that ran over a waiting order, 0.1 second late, brings 0.20 bp in a second at mid-prices. The book, in and out, costs 11.0,
  and 21.9 are lost after regular fees ([table](results/delay.csv)).

## Who pays

**In the authors' view.** The maker pays: the drift is a penalty about as large as the half step that a trader in a hurry pays (p. 16). Who gains the
paper does not say.

**In the data** the owner of the waiting order pays, most of all the one who came last. The fill earns 0.38 steps, and within a second the price
moves 1.46 against it. The market order that hit it gains the difference and pays 5.5 bp in fees, more than the 1.95 that the owner lost. The exchange
earns. *Evidence, under our fill rules.* Real orders agree: on Binance's Bitcoin future the price stood [0.8 bp against](../imbalance-maker-taker)
other authors five seconds after their fills.

**Why they accept it.**
- *They must trade anyway.* Waiting first is [20% to 30% cheaper](../realized-spread-term) than hurrying for a trader without a view, by our
  simulated orders, although the filled order loses. *That most must trade is a hypothesis.*
- *They stand in front or get a rebate*, and lose less. *Who has either is not public.*
- *They believe a kind backtest.* Filling with every market order hides half of the loss. *That this draws newcomers is a hypothesis.*

**What changed.** Nothing faded: the losers did not leave, and readers did not end it. Why our drift is larger (market, years, simulator, luck), we
cannot tell. Dates:
- *Finer steps* ([our books](../predictable-horizon)): in ENJ in November 2023, in ETC in the weeks after. The first place in ENJ could pay a fee of
  1.55 bp in 2023 and needed a rebate of 1.49 in 2024. Over the wide contracts the first went from about zero in 2023 to −1.78 in late 2026
  (untested). *That a finer step pays the first less for the same risk is a hypothesis.* The last lost in every half-year.
- *Fees* of a regular client rose from 1 bp per filled waiting order (March 2023) to 2 (by August).
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced a round trip of 5 milliseconds for
  institutions, down from 30. The last lost 2.02 in the half-year before and 1.94 in the one after: no jump.

## What Lean proves

**The mechanism.** [`NegativeDrift.lean`](NegativeDrift.lean) has one waiting order. A move against it, of any size, always fills it, any other move
with a fixed chance *R*. Such markets exist (`ofCoin`).
1. *The paper's equation 3* (`equation_three`), for moves of one step: the average move at a fill goes against the order whenever both directions are
   equally likely and *R* < 1.
2. *A test with blind fills is too good* (`blind_test_is_too_good`). Without a trend it shows the whole half-spread; *R* and the adverse moves fix how
   much is false.
3. *Gain or loss* (`maker_earns_iff`), again without a trend. The order earns exactly when *R* exceeds a threshold that grows with the losses; with a
   fee as large as the half-spread, no place helps. In the paper's market the threshold is 1.7% a second (`one_step_threshold`) and *R* was 1.8%: at
   the edge. On our later days the same formula asks for more than 10%, and *R* was 3.3%.

Real markets break two hypotheses. A move does not always fill (75% above), which spares the maker. Market orders do not ignore the next move, which
hurts the maker; so even the "blind" tests above lose.

**What went wrong.** The paper names a way out: "an informed trader will be able to move or remove their limit orders in time" (p. 26).
[`NegativeDriftOutcome.lean`](NegativeDriftOutcome.lean) says how good the maker's forecast must be, for any forecast and any distribution of gains. It pays
exactly when the bad fills that remain, those with a move against the order, lose less than the other fills bring (`forecast_pays_iff`). The more of
the fills are bad, the more of their loss the maker must avoid (`what_a_forecast_must_avoid`). We measured 70% bad fills for the first in the queue and 92% for
the last. So the first must avoid more than 56% of their loss, the last more than 92%, one second after the fill and before fees
(`how_good_the_forecast_must_be`). *For a trader: at the end of the queue only a nearly perfect forecast helps.* The paper's forecasts have a
correlation of 15% to 25% with the next move (p. 26), and [reading the two best queues](../imbalance-market-making) did not save the last on our days.

Our tables do not show two hypotheses: that the other fills together do not lose, and that those the maker keeps bring at most one price step each. On some
days either fails (our look at the saved books, in no table), and a weaker forecast may do. The theorem also leaves out that an order withdrawn and
sent again loses its place.

## Deviations and limits

- **What could overturn the result:** an old place near the front, a forecast as good as the proof asks for, a delay below 0.1 second, or a high
  rebate.
- **The place in the queue is not seen.** The main effect estimates it, as the paper's simulator does (p. 14).
- **Our maker** acts 0.1 second late, in separate half-hours. Nobody reacts to these orders. A fill ignores their size, 10,000 dollars, in small contracts often
  more than [all that waits](../imbalance-market-making) at the best price.
- **Tables by half-year and year** are untested, their 2023 includes the development days, and the four wide contracts change.
- **Known before the design:** the development days, also in our designs on [realized spreads](../realized-spread-term) and [queue
  imbalance](../imbalance-market-making); losses of simple quotes on [Binance's spot market](../market-making); worse returns after likelier fills of
  real orders (Albers and others, [2025](https://arxiv.org/abs/2502.18625), abstract).
