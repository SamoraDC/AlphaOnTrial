# If you know who trades next, do you earn anything?

Muni Toke and Yoshida (2020), [Analyzing order flows in limit order books with ratios of Cox-type
intensities](https://doi.org/10.1080/14697688.2019.1637927), *Quantitative Finance* 20(1), 81–98. We read the last [arXiv
version](https://arxiv.org/abs/1805.06682) (v3, August 2019), not the typeset article. No code of the authors was found.

> **Summary.** The paper guesses whether the next market order will buy or sell, from the order book and the last order: right in about 85% of the
> cases in Paris stocks. Those data are not public; in eight crypto futures, from 2023 to 2026, the model is right in 73.4%, only 1.85 points more
> than repeating the last side, and in Bitcoin and Ether the book adds nothing visible. Being right does not pay: even when the model is more than
> 90% sure, the price moves on average 2.6 hundredths of 1% the right way, and a round trip costs 22.5. The losers are the owner of the offer
> standing in front of the expected order, and also whoever follows the forecast.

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

Data: 1536 public files, addresses and hashes in `results/results.json`. The design was public in commit `579763b` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**The side of the next market order can be forecast from the book and the last order, without knowing how busy the market is.** Buyers and sellers
arrive with intensities that share one unknown factor, the activity of the market. In their ratio it cancels, and a simple logit model remains. Its
inputs: the imbalance (which of the two best queues is longer), the side of the last order, and that side again when the spread is wide.

The authors learn on one day and forecast the next, for 36 Paris stocks in 2015. The last side is right in "more than 80%" of the cases, their
model in "about 85%". Recent flow, taken from Hawkes models (each order raises the chance of more orders for a moment), adds a bit more than 2.5 points.
When the side changes, about one order in five, the model with flow beats the best Hawkes model by more than 13 (section 6). What a hit earns they do not
ask; they call the test "a theoretical exercise" (page 24).

## Reproduction

**The two ratio models come out on top again, but with far fewer hits: 67.1% and not 84.5%.** The Paris data are not public; we use the eight USDT
perpetuals of Bybit shared by our order-book studies, on ten development days (January to June 2023). The models learn from midnight to noon and are
judged from 12:05 on.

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
- **Side changes.** 55% named, 36% by the Hawkes model. This shows no skill: "always the other side" names all.
- **Why fewer hits.** Our sides repeat less. The authors too join fills at one price ([Muni Toke 2016](https://arxiv.org/abs/1604.02759)). Our
  book also misses what happens within 0.1 second.

## After the sample

**The book also helps on the later days, but not in Bitcoin and Ether.** On 86 days from June 2023 to December 2026 the ratio model names 73.4% of the
sides, 1.85 points more than "the same side again" (interval 1.48 to 2.21; 3.0 in the paper) and 1.14 more than the best simple rule of the morning.
*Present* says that this is above zero in another market, not that it lasted: all our days come after the article.

- **Not everywhere** ([by contract](results/contracts.csv)). Above the best simple rule the book adds 0.60 to 2.80 points in the six smaller contracts,
  whose price step averages about one basis point (a hundredth of a percent) or more, and nothing in Bitcoin (−0.03) and Ether (0.01), whose step is far
  finer. *These two are also the busiest: the step may not be the reason.* In Bitcoin only the recent flow helps: 75.7% instead of 73.7%.
  Almost half of the 1.85 comes from one contract, ENJ (6.65 points over the last side).
- **The simple rule became better.** The same side came again in 61.9% of the cases on the development days and in 71.5% later. Most of the rise came by
  early 2024 ([by half-year](results/calendar.csv)). It is there too when every fill
  counts as an order of its own: 82.0% became 88.9%.
- **Side changes.** The model with flow is 2.2 points ahead of the Hawkes model (t = 1.5; over 13 in the paper). *Absent*: less than half of the
  published size, and perhaps nothing.

The figure shows no steady fall, but each point holds only about a dozen days, and three of the seven intervals include zero.

## Can it be traded?

**No: the move after the order is too small for the costs. Data are not lacking.** The authors propose no strategy. The simplest: when the model with flow
is surer than in nine tenths of the time (on the four sampled days before), trade 10,000 dollars at the market, 0.1 second late, and hold for 10 seconds.
That gains 0.72 basis points at mid-prices (t = 22) and loses 21.7 after the book and two [fees](../../catalogue/fees.csv) of a regular client, 14.6 with
the best public fee ([table](results/delay.csv)).

<!-- table worth -->
| Probability of the model | Contracts | Share of the orders % | Hits % | Price with the forecast after a hit, bp | Price against it after a miss, bp | On average, bp | Cost of a round trip, bp | Hits needed % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 to 60% | 8 | 32.3 | 54.6 | 1.66 | 1.34 | 0.31 | 22.5 | 795 |
| 60 to 70% | 8 | 29.9 | 64.7 | 2.02 | 1.00 | 0.97 | 22.5 | 780 |
| 70 to 80% | 8 | 21.9 | 74.9 | 2.27 | 0.67 | 1.54 | 22.5 | 790 |
| 80 to 90% | 8 | 11.3 | 82.2 | 2.49 | 0.39 | 2.01 | 22.5 | 796 |
| 90% or more | 8 | 4.56 | 90.8 | 2.79 | −0.34 | 2.57 | 22.5 | 903 |
<!-- /table -->

*Orders with no other order since the last book, 10 seconds after that book, averages of eight contracts. Nobody knows this moment in advance, which
flatters the follower. Above 100% no forecast is enough.*

- **The cheapest contract does not help.** In Bitcoin the follower gains 0.30, keeps 0.23 after the book and loses 10.8 after fees.
- **Thin contracts cost most.** In ROSE and ENJ the book alone takes more than 35 from an order of this size.
- **Holding longer does not help.** Up to an hour the average move after such a forecast is never above 1.08 ([table](results/horizon.csv)).
- **The skill is short-lived** ([table](results/ages.csv)). With everything up to the order the full model names 76.6%; from a book one second old, 57.7%.
  The rule "same side" falls as well, from 71.5% to 54.7%: mostly it is the last order that gets old.

## Who pays

**In the authors' view.** They do not say.

**In the data** it is whoever left a quote standing in front of an *expected* order. If the price were fair and the forecast right more often than not, the
unexpected orders would move the price more (see below). Here the expected ones move it more, by 1.34 basis points (t = 11), on average in each of the eight
contracts. At the price really paid, the owner of the quote lost to an expected order in all eight, from 0.17 in XRP to 1.97 in ROSE; in Bitcoin they lost
0.55, and kept 0.18 from an unexpected one. *Evidence*, per order, before the maker's fee, for the first order after a book; the losses by contract were not
tested. Three causes fit: quotes slower than the signal; a coarse step that holds the mid-price away from the fair one (not in Bitcoin, whose step is too
fine); quotes that had moved within the 0.1 second that our book does not show. The last can raise the 1.34, not the losses at the price paid. A regular client
who sends the order pays the exchange more than they gain.

**Why they accept it.**
- *Withdrawing hardly helps.* Of our simulated orders, on both sides of the book for 10 seconds, those that the model does not expect to be hit lose less
  per fill, but they lose too (*evidence*):

<!-- table quotes: Waiting orders, Filled at the end of the queue %, Filled: front, Filled: back -->
| Waiting orders | Filled at the end of the queue % | Filled: front | Filled: back |
| --- | ---: | ---: | ---: |
| Both sides, always | 43.8 | −0.94 | −1.69 |
| On the side that the model expects to be hit | 48.7 | −1.13 | −1.76 |
| On the other side | 38.8 | −0.70 | −1.59 |
| Expected with 80% or more | 49.4 | −1.41 | −1.87 |
| … and the other side then | 41.8 | −0.74 | −1.48 |
<!-- /table -->

  *Basis points per fill before fees, 10 seconds later, first and last in the queue. Less than half are filled at the end, so an order sent loses less.*
- *The warning comes late*, a moment before the order (*hypothesis*).
- *They have to trade anyway.* For them waiting first is [20% to 30% cheaper](../realized-spread-term) than hurrying, by our simulated orders. *How many are, we
  do not know.*

**What changed.** Not the prize: the follower's gain at mid-prices shows no trend (−0.4% a year, t = −0.1), but the interval, −10% to 10%, could hide a slow one.
*Luck* hardly explains it (t = 22). *Readers* who wear it out are not seen. *Costs* were always too high. The *losers* are still there: expected orders moved
the price more in every half-year. Why we find less than the paper (market, years, slower book) we cannot tell. What did move:
- *Longer runs of one side.* In [London](https://arxiv.org/abs/1108.1632) and [Tokyo](https://arxiv.org/abs/2301.13505) (abstracts) such runs come mostly from
  large orders cut into pieces. *That more orders are cut on Bybit since 2023 is a hypothesis.*
- *Finer steps, measured against the price.* ETC had a coarse step on all ten development days and on 40% of the later ones. *That this took part of the
  gain is a hypothesis*; in Nasdaq stocks the queues tell more about the next price move where the step is
  [large](https://arxiv.org/abs/1512.03492) (abstract).
- *Thinner books in small contracts.* After the book, before fees, the follower lost 11.2 in ROSE on the development days and 36.1 later; in ETC 3.3 and 6.8.
- *Fees.* The best public fee for a market order fell from 3 in March 2023 to 1.25 in December 2026, still more than the follower gains.

## What Lean proves

[`NextTradeSign.lean`](NextTradeSign.lean) proves why the forecast can be learned, and why being right is not yet a gain.

- **The activity cancels** (`first_order`, `truth_wins`). While book and last side stay the same, the chance that the next order is a buyer is the
  ratio of the model, whatever the activity does. No parameters have a higher likelihood than the true ones, and only those that give the same ratios share
  it: the core of the paper's Theorem 3.1, for any number of order kinds and signals. *What markets break:* one activity common to both sides. News may
  bring buyers alone.
- **A model gains only by contradicting the rule** (`gain_over_rule`).
- **A fair price charges the misses** (`fair_price_charges_misses`). If nothing that the model knows foretells the price, the moves after its hits and after
  its misses have the same sum: with three hits in four, the price goes three times as far after a miss. *What markets break:* the fair price, as our
  numbers show.
- **When the follower gains** (`taker_gains_iff`): exactly when the share of hits exceeds (*b* + cost) / (*a* + *b*), if *a* + *b* is positive; *a* is the
  average move with the forecast after a hit, *b* the one against it after a miss.

**What went wrong.** [`NextTradeSignOutcome.lean`](NextTradeSignOutcome.lean) asks who can use such a forecast, for any distribution of moves.

- **Not the follower** (`always_right_still_loses`). They lose at least the cost less the move after a hit, however often they are right.
  *Assumed:* a miss does not bring them more than a hit, as in our data. At 10 seconds, with our averages for forecasts at least 90% sure, they lose more
  than 19.7 basis points a round trip, even with 100% hits.
- **Perhaps somebody who has to trade anyway** (`cost_drops_out`). The cost drops out if it is the same now and a little later. Their savings against
  trading at once and against waiting add up to what the follower gains before costs. For forecasts 70% to 80% sure the follower needs 790%
  hits; they need fewer than 23% to beat the average of the two habits; 74.9% are hits. *Not shown:* that the cost stays the same, and that they can act at
  the moment before the order, from which these moves are counted. [Another study](../execution-timing) measures such a client.
- **Not the maker who withdraws quotes** (`some_class_must_earn`). A forecast saves them exactly when one of the classes that it tells apart earns. Both of
  ours lose, so a rule that looks only at the expected side loses at least 0.69 a fill at the front and 1.59 at the back (`three_traders`).
  *Assumed:* the quotes that stay are filled as before. A finer forecast could still find a class that earns.

For a trader: ask not how often a model is right, but how far the price goes after a hit, against the book and two fees.

## Deviations and limits

- **Another market, other years:** fewer hits do not refute the paper.
- **Learning** on the first half of the same day, because our days are 15 days apart.
- **Hawkes models**: only the version without cross effects, the better one in the paper.
- **The queue is not seen.** A newcomer can count only on its end.
- **Not done:** a test on Binance's best quotes at every change, without the gap of 0.1 second.
- **Known when the design was written:** in two opened reports (market making with imbalance, negative drift) makers at the end of the queue lost about 2
  basis points per fill on later days. No choice rests on it.
- **Changed before the opening:** a draft tested who pays by the loss after the spread; now it is the move of the price, as in the theorem.
- **What could overturn the result:** a book without gaps could raise the hits, but only longer moves or far lower costs could pay the follower.
