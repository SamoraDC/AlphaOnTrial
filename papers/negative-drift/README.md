# Does a limit order get filled just when the price turns against it?

DeLise (2024), [The Negative Drift of a Limit Order Fill](https://doi.org/10.48550/arXiv.2407.16527), arXiv working paper, version 1, July 2024. We
read [all of it](https://arxiv.org/pdf/2407.16527) and found no journal version. The paper links no code, and we found none by the author on the web
or on GitHub.

> **Summary.** Yes, and the turn costs more than the order hoped to earn. In the second of its fill the price moves on average 1.42 price steps
> against a resting order on Bybit's crypto futures, while the half-spread brings less than half a step. DeLise measured 0.45 in a simulator of
> Treasury futures, with data that are not public. The move on Bybit has not shrunk over the years, and although part of it comes from our rule for
> fills, even the first in the queue loses. A maker who joins the end of the queue loses 1.95 basis points per filled order before fees and 4.07 after
> them, so this way of trading does not pay. The trader in a hurry gains from the move, only to hand the gain to the exchange in fees.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 315% of the published one (95% interval 263% to 366%). It comes from another market or period, so a difference need not be decay.

![Move against a waiting order in the second of its fill over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`6cc00ca`](https://github.com/SamoraDC/AlphaOnTrial/blob/6cc00caf4b/papers/negative-drift/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Many models let a coin decide whether a limit order is filled. DeLise objects. Take a buy order at the bid, with a spread of one price step. If the
price falls, the order is filled for certain (p. 9). If the price does not fall, it is filled only when its turn in the queue comes. So fills arrive
together with moves against the order, and this is the *negative drift*.

In a simulator of 10-year Treasury futures, 99% of the seconds with such a move brought a fill, but only 1.8% of the others. On average the price
moved 0.45 steps against the orders (Tables 1 and 2, p. 20), nearly the half step they hoped to earn. The paper also shows how this can fool a
backtest. On another day, tests with *blind* fills, which do not look at the price move, showed a profit, and the simulator showed a loss (Figure 7).

## Reproduction

On crypto futures we find the same mechanism, only larger. The paper's own number can't be recomputed, because its orders are not public, so we run
its market maker on Bybit. This maker keeps one order at the best bid and one at the best ask, and after a fill only the one that brings the position
back to zero. The table covers the ten days, January to June 2023, on which the code was written. The spread was mostly one step then, as in the
paper. *Wide steps* are the four contracts with the largest price step relative to the price on each day, *narrow steps* the other four.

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

The paper's formula gives 0.76 steps against 0.48, because moves against the order are more frequent and other fills rarer. It assumes that a move is
one step long. When we put in the average size of the moves, which is often more, the formula comes close to what we see where steps are wide.

One thing we assume and did not find in the data: a price that passes an order fills it. All our rules do this, except the two blind ones in the next
section.

## After the sample

On average resting orders still lose, wherever they stand in the queue and whichever rule fills them. The drift is 1.42 steps in the four contracts
with the widest steps of each day, on 86 days from June 2023 to December 2026 (interval 1.18 to 1.65). The verdict *present* says little by itself,
though. Because we fill every order that the price passes, a drift above zero is nearly built in. So look at the results that could have come out
otherwise.

The first in the queue is the best case for a maker, since every market order at this price fills it, and it still loses. The fill had earned 0.46
steps, but within a second the price moves 1.14 steps against it (interval 0.88 to 1.41). A good place helps, just not enough: the first keeps 0.39
steps more per fill than the last (interval 0.30 to 0.48), and both lose.

Fills that look harmless turn bad as well. If the price did not move against the order in the tenth of a second of the fill, it still does so in the
rest of the second, on average by 0.17 steps at the front and 0.32 at the end ([table](results/after_fill.csv), not tested). In the paper's model this
average would be zero. Nor does the price come back. The move against the last in the queue is 1.46 steps after a second and 1.64 after a minute.

How much of this depends on the rule for fills? The table sends the same maker through the same days under seven of them:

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

*Wide steps; bp stands for basis points. The random time (our reading of a short text) and the coin are fitted to the same day. "After fees" includes
the cost of closing what is left every half-hour.*

Blind tests are too favourable here as well. In the paper such a test shows a false profit. On Bybit even the blind test shows a loss, though on the
development days it broke even (0.00 and −0.11 in the first two rows, [before the
opening](https://github.com/SamoraDC/AlphaOnTrial/blob/6cc00caf4bd22a650326d5d988e911459d0542ba/papers/negative-drift/results/rules.csv)). But a test
that lets every market order fill the quote still hides 0.8 to 1.1 basis points per fill, compared with the estimated place, the last place and the
fill only when the price passes. The paper's own rule, adverse moves and a coin, differs from the estimated place by only 0.15. If you write a
backtest, use that rule or a place in the queue.

In price steps the drift grows, by 13% of its average per year (t = 2.4). That is easy to misread. The steps became smaller, 5.4 basis points on
average in 2023 and 1.4 to 2.5 since, so a move of the same size now has more steps. In money the last in the queue shows no visible trend. It lost
between 1.63 and 2.38 basis points per fill in each of the eight half-years ([table](results/calendar.csv), not tested). There is no break when the
article appeared in July 2024, and no jump when Bybit's [connections became faster](../../docs/EXCHANGES.md#what-changed-at-the-exchanges): 2.02 in
the half-year before December 2025 and 1.94 in the one after.

The first in the queue may have suffered from the finer steps ([our books](../predictable-horizon)). They came in ENJ in November 2023 and in ETC in
the weeks after. The first place in ENJ could pay a fee of 1.55 basis points in 2023 and needed a rebate of 1.49 in 2024. On average over the
contracts with wide steps, the result of the first went from about zero in 2023 to −1.78 in late 2026 (not tested). Our guess is that a finer step
pays the first in the queue less for the same risk.

The paper's picture fits less well now than it did. With wide steps, 75% of the seconds with a move against the order brought a fill, down from 95% on
the development days ([table](results/model.csv)). The reason is probably that spreads are wider: in ROSE the spread is one step only 39% of the time.
In Bitcoin and Ether a move spans dozens of steps, so basis points are the better measure there ([table](results/contracts.csv)).

## Can it be traded?

A newcomer joins the end of the queue. There the maker loses 1.95 basis points per fill before any fee (interval 1.69 to 2.21) and 4.07 after the
[fees](../../catalogue/fees.csv) of a regular client. So the answer is no, because of the size of the loss and not for lack of data. Only 41% of these
orders are filled, so the loss per order sent is about 0.8 before fees.

Rebates are too small to save this maker. With the cost of closing included, the last in the queue needed 0.93 (Bitcoin) to 4.12 basis points (ROSE)
per fill in 2026, and in December 2026 Bybit [pays its largest
makers](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) 0.50 in the most traded contracts and 0.60 in
other coins. The first in the queue needed less, 0.18 in XRP (none in 2023 and 2024) and up to 0.40 in Bitcoin, Ether and Dogecoin, but 0.64 to 3.30
in the other four ([table](results/fees_by_year.csv)). So at most a maker who is always first in XRP, Bitcoin, Ether and Dogecoin, and gets the
highest rebate, could earn money with this. Public data do not show the places in the queue. An old place near the front, a delay below 0.1 second or
a forecast as good as the one described below might also change the answer.

Trading in the direction of the move doesn't pay either. Following the move that filled a resting order, 0.1 second late, brings 0.20 basis points in
a second at mid-prices. Going through the book on the way in and out costs 11.0, and after regular fees the loss is 21.9 ([table](results/delay.csv)).

## Who pays

As in the paper, it is the maker who pays, and most of all the one at the end of the queue. There the fill earns 0.38 steps, and within a second the
price moves 1.46 against the order. The market order that hit it gains the difference, but it pays 5.5 basis points in fees, more than the 1.95 that
the owner lost. In the end it is the exchange that earns. We see this under our own fill rules, and real orders agree: other authors traded Binance's
Bitcoin future, and five seconds after their fills the price stood [0.8 basis points against](../imbalance-maker-taker) them. DeLise counts the drift
as a penalty about as large as the half step that a trader in a hurry pays (p. 16) and does not say who gains.

That most of these makers have to trade anyway is a hypothesis. For a trader without a view, waiting first is [20% to 30%
cheaper](../realized-spread-term) than hurrying, by our simulated orders, although the filled order loses. Others stand in front or get a rebate, and
lose less, but who has either is not public. And newcomers may be drawn by a backtest that is too favourable, since a test in which every market order
fills the quote hides half of the loss.

The losers did not leave over these years, and readers of the paper did not end the effect. Why our drift is larger than the paper's we can't say. It
may be the market, the years, the simulator or luck.

## What Lean proves

A resting order has to earn on its harmless fills what it loses on the bad ones. [`NegativeDrift.lean`](NegativeDrift.lean) describes one such order.
A move against it, of any size, always fills it, and any other move fills it with a fixed chance *R* (`ofCoin` shows that such markets can exist). For
moves of one step this gives the paper's equation 3 (`equation_three`): the average move at a fill goes against the order whenever both directions are
equally likely and *R* < 1. Without a trend, the order earns if, and only if, *R* exceeds a threshold that grows with the losses, and with a fee as
large as the half-spread no place helps (`maker_earns_iff`). In the paper's market the threshold is 1.7% per second (`one_step_threshold`) and *R* was
1.8%, so the order was almost exactly at the threshold. On our later days the same formula requires more than 10%, and *R* was 3.3%.

The false profit of blind tests follows from the same model (`blind_test_is_too_good`). Without a trend, such a test shows the whole half-spread, less
the fee, as profit, and *R* and the adverse moves decide how much of this is false.

Real markets break two of these assumptions. A move against the order does not always fill it (75% above), which helps the maker. And market orders
are not independent of the next move, which hurts the maker, so even the "blind" tests above lose.

The paper names a way out: "an informed trader will be able to move or remove their limit orders in time" (p. 26). How good would the forecast have to
be? [`NegativeDriftOutcome.lean`](NegativeDriftOutcome.lean) answers this for any forecast and any distribution of gains. A forecast pays exactly when
the bad fills that remain, those with a move against the order, lose less than the other fills bring (`forecast_pays_iff`). The maker must avoid at
least a certain part of the loss in bad fills, and this lower bound rises with the share of bad fills (`what_a_forecast_must_avoid`). We measured 70%
bad fills for the first in the queue and 92% for the last. So the first must avoid more than 56% of their loss and the last more than 92%, one second
after the fill and before fees (`how_good_the_forecast_must_be`). At the end of the queue only a nearly perfect forecast helps. The paper's forecasts
have a correlation of 15% to 25% with the next move (p. 26), and on our days [reading the two best queues](../imbalance-market-making) was not enough
to save the last in the queue.

These bounds need two conditions that our tables do not confirm: that the other fills together do not lose, and that those the maker keeps bring at
most one price step each. On some days one or the other fails (our own check, not in a table), and then a weaker forecast may be enough. The theorem
also leaves out that an order withdrawn and sent again loses its place.

## Deviations and limits

- Known before the design: the development days, also in our designs on [realized spreads](../realized-spread-term) and [queue
  imbalance](../imbalance-market-making); losses of simple quotes on [Binance's spot market](../market-making); and, for real orders, worse returns
  when a fill is likelier (Albers and others, [2025](https://arxiv.org/abs/2502.18625), abstract).
- The data do not show the place in the queue. The main effect estimates it, as the paper's simulator does (p. 14).
- Our maker acts 0.1 second late, in separate half-hours, and the market does not react to these orders. A fill ignores their size of 10,000 dollars,
  which in small contracts is often more than [everything that waits](../imbalance-market-making) at the best price.
- The tables by half-year and by year contain no tests, their 2023 includes the development days, and the four contracts with wide steps change from
  day to day.
