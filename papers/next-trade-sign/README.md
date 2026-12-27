# If you know which side trades next, can you make money?

Muni Toke and Yoshida (2020), [Analyzing order flows in limit order books with ratios of Cox-type
intensities](https://doi.org/10.1080/14697688.2019.1637927), *Quantitative Finance* 20(1), 81–98. We read the last [arXiv
version](https://arxiv.org/abs/1805.06682) (v3, August 2019), not the typeset article, and found no code by the authors.

> **Summary.** Knowing whether the next market order will buy or sell is worth very little. Even when the paper's model is more than 90% sure, the
> price goes only 2.6 basis points its way on average, and a round trip costs 22.5. The model itself works. It reads the order book and the last
> order, and on eight crypto futures from 2023 to 2026 it names the right side in 73.4% of the cases (about 85% in the paper's Paris stocks, whose
> data aren't public). But simply repeating the last side gets within 1.85 points of that, and in Bitcoin and Ether the book adds nothing that we can
> see. Makers whose quotes stand in front of an expected order lose, and so does any trader who follows the forecast, because the exchange charges
> more than the move brings.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 62% of the published one (95% interval 49% to 74%). It comes from another market or period, so a difference need not be decay.

![Ratio model of book and last side, hits above repeating the last side over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`579763b`](https://github.com/SamoraDC/AlphaOnTrial/blob/579763bd00/papers/next-trade-sign/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

To predict whether the next market order will buy or sell, you don't need to know how busy the market is. Buyers and sellers arrive with intensities
(expected orders per second) that share one unknown factor, the activity of the market. In the ratio of the two this factor cancels, and a simple
logit model remains. Its inputs are the imbalance of the two best queues, the side of the last order, and that side again when the spread is wide.

The authors learn on one day and predict the next, for 36 Paris stocks in 2015. Repeating the last side is right in "more than 80%" of the cases,
their model in "about 85%". Recent flow, taken from Hawkes models in which each order raises the chance of more orders for a moment, adds a bit more
than 2.5 points. At about one order in five the side changes, and there the model with flow beats the best Hawkes model by more than 13 points
(section 6). The paper doesn't ask what a correct forecast, a *hit*, would earn. It calls the test "a theoretical exercise" (page 24).

## Reproduction

Once more the two ratio models that read the book come out on top, but they are right far less often. Without flow it is 67.1% of the cases instead of
84.5%.

The Paris data aren't public, so we use the eight USDT perpetuals of Bybit that our order book studies share ([days and
contracts](../../docs/EXCHANGES.md#days-contracts-and-orders)). The numbers in this section come from the ten development days, January to June 2023.
The models learn from midnight to noon and are judged from 12:05 on.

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

The difference begins with the simplest rule. In our data the same side follows less often, although we join fills at one price into one order just as
the authors do ([Muni Toke 2016](https://arxiv.org/abs/1604.02759)). Our book also misses what happens within 0.1 second.

Measured against this rule, the model gains 5.3 points here and 3.0 in the paper. But in Bitcoin it is only 0.6, and part of the 5.3 doesn't come from
the book at all. In XRP the side repeats in only 46% of the cases, so a model that learns "now the other side" already beats "the same side again".
That is why our second effect takes the best of three rules as its opponent, chosen in the morning: same side, other side, longer queue. Against that
one, 1.9 points are left, and 0.2 in Bitcoin.

When the side changes, the model with flow is right in 55% of the cases and the Hawkes model in 36%. This alone shows no skill, since the rule "always
the other side" is right in all of them.

## After the sample

The book also helps on the 86 later days, from June 2023 to December 2026. The ratio model names the right side in 73.4% of the cases, 1.85 points
more than repeating the last side (interval 1.48 to 2.21) and 1.14 more than the best simple rule of the morning, against 3.0 for both in the paper.
We can't tell why we find less, because the market, the years and our slower book all differ. Nor does this show that the effect lasted, since all our
days come after the article.

It doesn't help everywhere ([by contract](results/contracts.csv)). Against the best simple rule the book adds 0.60 to 2.80 points in the six smaller
contracts, but nothing in Bitcoin (−0.03) and Ether (0.01). In Bitcoin only the recent flow helps, with 75.7% instead of 73.7%. And almost half of the
1.85 comes from a single contract, ENJ, where the model is 6.65 points ahead of the last side.

The price step could be the reason. It averages about one basis point or more in the six smaller contracts and is far finer in the other two. But
Bitcoin and Ether are also the busiest, so it may not be the step. Steps have also become finer against the price: ETC had a coarse one, of at least
one basis point, on all ten development days and on only 40% of the later ones. That this took away part of the gain is a hypothesis. Another study
finds for Nasdaq stocks that the queues say more about the next price move where the step is [large](https://arxiv.org/abs/1512.03492) (abstract
only).

Meanwhile the simple rule became better. The same side came again in 61.9% of the cases on the development days and in 71.5% later, and most of this
rise had come by early 2024 ([by half-year](results/calendar.csv)). It also appears when every fill counts as an order of its own, where 82.0% became
88.9%. In [London](https://arxiv.org/abs/1108.1632) and [Tokyo](https://arxiv.org/abs/2301.13505) such runs of one side come mostly from large orders
that are cut into pieces (we read only the abstracts). That more orders have been cut on Bybit since 2023 is only a guess.

When the side changes, the model with flow is 2.2 points ahead of the Hawkes model, against more than 13 in the paper. With t = 1.5 even this could be
chance. We call the effect *absent*, because it is less than half of the published size and perhaps nothing.

The figure shows no steady fall in the main effect. But each point holds only about a dozen days, and three of the seven intervals include zero.

## Can it be traded?

The authors propose no strategy, so we test the simplest one. Whenever the model with flow is surer than it was in nine tenths of the time on the four
sampled days before, we trade 10,000 dollars with a market order, 0.1 second late, and hold for 10 seconds. At mid-prices this gains 0.72 basis
points, and luck hardly explains that (t = 22). But after walking through the book and paying two regular [fees](../../catalogue/fees.csv) the trade
loses 21.7, or 14.6 with the best public fee ([table](results/delay.csv)).

More hits wouldn't save it, because the move itself is too small:

<!-- table worth -->
| Probability of the model | Contracts | Share of the orders % | Hits % | Price with the forecast after a hit, bp | Price against it after a miss, bp | On average, bp | Cost of a round trip, bp | Hits needed % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 to 60% | 8 | 32.3 | 54.6 | 1.66 | 1.34 | 0.31 | 22.5 | 795 |
| 60 to 70% | 8 | 29.9 | 64.7 | 2.02 | 1.00 | 0.97 | 22.5 | 780 |
| 70 to 80% | 8 | 21.9 | 74.9 | 2.27 | 0.67 | 1.54 | 22.5 | 790 |
| 80 to 90% | 8 | 11.3 | 82.2 | 2.49 | 0.39 | 2.01 | 22.5 | 796 |
| 90% or more | 8 | 4.56 | 90.8 | 2.79 | −0.34 | 2.57 | 22.5 | 903 |
<!-- /table -->

*Only orders with no other order since the last book that we see, with prices 10 seconds after that book, averaged over eight contracts. No trader
knows this moment in advance, so the table flatters the follower. Where more than 100% hits are needed, no forecast is good enough.*

Look at the last row. The model is at least 90% sure, 90.8% of these forecasts are hits, and the price goes 2.57 basis points their way on average. To
pay for the round trip, 903% would have to be hits.

Choosing the contract doesn't help. In Bitcoin, the cheapest one, the follower gains 0.30 basis points at mid-prices, keeps 0.23 after the cost of the
book and loses 10.8 after fees. In ROSE and ENJ the book alone takes more than 35 from an order of this size, and the books of small contracts have
become thinner. After the cost of the book, but before fees, the follower lost 11.2 in ROSE on the development days and 36.1 later, and in ETC 3.3 and
then 6.8. Fees did fall, but the best public one for a market order, 1.25 basis points in December 2026, is still more than the follower gains.

Nor does it help to hold longer, because at no horizon up to an hour is the average move after such a forecast above 1.08 basis points
([table](results/horizon.csv)). And the forecast goes stale quickly ([table](results/ages.csv)). With everything up to the order the full model names
the right side in 76.6% of the cases, from a book one second old in 57.7%. The rule "same side" falls too, from 71.5% to 54.7%, so it is mostly the
information about the last order that gets old. A book without gaps could raise the hits, but only longer moves or far lower costs could make it pay
to follow the forecast.

## Who pays

The authors don't say, so this rests on our data alone, and the data point to the maker whose quote stands in front of an *expected* order. If the
price were fair and the forecast right more often than not, the unexpected orders would move the price more (the next section shows why). Instead the
expected ones move it more, by 1.34 basis points (t = 11), on average in each of the eight contracts. At the price really paid, the maker lost to an
expected order in all eight, from 0.17 basis points in XRP to 1.97 in ROSE. In Bitcoin they lost 0.55 to an expected order and gained 0.18 from an
unexpected one. All this is per order, before the maker's fee, for the first order after a book, and we didn't test whether the losses of single
contracts could be chance.

Such quotes may simply be slower than the signal. A coarse step may also hold the mid-price away from the fair one, though not in Bitcoin, whose step
is too fine for that. Or the quotes had already moved within the 0.1 second that our book does not show. This last cause can raise the 1.34, but not
the losses at the price paid.

The taker doesn't win either. A regular client who sends the expected order pays the exchange more than they gain.

Why don't makers just cancel when an order is expected? It would hardly help them. We simulated orders that wait on both sides of the book for 10
seconds, and those that the model does not expect to be hit lose less per fill, but they lose too:

<!-- table quotes: Waiting orders, Filled at the end of the queue %, Filled: front, Filled: back -->
| Waiting orders | Filled at the end of the queue % | Filled: front | Filled: back |
| --- | ---: | ---: | ---: |
| Both sides, always | 43.8 | −0.94 | −1.69 |
| On the side that the model expects to be hit | 48.7 | −1.13 | −1.76 |
| On the other side | 38.8 | −0.70 | −1.59 |
| Expected with 80% or more | 49.4 | −1.41 | −1.87 |
| … and the other side then | 41.8 | −0.74 | −1.48 |
<!-- /table -->

*Profit in basis points per fill before fees, 10 seconds later, for the first and the last place in the queue. At the end of the queue fewer than half
of the orders are filled, so the loss per order sent is smaller.*

The warning may also come too late, only a moment before the order, but that is a hypothesis. And some makers have to trade anyway. For them waiting
first is [20% to 30% cheaper](../realized-spread-term) than hurrying, according to our simulated orders. How many makers are in this position, we
don't know.

Nor do we see much change over the years. Expected orders moved the price more than unexpected ones in every half-year. At mid-prices the follower's
gain has no trend (−0.4% a year), although the interval, −10% to 10%, could hide a slow one. We see no sign that readers of the paper wore it out, and
costs were always too high.

## What Lean proves

A fair price takes back in the misses what it gives in the hits. If nothing that the model knows foretells the price, the moves with the forecast
after its hits and the moves against it after its misses have the same sum. With three hits in four, the price therefore goes three times as far after
a miss (`fair_price_charges_misses`). Real markets violate the assumption of a fair price, as our numbers show.

[`NextTradeSign.lean`](NextTradeSign.lean) proves this, and also why the side can be learned at all. While book and last side stay the same, the
chance that the next order is a buyer is the ratio of the model, whatever the activity does (`first_order`). If the orders follow the model, no
parameters have a higher likelihood on average than the true ones, and if no signal repeats what the others say, only parameters that give the same
ratios reach the same average (`truth_wins`). This is the core of the paper's Theorem 3.1, for any number of order kinds and signals. It assumes that
both sides share one activity, and real markets may violate that too, for example when news brings buyers alone.

A model gains over a rule only by contradicting it (`gain_over_rule`). Where both name the same side, it adds nothing. And a follower gains if, and
only if, the share of hits exceeds (*b* + cost) / (*a* + *b*), where *a* is the average move with the forecast after a hit, *b* the one against it
after a miss, and *a* + *b* is positive (`taker_gains_iff`).

[`NextTradeSignOutcome.lean`](NextTradeSignOutcome.lean) asks who can use such a forecast, for any distribution of moves. The follower can't. However
often they are right, they lose at least the cost minus the move after a hit (`always_right_still_loses`), provided that a miss does not bring them
more than a hit, as in our data. With our averages at 10 seconds for forecasts that are at least 90% sure, they lose more than 19.7 basis points per
round trip, even with 100% hits.

A maker who withdraws quotes doesn't get far either. The forecast turns their loss into a gain exactly when at least one of the classes of quotes that
it tells apart earns money (`some_class_must_earn`). Both of our classes lose, so a rule that looks only at the expected side loses at least 0.69
basis points per fill at the front of the queue and 1.59 at the back (`three_traders`). This assumes that the quotes that stay are filled as before. A
finer forecast could still find a class that earns.

That leaves, perhaps, a client who has to trade anyway and waits only when the forecast names the other side. For them the cost drops out if it is the
same now and a little later (`cost_drops_out`). Compare this client with one who always trades at once and with one who always waits: the two savings
add up to what the follower gains before costs. For forecasts that are 70% to 80% sure, the follower would need 790% hits, which is impossible. The
client needs fewer than 23% to beat the average of the two habits, and 74.9% are hits. We haven't shown that the cost stays the same, or that the
client can act at the moment before the order, from which these moves are counted. [Another study](../execution-timing) measures such a client.

## Deviations and limits

- Known before the design: in two reports that were already opened (market making with imbalance, negative drift), makers at the end of the queue lost
  about 2 basis points per fill on later days. No choice in the design rests on this.
- This is another market in other years, so fewer hits do not refute the paper.
- Our models learn on the first half of the same day and not on the day before, because our days are 15 days apart.
- We don't see the queue. The place of an order in it is unknown, and a newcomer can count only on the last one.
- Of the Hawkes models we use only the version without cross effects, the better one in the paper.
- We did not repeat the test on Binance's best quotes, which are recorded at every change and have no gap of 0.1 second.
- A draft of the design measured who pays by the loss after the spread. Before the opening we changed this to the move of the price, as in the
  theorem.
