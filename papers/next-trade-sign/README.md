# If you know who trades next, do you earn anything?

Muni Toke and Yoshida (2020), [Analyzing order flows in limit order books with ratios of Cox-type
intensities](https://doi.org/10.1080/14697688.2019.1637927), *Quantitative Finance* 20(1), 81–98. We read the last [arXiv
version](https://arxiv.org/abs/1805.06682) (v3, August 2019), not the typeset article. No code of the authors was found.

> **Summary.** The paper forecasts from the order book and the last order whether the next market order will buy or sell. In Paris stocks it is right
> in about 85% of the cases. Those data are not public. In eight crypto futures, from 2023 to 2026, the model is right in 73.4% of the cases. That is
> only 1.85 points more than simply repeating the last side, and in Bitcoin and Ether the book adds nothing visible. Being right does not pay: even
> when the model is more than 90% sure, the price moves on average only 2.6 hundredths of 1% in the forecast direction, and a round trip (opening a
> position and closing it again) costs 22.5. So the forecast cannot be traded at a profit. Two groups lose: the owners of offers that stand in front
> of the expected order, and everybody who follows the forecast.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  |  | 2023-06 to 2026-12 |
| **Ratio model of book and last side, hits above repeating the last side**, percentage points | 3.00 (10.8)\* | 1.85 (12.0)\* |
| … above the best simple rule of the morning (same side, other side, longer queue), percentage points | 3.00 (11.3)\* | 1.14 (8.9)\* |
| When the side changes: ratio model with flow, hits above the Hawkes model, percentage points | 13.0 | 2.20 (1.5) |
| Price move with an expected order, less that with an unexpected one, 10 s later, basis points |  | 1.34 (11.0)\* |
| Taker who follows a strong forecast for 10 s, 0.1 s late, at mid-prices, basis points per round trip |  | 0.72 (22.0)\* |
| … the same after trading costs |  | −21.7 (−12.0)\* |
| Change per year of that gain, % of the average |  | −0.36 (−0.1) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 62% (95% interval 49% to 74%). Another market or period is used, so a difference may come from the market and not from time.

![Ratio model of book and last side, hits above repeating the last side over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `579763b` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**The side of the next market order can be forecast from the book and the last order, without knowing how busy the market is.** Buyers and sellers
arrive with intensities (expected orders per second) that share one unknown factor, the activity of the market. In their ratio this factor cancels,
and a simple logit model (the standard formula for the probability of one of two outcomes) remains. Its inputs are the imbalance (which of the two
best queues is longer), the side of the last order, and that side again when the spread, the gap between best bid and best ask, is wide.

The authors learn on one day and forecast the next, for 36 Paris stocks in 2015. Repeating the last side is right in "more than 80%" of the cases,
their model in "about 85%". Recent flow, taken from Hawkes models (each order raises the chance of more orders for a moment), adds a bit more than 2.5
points. When the side changes, which happens at about one order in five, the model with flow beats the best Hawkes model by more than 13 points
(section 6). They do not ask what a correct forecast (a *hit*) earns; they call the test "a theoretical exercise" (page 24).

## Reproduction

**The two ratio models come out on top again, but with far fewer hits: 67.1% instead of 84.5%.** The Paris data are not public. We use the eight USDT
perpetuals of Bybit that our order-book studies share (futures without an expiry date, settled in the dollar token USDT), on ten development days
(January to June 2023). The models learn from midnight to noon and are judged from 12:05 on.

<!-- table models: Forecast, Paper %, Development %, Bitcoin in development %, Paper at side changes %, Development at side changes % -->
| Forecast | Paper % | Development % | Bitcoin in development % | Paper at side changes % | Development at side changes % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same side as the last order | 81.5 | 61.9 | 61.9 | 0.00 | 0.00 |
| … if every fill were an order of its own |  | 82.0 | 85.4 |  |  |
| Side of the longer queue | 76.6 | 61.5 | 59.0 | 72.4 | 57.4 |
| Best simple rule of the morning |  | 65.2 | 62.3 |  | 37.5 |
| Hawkes model | 78.0 | 60.5 | 61.9 | 37.2 | 36.2 |
| Ratio model: flow | 77.7 | 60.9 | 61.6 | 37.9 | 43.0 |
| Ratio model: book, last side | 84.5 | 67.1 | 62.5 | 37.7 | 43.6 |
| … with the books of other orders |  | 63.5 | 61.9 |  | 17.2 |
| … learned 15 days earlier |  | 65.5 | 61.8 |  | 43.5 |
| Ratio model: book, last side, flow | 87.0 | 69.1 | 63.9 | 52.4 | 55.2 |
<!-- /table -->

*The paper's columns are our reading of the marks in its Figures 8 and 9, averaged over the stocks.*

- **Gain over the last side:** 5.3 points on average, 3.0 in the paper, but only 0.6 in Bitcoin.
- **Part of it does not come from the book.** In XRP the side repeats in only 46% of the cases, and a model that learns "now the other side" beats "the
  same side again". So the second effect compares with the best of three rules, chosen in the morning: same side, other side, longer queue. That leaves
  1.9 points, and 0.2 in Bitcoin.
- **Side changes.** The model with flow is right in 55% of them, the Hawkes model in 36%. This alone shows no skill: the rule "always the other side"
  is right in all of them.
- **Why fewer hits.** In our data the same side follows less often. Like us, the authors join fills at one price into one order ([Muni Toke
  2016](https://arxiv.org/abs/1604.02759)). Our book also misses what happens within 0.1 second.

## After the sample

**The book also helps on the later days, but not in Bitcoin and Ether.** On 86 days from June 2023 to December 2026 the ratio model names the right
side in 73.4% of the cases, 1.85 points more than "the same side again" (interval 1.48 to 2.21; 3.0 in the paper) and 1.14 more than the best simple
rule of the morning. The verdict *present* says that this is above zero in another market. It does not say that the effect lasted, because all our
days come after the article.

- **Not everywhere** ([by contract](results/contracts.csv)). Compared with the best simple rule, the book adds 0.60 to 2.80 points in the six smaller
  contracts, whose price step (the smallest possible price change) averages about one basis point (a hundredth of a percent) or more. It adds nothing
  in Bitcoin (−0.03) and Ether (0.01), whose step is far finer. *These two are also the busiest: the step may not be the reason.* In Bitcoin only the
  recent flow helps: 75.7% instead of 73.7%. Almost half of the 1.85 comes from one contract, ENJ (6.65 points more than repeating the last side).
- **The simple rule became better.** The same side came again in 61.9% of the cases on the development days and in 71.5% later. Most of the rise had
  come by early 2024 ([by half-year](results/calendar.csv)). It also appears when every fill counts as an order of its own: 82.0% became 88.9%.
- **Side changes.** The model with flow is 2.2 points ahead of the Hawkes model (over 13 in the paper). The t-value, the estimate divided by its
  standard error, is 1.5; from about 2 on, chance is an unlikely explanation. We call this effect *absent*: it is less than half of the published
  size, and perhaps nothing.

The figure shows no steady fall, but each point holds only about a dozen days, and three of the seven intervals include zero.

## Can it be traded?

**No: the move after the order is too small for the costs. The reason is not a lack of data.** The authors propose no strategy. We test the simplest
one: whenever the model with flow is surer than it was in nine tenths of the time on the four sampled days before, trade 10,000 dollars with a market
order, 0.1 second late, and hold for 10 seconds. At mid-prices, halfway between best bid and best ask, that gains 0.72 basis points (t = 22). After
the cost of walking through the book (one order may use up several price levels) and two [fees](../../catalogue/fees.csv) of a regular client it loses
21.7, or 14.6 with the best public fee ([table](results/delay.csv)).

<!-- table worth -->
| Probability of the model | Contracts | Share of the orders % | Hits % | Price with the forecast after a hit, bp | Price against it after a miss, bp | On average, bp | Cost of a round trip, bp | Hits needed % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 to 60% | 8 | 32.3 | 54.6 | 1.66 | 1.34 | 0.31 | 22.5 | 795 |
| 60 to 70% | 8 | 29.9 | 64.7 | 2.02 | 1.00 | 0.97 | 22.5 | 780 |
| 70 to 80% | 8 | 21.9 | 74.9 | 2.27 | 0.67 | 1.54 | 22.5 | 790 |
| 80 to 90% | 8 | 11.3 | 82.2 | 2.49 | 0.39 | 2.01 | 22.5 | 796 |
| 90% or more | 8 | 4.56 | 90.8 | 2.79 | −0.34 | 2.57 | 22.5 | 903 |
<!-- /table -->

*Only orders with no other order since the last book that we see; prices 10 seconds after that book; averages of eight contracts. Nobody knows this
moment in advance, so the table flatters whoever follows the forecast. Where more than 100% hits are needed, no forecast is good enough.*

- **The cheapest contract does not help.** In Bitcoin the follower gains 0.30 basis points at mid-prices, keeps 0.23 after the cost of the book and
  loses 10.8 after fees.
- **Thin contracts cost most.** In ROSE and ENJ the book alone takes more than 35 basis points from an order of this size.
- **Holding longer does not help.** At no horizon up to an hour is the average move after such a forecast above 1.08 basis points
  ([table](results/horizon.csv)).
- **The skill is short-lived** ([table](results/ages.csv)). With everything up to the order the full model names the right side in 76.6% of the cases;
  from a book one second old, in 57.7%. The rule "same side" falls as well, from 71.5% to 54.7%. So it is mostly the information about the last order
  that gets old.

## Who pays

**In the authors' view.** They do not say.

**In the data** it is whoever left a quote standing in front of an *expected* order. If the price were fair and the forecast right more often than
not, the unexpected orders would move the price more (see below). Here the expected ones move it more, by 1.34 basis points (t = 11), on average in
each of the eight contracts. At the price really paid, the owner of the quote lost to an expected order in all eight, from 0.17 basis points in XRP to
1.97 in ROSE; in Bitcoin they lost 0.55 to an expected order and gained 0.18 from an unexpected one. This is *evidence*, per order, before the maker's
fee, for the first order after a book; whether the losses of single contracts could be chance was not tested. Three causes fit: quotes slower than the
signal; a coarse step that holds the mid-price away from the fair one (not in Bitcoin, whose step is too fine); quotes that had moved within the 0.1
second that our book does not show. The last cause can raise the 1.34, but not the losses at the price paid. The other side does not win either: a
regular client who sends the order pays the exchange more than they gain.

**Why they accept it.**
- *Withdrawing hardly helps.* We simulated orders that wait on both sides of the book for 10 seconds. Those that the model does not expect to be hit
  lose less per fill, but they lose too (*evidence*):

<!-- table quotes: Waiting orders, Filled at the end of the queue %, Filled: front, Filled: back -->
| Waiting orders | Filled at the end of the queue % | Filled: front | Filled: back |
| --- | ---: | ---: | ---: |
| Both sides, always | 43.8 | −0.94 | −1.69 |
| On the side that the model expects to be hit | 48.7 | −1.13 | −1.76 |
| On the other side | 38.8 | −0.70 | −1.59 |
| Expected with 80% or more | 49.4 | −1.41 | −1.87 |
| … and the other side then | 41.8 | −0.74 | −1.48 |
<!-- /table -->

  *Profit in basis points per fill before fees, 10 seconds later, for the first and the last place in the queue. At the end of the queue fewer than
  half of the orders are filled, so the loss per order sent is smaller.*
- *The warning comes late*, a moment before the order (*hypothesis*).
- *They have to trade anyway.* For somebody who has to trade, waiting first is [20% to 30% cheaper](../realized-spread-term) than hurrying, according
  to our simulated orders. *How many makers are in this position, we do not know.*

**What changed.** The gain itself did not visibly change: at mid-prices the follower's gain shows no trend (−0.4% a year, t = −0.1), but the interval,
−10% to 10%, could hide a slow one. *Luck* hardly explains the gain (t = 22). We see no sign that *readers* of the paper wore it out. *Costs* were
always too high. The *losers* are still there: expected orders moved the price more than unexpected ones in every half-year. We cannot tell why we
find less than the paper: the market, the years and our slower book all differ. These things did change:
- *Longer runs of one side.* In [London](https://arxiv.org/abs/1108.1632) and [Tokyo](https://arxiv.org/abs/2301.13505) (we read only the abstracts)
  such runs come mostly from large orders that are cut into pieces. *That more orders have been cut on Bybit since 2023 is a hypothesis.*
- *Finer steps, measured against the price.* ETC had a coarse step on all ten development days and on 40% of the later ones. *That this took away part
  of the gain is a hypothesis*; in Nasdaq stocks the queues say more about the next price move where the step is
  [large](https://arxiv.org/abs/1512.03492) (abstract only).
- *Thinner books in small contracts.* After the cost of the book, but before fees, the follower lost 11.2 basis points in ROSE on the development days
  and 36.1 later; in ETC they lost 3.3 and then 6.8.
- *Fees.* The best public fee for a market order fell from 3 basis points in March 2023 to 1.25 in December 2026, which is still more than the
  follower gains.

## What Lean proves

[`NextTradeSign.lean`](NextTradeSign.lean) proves why the forecast can be learned, and why being right is not yet a gain.

- **The activity cancels** (`first_order`, `truth_wins`). While book and last side stay the same, the chance that the next order is a buyer is the
  ratio of the model, whatever the activity does. If the orders follow the model, no parameters have a higher likelihood on average than the true
  ones, and if no signal repeats what the others say, only parameters that give the same ratios reach the same average. This is the core of the
  paper's Theorem 3.1, for any number of order kinds and signals. *What real markets may violate:* the assumption that both sides share one activity.
  News may bring buyers alone.
- **A model gains only by contradicting the rule** (`gain_over_rule`). Where both name the same side, the model adds nothing.
- **A fair price charges the misses** (`fair_price_charges_misses`). If nothing that the model knows foretells the price, the moves with the forecast
  after its hits and the moves against it after its misses have the same sum. With three hits in four, the price therefore goes three times as far
  after a miss. *What real markets violate:* the fair price, as our numbers show.
- **When the follower gains** (`taker_gains_iff`): exactly when the share of hits exceeds (*b* + cost) / (*a* + *b*), if *a* + *b* is positive; *a* is the
  average move with the forecast after a hit, *b* the one against it after a miss.

**What went wrong.** [`NextTradeSignOutcome.lean`](NextTradeSignOutcome.lean) asks who can use such a forecast, for any distribution of moves.

- **Not the follower** (`always_right_still_loses`). They lose at least the cost minus the move after a hit, however often they are right. *Assumed:*
  a miss does not bring them more than a hit, as in our data. With our averages at 10 seconds for forecasts that are at least 90% sure, they lose more
  than 19.7 basis points per round trip, even with 100% hits.
- **Perhaps somebody who has to trade anyway** (`cost_drops_out`). Suppose that they wait only when the forecast names the other side. The cost drops
  out if it is the same now and a little later. Compare this trader with one who always trades at once and with one who always waits: the two savings
  add up to what the follower gains before costs. For forecasts that are 70% to 80% sure, the follower would need 790% hits, which is impossible.
  Whoever has to trade anyway needs fewer than 23% to beat the average of the two habits, and 74.9% are hits. *Not shown:* that the cost stays the
  same, and that this trader can act at the moment before the order, from which these moves are counted. [Another study](../execution-timing) measures
  such a client.
- **Not the maker who withdraws quotes** (`some_class_must_earn`). A forecast turns their loss into a gain exactly when at least one of the classes of
  quotes that it tells apart earns money. Both of our classes lose, so a rule that looks only at the expected side loses at least 0.69 basis points
  per fill at the front of the queue and 1.59 at the back (`three_traders`). *Assumed:* the quotes that stay are filled as before. A finer forecast
  could still find a class that earns.

For a trader, the question is not how often a model is right, but how far the price goes after a hit, compared with the cost of the book and two fees.

## Deviations and limits

- **Another market, other years:** fewer hits do not refute the paper.
- **Learning:** our models learn on the first half of the same day, because our days are 15 days apart.
- **Hawkes models**: only the version without cross effects, the better one in the paper.
- **The queue is not seen.** We do not know the place of an order in it, and a newcomer can count only on the last one.
- **Not done:** a test on Binance's best quotes at every change, without the gap of 0.1 second.
- **Known when the design was written:** in two reports that were already opened (market making with imbalance, negative drift), makers at the end of
  the queue lost about 2 basis points per fill on later days. No choice in the design rests on this.
- **Changed before the opening:** a draft measured who pays by the loss after the spread; the final design uses the move of the price, as in the
  theorem.
- **What could overturn the result:** a book without gaps could raise the hits, but only longer moves or far lower costs could make it pay to follow
  the forecast.
