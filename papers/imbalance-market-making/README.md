# Can a market maker earn by reading the queues, or only by standing first in them?

Cartea, Donnelly and Jaimungal (2018), [Enhancing trading strategies with order book signals](https://doi.org/10.1080/1350486X.2018.1434009), *Applied
Mathematical Finance* 25(1), 1–35. We read the [accepted manuscript](https://ora.ox.ac.uk/objects/uuid:006addde-3a03-4d75-89c1-04b59026e1c0) (its
tables and pages); a [working paper](https://doi.org/10.2139/ssrn.2668277) was public in 2015. We found no code by the authors, not even in the
[notebooks of their book](https://sebastian.statistics.utoronto.ca/books/algo-and-hf-trading/code/).

> **Summary.** The paper (11 Nasdaq stocks, 2014) shows that a market maker, who leaves buy and sell orders in the book, earns more by looking at
> which of the two queues is longer. This adds 13.0 to the yearly Sharpe ratio (average profit divided by risk), provided that every market order
> fills the market maker's order. The original data must be bought, so we used crypto futures of Bybit. There, from June 2023 to December 2026, the
> same assumption gives 15.1 (or 9.1 if all sessions go into one calculation, as in the paper). But a market maker who joins the end of the queue
> loses 1.52 basis points (hundredths of 1%) per fill before fees and 4.14 after. The rule cannot be traded at the usual fees, not even from the front
> of the queue. Without a fee the first in the queue may break even, but these data cannot decide it. The payer is the owner of the waiting order: it
> tends to be filled when the price is about to pass through it, above all if its queue has become short (then even the first in the queue loses
> 1.92).

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2014-07 to 2014-12 | 2023-06 to 2026-12 |
| **What the imbalance adds to the best quoting rule, when every market order fills the quote**, Sharpe ratio a year | 13.0 (3.4)\* | 15.1 (8.6)\* |
| The same rule with the paper's cautious fills, Sharpe ratio a year | 3.49 (2.9)\* | −1.02 (−1.2) |
| Loss of the maker who always quotes on both sides, minus the Sharpe ratio a year | 10.1 (21.1)\* | 11.3 (2.8)\* |
| Loss of the first order in a queue that is the short one, ten seconds after its fill, basis points per fill |  | 1.92 (14.9)\* |
| Profit of the rule at the end of real queues, 0.1 s late, basis points per fill |  | −1.52 (−10.3)\* |
| … the same after trading costs |  | −4.14 (−23.3)\* |
| Change per year of what the imbalance adds, % of the average |  | −19.2 (−1.9) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 116% (95% interval 84% to 148%). Another market or period is used, so a difference may come from the market and not from time.

![What the imbalance adds to the best quoting rule, when every market order fills the quote over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `371311b` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A *market maker* waits with a buy order at the best bid and a sell order at the best ask to earn the *spread* between them. The danger is *adverse
selection*: orders are filled just when the price is about to pass them. The authors watch the *imbalance*: the size waiting at the best bid minus
that at the best ask, divided by their sum. When most of the size waits at the bid, the next market order is more often a purchase and moves the price
more. They put five levels of the imbalance and two of the spread into a model, solve for the best rule (quote bid, ask, both or neither, given the
units held) and run it in half-hour sessions on eleven Nasdaq stocks, July to December 2014. On average, at the strongest penalty for holding units,
the annual Sharpe ratio (mean profit divided by its standard deviation) is 19.8 with the imbalance and 6.8 without it; always quoting gives −10.1
(Tables 5, 3 and 2). These numbers assume that every market order fills the quote; with more cautious chances of a fill, 3.5 is left (Table 7). Fees
and delay are left out.

## Reproduction

**The mechanism is there; the numbers cannot be recomputed, because Nasdaq sells the messages of 2014.** We rebuilt the model and ran it on crypto
futures of Bybit: ten development days of 2023, and averages over the four contracts with the widest price step on each day. The last three rows
measure the price 0.01 s later in the paper (Table B.10) and 0.1 s later here.

<!-- table paper -->
| Average | Paper, Intel | Paper, 11 stocks | Development | Later |
| --- | ---: | ---: | ---: | ---: |
| Sharpe ratio, always quoting | −12.0 | −10.1 | 16.4 | −11.3 |
| … best rule without the imbalance | −9.42 | 6.77 | 33.4 | 8.57 |
| … best rule with five imbalance states | 24.4 | 19.8 | 51.0 | 23.7 |
| … the same with cautious fills | 2.40 | 3.49 | 1.46 | −1.02 |
| What the imbalance adds, all sessions of a contract in one ratio | 33.9 | 13.0 | 11.6 | 9.12 |
| Market orders that take the whole queue, imbalance against them % | 5.00 | 13.4 | 1.92 | 11.0 |
| … imbalance with them % | 32.0 | 54.9 | 38.8 | 61.3 |
| Price change after a market order, imbalance against it, steps | 0.044 |  | 0.14 | 0.52 |
| Price change after a market order, imbalance neutral, steps | 0.21 |  | 0.29 | 0.77 |
| Price change after a market order, imbalance with it, steps | 0.46 |  | 0.79 | 1.23 |
<!-- /table -->

- **Orders that come with the imbalance** move the price further, and they take the whole queue more often. On the development days, when every market
  order fills the quote, the imbalance added 17.6 to the Sharpe ratio, as an average over single days. With all sessions of a contract in one ratio,
  as in the paper, it added 11.6 (published 13.0), because the difference between good and bad days then counts as risk too. With cautious fills most
  of the gain is lost, as in the paper.
- **Always quoting earned on the development days** (16.4), unlike in the paper. On those days only 1.92% of the market orders against the imbalance
  took the whole queue; on the later days it was 11.0%, and always quoting lost. We did not test why the books changed.
- **Our solver** gives the pattern of Figure 6 with the parameters of Appendix C.1.

## After the sample

**The verdict *present* answers one question only: does the imbalance help a maker whom every market order fills?** Yes, it adds 15.1 to the Sharpe
ratio (interval 11.0 to 19.3; paper 13.0). These ratios are averages of single days and cannot be compared with those of other studies; calculated as
in the paper, the gain is 9.12 (we made no test of this number), so the "116%" above is too favourable. And in reality nobody is filled by every
market order. The table shows the same rule on the same 86 days, with six answers to the question of who is filled:

<!-- table fills: Filled, Fills a day, Half-spread, Price moves against it, Before fees, t, After regular fees, After the best fees -->
| Filled | Fills a day | Half-spread | Price moves against it | Before fees | t | After regular fees | After the best fees |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| every market order (paper) | 12,258 | 1.83 | 0.81 | 1.03 | 3.80 | −1.45 | 0.65 |
| cautious, by chance (paper) | 1,127 | 1.85 | 1.75 | 0.10 | 0.82 | −3.45 | −1.02 |
| first in the queue | 10,392 | 1.80 | 1.43 | 0.38 | 1.44 | −1.98 | 0.095 |
| middle of the queue | 4,257 | 1.80 | 3.19 | −1.39 | −11.9 | −3.98 | −1.85 |
| end of the queue | 4,159 | 1.79 | 3.31 | −1.52 | −10.3 | −4.14 | −2.01 |
| only when the price passes | 4,026 | 1.79 | 3.49 | −1.70 | −10.2 | −4.40 | −2.25 |
<!-- /table -->
*Basis points per fill (bp, 0.01%), per contract. The first two rows are the assumptions of the paper, without delay; in the others the order waits in
the book and arrives 0.1 s late. "After" also subtracts the cost of closing what is left after half an hour.*

- **Knowing the direction is not the same as being in front.** The imbalance does tell the direction: ten seconds after a strong imbalance the price
  is 1.20 bp further that way (t = 12.6), and half of this move comes within one second. Every row knows this and earns the same half-spread, about
  1.8. What differs is the move against the filled order: 0.81 if every market order fills, 1.43 for the first in the queue, 3.31 for the last. On
  average, the rule beats always quoting in each of the five rows that we compared, all but the cautious one (we did not test the difference): 0.38
  against −1.04 in front, and −1.52 against −2.14 at the end ([table](results/naive_fills.csv)). At the end that is not enough.
- **For a trader the other verdicts matter.** With the paper's cautious chances the ratio is −1.02 instead of 3.49 (interval −3.05 to 1.01: *absent*).
  At the end of real queues the rule is *reversed*. This word means that the result is below zero, not that time turned a profit into a loss. For the
  first in the queue, 0.38 cannot be distinguished from zero.
- **Contracts and years.** When every market order fills the quote, the imbalance adds something on average in all eight contracts, though in ROSE on
  only 41% of the days; at the end of the queue the rule loses in all eight ([table](results/contracts.csv)). The data do not show that the gain
  fades: it changes by −19% of the average per year, interval −43% to 5%. All our days come after the article.

## Can it be traded?

**Not with a new order and the [public fees](../../catalogue/fees.csv) of each day**, 2 bp per filled resting order for a regular client, nothing in the
best tier. A regular client would lose 1.45 per fill even if every market order brought a fill.
- **Middle or end of the queue: the rule itself loses.** The loss is there before any fee. After regular fees the end loses 4.14 (interval −4.57 to
  −3.72), after the best ones 2.01. The highest rebate we know of at Bybit is 1.25, for its largest makers in the least traded contracts
  ([sources](../realized-spread-term)).
- **First in the queue: costs are too high, and without them data are too few.** A gain of 0.38 does not cover a fee of 2, and without that fee 0.095
  is left after closing (not tested). Most of the 0.38 comes from one contract: the first place made 1.19 in ENJ and lost 0.26 in ETC and 0.31 in
  ROSE. Public books show sizes but not places in the queue, so these data cannot say whether somebody who is often first, or gets a rebate, earns
  money.
- **Taking instead of waiting loses more** ([table](results/delay.csv)). A market order 0.1 s after a strong imbalance still gains 1.22 at mid-prices.
  But it pays 11.6 to go through the book on the way in and out, and loses 21.4 after regular fees and 14.3 after the best ones.
- **Capacity.** Every fill counts as 10,000 dollars. In LTC, ETC, ENJ and ROSE the best price usually held less than that on every sampled day from
  2024 on (we looked at the saved books; no table shows this). There the true result would be worse, and a first place is worth little money.

## Who pays

**In the authors' view.** Senders of market orders pay the spread to trade at once. Market makers who quote without looking at the imbalance pay it
back, and such a maker is "driven out of business due to the strategy's exposure to severe adverse selection costs" (p. 6). The authors do not say who
fills the maker when the imbalance is on the maker's side, nor why.

**In the data** the loser is the owner of a resting order, above all one who waits while this side's queue is the short one. Even the first in this
queue has lost 1.92 bp ten seconds after the fill (t = 14.9), and the average is a loss in every contract and every half-year. Such an order is also
filled most easily: 16% within a second, against 8.6% in a queue that is much longer than the other one, where the first gains 0.41. At the back,
orders lose 1.9 to 2.5 on average, whatever the imbalance ([table](results/states.csv)). *Evidence.* The winners are the senders of the market orders,
before their own fee, and perhaps the owners of the first orders in a long queue. Our other studies agree: the average dollar taken from the book of
these contracts leaves its owner [0.6 bp poorer after a second](../realized-spread-term), and the quotes of [Avellaneda and Stoikov](../market-making)
lose on Binance.

**Others saw it with real orders and with names.** On Binance's bitcoin future Albers and others ([2025](https://arxiv.org/abs/2502.18625), Tables 1
and 2) lost 0.06 bp within a second of a fill in the first tenth of a long queue with the imbalance on its side, and 0.78 in its last quarter.
Following the imbalance with resting orders lost 0.47 to 0.49 per trade after fees, no better than quoting without it (0.43). For AstraZeneca on
Nasdaq's Nordic market, the resting orders filled most against the imbalance in 2013 were those of brokers who trade for clients (an imbalance of
−0.52 on average when they bought); fast traders were more careful (−0.33) (Lehalle and Mounjid, [2017](https://arxiv.org/abs/1610.00261), Table 2).
*Evidence from other markets.*

**Why they accept it.**
- *They have to trade, or they do not look at the book.* Lehalle and Mounjid give both reasons for the brokers (p. 6). For somebody who must buy
  anyway, waiting is [cheaper than a market order](../realized-spread-term) although the filled order loses. *That our losers are such traders is a
  hypothesis.*
- *A place in front has to be earned.* Whoever is first in a long queue joined it when it was short and the imbalance was against this side (Albers
  and others, pp. 24–25). A good place can be worth about as much as the spread in some stocks with a wide price step (Moallemi and Yuan,
  [2017](https://moallemi.com/ciamac/papers/queue-value-2016.pdf), abstract). *That our losses are the price of good places is a hypothesis.*

**What changed.** What separates our 15.1 from the trader's loss is an assumption about who is filled, and not the passing of time: both numbers come
from the same days. *Luck* does not explain the paper's gain, since the same assumption gives a gain of similar size in another market. The *loser* is
still there and loses 1.45 to 2.35 bp per fill in the half-years. *Costs* are not the reason at the end of the queue. We cannot see how much *readers*
of the paper took away, because the idea was public before our first day. These changes at Bybit have a date, but none is shown to be a cause
([half-years](results/calendar.csv)):
- *The front place* earned 1.64 in the second half of 2023, 0.23 to 0.39 in the next three half-years and about nothing since (−0.24, −0.04, 0.06).
  The move after a strong imbalance fell too, from 1.73 to 1.04. We tested neither fall; calmer prices could explain both.
- *Fees* ([our list](../../catalogue/fees.csv)). A regular client paid 1 per filled resting order in March 2023 and 2 by August. The lowest fee for a
  market order fell from 3 (March 2023) to 1.25 (December 2026), so the largest traders pay less to hit an outdated quote. *That this took the profit
  of the front place is a hypothesis.*
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced an access for market makers that needs 5
  milliseconds for the way there and back, down from 30. The average of the front place was already near zero before. [Another
  study](../exploratory-latency) shows how little such signals leave for a slow follower.

## What Lean proves

[`ImbalanceMarketMaking.lean`](ImbalanceMarketMaking.lean) has three theorems.
1. *The best rule* (`no_rule_earns_more`, the paper's Theorem 3 in steps of time). If only finitely many things can happen in a step and the state of
   the book decides the chances of the next orders and price moves, equation (12) gives the best expected value, and no way of quoting beats it, even
   one that remembers everything. The rule is only as good as its model of the market.
2. *Who is filled decides the profit* (`fills_choose_the_moves`). If a coin decides, the profit per fill is the same as when every market order fills
   the quote. If fills are likelier before larger moves against the order, it is never higher. The paper's Table 7 uses such a coin, but its chance of
   a fill is highest when the imbalance is against the order (Table 6).
3. *Gain or loss* (`quoting_gains_iff`). A session gains exactly when the half-spread earned per fill exceeds what the price took back, plus the fee, plus
   the share of the closing cost: the columns of `results/fills.csv`.

Not proved: that a real book has such states, that its chances stay the same for sixty days, or that the last in the queue meets the larger moves. The
table above measures these moves.

**What went wrong.** [`ImbalanceMarketMakingOutcome.lean`](ImbalanceMarketMakingOutcome.lean) asks how early in the queue an order must be. An order
is filled once the size in front of it is gone. *If* the price moves further against the order when more of the queue goes, then whoever stands
further back meets a larger average move. So one place decides: orders in front of it earn money, orders behind it do not, and a wider spread, a lower
fee or a rebate can only move this place back. With the best public fee our averages put it between the first place (half-spread 1.80, move 1.43) and
the middle (move 3.19). With the regular fee no place earned money, and even a rebate of 1.25 would not have reached the middle. The data agree with
the order of the places. They do not show that the assumption is true, because no public file contains the places and "middle" is an estimate. They
also do not show that the first place pays, because its average may be luck.

## Deviations and limits

- **What could overturn the result:** old places kept deep in the book, as the authors suggest (p. 15), a delay under 0.1 s, a rebate for the first in
  the queue, or a rule that is computed for the end of the queue.
- **Another market and clock.** Crypto trades day and night, 48 sessions a day. We scale the Sharpe ratios to a year of 252 days with 11 sessions each
  (our reading: the paper prints no factor). A rule that never trades gets zero. The rule without the imbalance did not trade on most later days in
  ETC and ROSE, so there the gain is measured against not quoting at all. We computed the published t-values: the average of the stocks divided by its
  standard error across them.
- **Contracts.** The paper chose stocks with a wide price step; each day we take the four of the eight contracts whose step is widest relative to the
  price.
- **An older model in larger steps.** The paper estimates its model for each half-hour from the one before. We estimate ours from the four sampled
  days before, 15 to 60 days old, or from those of them with the same price step. At most one unit is filled per side and 0.1 s; the paper says that
  up to 0.1 s changes nothing (p. 9).
- **Our queues.** The paper has neither delay nor queue. Here an order starts at the end again whenever the best price moves, and the rule still
  assumes that every market order fills it, as in Table 7. Nobody reacts to our orders.
- **The penalty** for units held is the strongest in the paper and the one with its best results. We read it as dollars per second at a step of one
  cent; the paper names no unit.
- **Known when the design was written:** the development days, where the place in the queue decided the sign; our studies of [order
  flow](../order-flow-imbalance) and [market making](../market-making), which show later data; and that live makers on Binance lost (Albers and
  others). We chose the effects without a published number after a look at the development days. We chose the last place in the queue because it is
  the place that a newcomer can be sure to get.
