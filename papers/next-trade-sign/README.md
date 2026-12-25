# If you know who trades next, do you earn anything?

Muni Toke and Yoshida (2020), [Analyzing order flows in limit order books with ratios of Cox-type
intensities](https://doi.org/10.1080/14697688.2019.1637927), *Quantitative Finance* 20(1), 81–98. We read the last [arXiv
version](https://arxiv.org/abs/1805.06682) (v3, August 2019), not the typeset article. No code of the authors was found (article, arXiv, GitHub, web
search).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  |  |
| **Ratio model of book and last side, hits above repeating the last side**, percentage points | 3.00 (10.8)\* |
| … above the best simple rule of the morning (same side, other side, longer queue), percentage points | 3.00 (11.3)\* |
| When the side changes: ratio model with flow, hits above the Hawkes model, percentage points | 13.0 |
| Price move with an expected order, less that with an unexpected one, 10 s later, basis points |  |
| Taker who follows a strong forecast for 10 s, 0.1 s late, at mid-prices, basis points per round trip |  |
| Change per year of that gain, % of the average |  |

\* the 95% interval excludes “no effect”.

![Ratio model of book and last side, hits above repeating the last side over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

**The side of the next market order can be forecast from the book and the last order, without knowing how busy the market is.** Buyers and sellers
arrive with intensities that share one unknown factor, the activity of the market. In their ratio it cancels, and a simple logit model remains. Its
inputs are the imbalance (which of the two best queues is longer), the side of the last order, and that side again when the spread is wide.

The authors learn on one day and forecast the next, for 36 Paris stocks in 2015, about 54 million trades. Repeating the last side is right in "more
than 80%" of the cases, their model in "about 85%". Recent flow, taken from Hawkes models (each order raises the chance of more orders for a moment),
adds a bit more than 2.5 points. When the side changes, about one order in five, the model with flow beats the best Hawkes model by more than 13
points (section 6).

A market maker would like to know which quote is hit next. What a hit earns the authors do not ask; they call their test "a theoretical
exercise" (page 24).

## Reproduction

**The two ratio models come out on top again, but with far fewer hits: 67.1% and not 84.5%.** The Paris data are not public; we use the eight USDT
perpetuals of Bybit shared by our order-book studies, on ten development days (January to June 2023). The models
learn from midnight to noon and are judged from 12:05 on.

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

- **Gain over the last side.** It is 5.3 points in the average of the contracts, against 3.0 in the paper, but only 0.6 in Bitcoin.
- **Part of it does not come from the book.** In XRP the side repeats in only 46% of the cases, and a model that learns "now the other side" beats
  "the same side again". A placebo with the books of other orders still names 63.5%. So the second effect compares with the best of three rules,
  chosen in the morning: same side, other side, longer queue. That leaves 1.9 points, and 0.2 in Bitcoin.
- **Side changes.** The model with flow names 55% of them, the Hawkes model 36%; the paper has 52% and 37%. Alone this shows no skill: "always the
  other side" names all of them.
- **Why fewer hits.** Our sides repeat less. If every fill counted as an order, "same side again" would be right in 82.0%, almost the paper's 81.5%.
  But that explains little: the authors too join fills at one price ([Muni Toke 2016](https://arxiv.org/abs/1604.02759), named in section 5.1). Our
  book also misses what happens within 0.1 second.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

The authors propose no strategy. The simplest: when the model with flow is surer than in nine tenths of the time (on the four sampled days before),
buy or sell 10,000 dollars at the market, 0.1 second late, and hold for 10 seconds.

## Who pays

**In the authors' view.** They do not say.

**In the data.** TODO after opening

The test is fixed: at a fair price an unexpected order moves the price more than an expected one (see below). If it does not, the mid-price before the
order was not fair. Whether the waiting order also lost more than its half-spread is in `results/contracts.csv`.

**Why they accept it.** TODO after opening

**What changed.** TODO after opening

## What Lean proves

[`NextTradeSign.lean`](NextTradeSign.lean) proves why the forecast can be learned, and why being right is not yet a gain.

- **The activity cancels** (`first_order`, `truth_wins`). While book and last side stay the same, the chance that the next order is a buyer is the
  ratio of the model, whatever the activity does. And whatever the law of signals and activity, no parameters have a higher likelihood than the true
  ones; only those that give the same ratios share it. This is the core of the paper's Theorem 3.1, for any number of order kinds and signals. That a
  finite sample comes close is not proved. *What markets break:* one activity common to both sides. News may bring buyers alone.
- **A model gains only by contradicting the rule** (`gain_over_rule`), and there twice what the true chance of its side exceeds one half. A hit rate
  alone says little.
- **A fair price charges the misses** (`fair_price_charges_misses`). Suppose nothing that the model knows foretells the price. Then the moves after
  its hits and after its misses have the same sum. With three hits in four, the price moves three times as far after a miss. A follower earns nothing
  before costs, and a maker who withdraws the quote expected to be hit withdraws the cheaper one. *What markets break:* the fair price.
  Quotes may be slower than the signal, or a coarse price step holds the mid-price away from it.
- **When the follower gains** (`taker_gains_iff`), fair price or not. Let *a* be the average move with the forecast after a hit and *b* the one
  against it after a miss. If *a* + *b* is positive, the follower gains exactly when the share of hits exceeds (*b* + cost) / (*a* + *b*). If *a* does
  not reach the cost, even a forecast that is always right cannot win (`no_forecast_is_enough`).

For a trader: ask not how often the model is right, but how far the price goes after a hit, 0.1 second late, against the cost of the book and two
fees. On which side a market is, only data can say.

## Deviations and limits

- **Another market, other years:** fewer hits do not refute the paper.
- **Learning** on the first half of the same day, because our days are 15 days apart. The model of the sampled day before names 65.5% instead of
  67.1%.
- **Hawkes models**: only the version without cross effects, the better one in the paper over all orders; at side changes the two are close.
- **Price moves** are measured only for orders with no other order since the last book.
- **The queue is not seen.** A newcomer can count only on its end.
- **Not done:** a test on Binance's best quotes at every change, without the gap of 0.1 second.
- **Known when the design was written.** Two opened reports (market making with imbalance, negative drift) showed that makers at the end of the queue
  lost about 2 basis points per fill on later days. No choice rests on it.
- **Changed before the opening:** a draft tested who pays by the loss after the spread; now it is the move of the price, as in the theorem. Both agree
  on the ten days.
- **What could overturn the result:** a faster feed or far lower fees.
