# If buyers follow buyers, why does the price not trend?

Bouchaud, Gefen, Potters and Wyart (2004), [Fluctuations and response in financial markets: the subtle nature of 'random' price
changes](https://doi.org/10.1080/14697680400000022), *Quantitative Finance* 4(2), 176–190. We read the [open second
version](https://arxiv.org/abs/cond-mat/0307332v2) of August 2003; pages are its pages. We found no code of this paper;
[priceprop](https://github.com/felixpatzelt/priceprop) goes with a [later one](https://arxiv.org/abs/1708.02411).

> **Summary.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  |  | 2023-06 to 2026-12 |
| **Growth of the response over 1,000 trades that the fading of old impact hides**, % of the response with permanent impact | 96.0 | 78.9 (41.0)\* |
| How much too slowly impact fades: βc of a market in balance less β, exponent | 0.060 | 0.0078 (2.4)\* |
| Foreseen of the price move over the next 100 orders: with impact that fades less with impact that stays, points of R² |  | 16.1 (5.4)\* |
| Price move up to the next order after an order on the unlikely side less that after an expected one, basis points |  | 0.065 (4.8)\* |
| Follow the expected side of the next orders for 10 s, 0.1 s late, at mid-prices, basis points per round trip |  | 0.48 (3.6)\* |
| … the same after trading costs |  | −16.3 (−18.4)\* |
| Change per year of that gain, % of the average |  | 17.9 (0.5) |

\* the 95% interval excludes “no effect”.

- Size against the published number: 82% (95% interval 77% to 87%). Another market or period is used, so a difference may come from the market and not from time.

![Growth of the response over 1,000 trades that the fading of old impact hides over time](results/effect.svg)

Data: 1536 public files, addresses and hashes in `results/results.json`. The design was public in commit `0423a13` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**Orders can be foreseen for thousands of trades and prices hardly at all, because the impact of each trade fades at just the right speed.** Buyers
follow buyers: the correlation of the signs (+1 buy, −1 sell) falls so slowly, like ℓ to the power −γ after ℓ trades, that of 1,000 trades of France
Telecom about 50 belong together (p. 13). If each moved the price for good, the average move in the direction of a trade, the *response*, would grow
50 times. It doubles (p. 8).

The answer is a *propagator*: the price is the sum of the impacts of all past trades, and each fades like ℓ to the power −β. At one speed, βc, this
cancels the persistence and the price is a random walk; for pure power laws 2β + γ = 1 (p. 17). With slower fading prices trend, with faster fading
they turn back. France Telecom in 2002 fits β = 0.42, close to βc = 0.38 (p. 18).

## Reproduction

**In another market both halves of the claim are there, but the response grows more than in Paris.** The paper's data are not public: we use
eight crypto futures of Bybit. The table shows ten development days of 2023. A contract counts here with at least 10,000 orders, as many as
France Telecom, on half of the days: all but ROSE and ENJ.

<!-- table match: Number, France Telecom, Its curve by our fit, Development, Development error, Development Bitcoin -->
| Number | France Telecom | Its curve by our fit | Development | Development error | Development Bitcoin |
| --- | ---: | ---: | ---: | ---: | ---: |
| Response after 1,000 trades, times that after one | 2.00 | 2.01 | 3.92 | 0.72 | 11.4 |
| … if impact stayed | 50.0 | 51.0 | 20.6 | 1.71 | 37.5 |
| Hidden by fading, % | 96.0 | 96.0 | 80.5 | 3.04 | 69.6 |
| … in exact balance | 98.0 | 98.0 | 93.7 | 1.09 | 97.3 |
| … with the mid-price of the last book |  |  | 64.3 | 6.43 | 46.7 |
| γ, persistence of the signs | 0.24 | 0.24 | 0.59 | 0.050 | 0.51 |
| β, fading of the impact | 0.42 | 0.44 | 0.35 | 0.017 | 0.37 |
| βc, fading in exact balance | 0.38 | 0.50 | 0.35 | 0.018 | 0.45 |
| βc less β | −0.040 | 0.060 | −0.0058 | 0.012 | 0.084 |
| … without the shift of 20 trades |  | 0.047 | −0.00097 | 0.0087 | 0.073 |
<!-- /table -->
*France Telecom: pages 8, 13 and 18; 96 is our 1 − 2/50 and 98 our 1 − 1/50. Its curve: the power laws of page 18, read by our code. Error: from leaving
out one day at a time.*

- **Fading hides four fifths of the growth.** After 1,000 trades the response is 3.9 times that of the first; if impact stayed it would be 20.6 times.
  By contract 80.5% is hidden.
- **France Telecom's impact faded a little too slowly, and so does Bitcoin's.** The paper's β of 0.42 leans on a shift of 20 trades, its βc of 0.38 on
  endless lags. One fit for both reads 0.44 and 0.50 from its curve: too slow by 0.060, so the response still doubles.
  Bitcoin has 0.084. Our average, −0.006 with an error of 0.012, hides two [groups](results/steps.csv): 0.040 where the price step is below a
  basis point, −0.028 where it is larger and prices turn back, as in the paper (p. 6).
- **Why not test 2β + γ = 1?** Our signs give 2 × 0.348 + 0.585 = 1.28 in exact balance too. So βc comes from the signs by the paper's appendix (p. 26).
- **Out of sample, fading impact forecasts better than impact that stays.** With weights of the morning it foresees −0.60% of the squared price move over
  the next 100 orders of the afternoon, and impact that stays −7.7%: neither beats no forecast. Of the signs, 17.9%
  ([table](results/foreseen_development.csv)).
- **Our books are up to 0.1 second old.** So the price before an order is its first fill less half of the spread. With the paper's rule, the
  mid-price of the last book, 64.3% is hidden.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** traders split large orders so as not to be noticed: they "must dilute their orders and create long range
correlations in the trade signs" (p. 23). Market makers earn the spread and lose what the price then moves against them (equation 26, p. 22). So they
push the price back, but slowly, because some buyers do know something. Few orders foresee enough to pay their cost (p. 25).

**In the data.** TODO after opening

The test: if waiting orders already moved away from the flow that they expect, an order on the unlikely side moves the next price more. If not, they were
too slow and pay. We look one trade ahead, where exact balance and the paper's curve agree; 100 trades later its curve says the opposite, because
expected orders have more followers.

**Why they accept it.** TODO after opening

**What changed.** TODO after opening

## What Lean proves

[`PropagatorResponse.lean`](PropagatorResponse.lean) has the paper's model, for orders that depend on their past in any way and an impact of any shape.

1. **The puzzle and its solution.** Call a market balanced when old trades give back exactly what the expected next order brings. Then nobody who knows the
   past can forecast the next price change, the response is the same after one trade and after any number, and the variances of the price changes add up
   as in a random walk. The reason: only the *surprise* in an order moves the price.
2. **The exponents.** For power laws in continuous time the variance grows in proportion to time exactly when 2β + γ = 1; below 1 it grows faster,
   above 1 more slowly. Every persistence γ below 1 has such a β.
3. **When following pays.** Some rule that knows the past earns money after costs exactly when the best forecast of the *price* is sometimes larger than
   the cost of a round trip. So in balance no rule earns anything on average, even without costs, for
   any holding time. Even if impact never faded, no rule that holds for ℓ trades could earn while ℓ impacts are less than the cost.

**For a trader:** a good forecast of the next order is not one of the price. Ask how many impacts the costs are worth.

**The hypotheses** can hold together: the file shows it. But one trade does not move the price like the next; what orders do not
explain is assumed to be news that nobody foresees, but [the book](../predictable-horizon) foresees a part; and a balance on average can fail at single
moments. That a market is balanced is measured, not proved.

## Deviations and limits

- **Another market:** futures, one day in 15, instead of stocks over a year.
- **Signs only,** not weighted by size; the paper finds the same shape (p. 13). Prices are logarithms.
- **β was chosen by eye there and is a fit here,** from 10 to 1,000 trades with the paper's shift of 20: in XRP and
  DOGE neighbouring orders alternate.
- **No cause is shown.** Only orders of random sign would measure the impact (p. 14).
- **Forecasts are simple:** weighted sums of the last 100 signs, learned before noon UTC.
- **Checked** on [made-up markets](../../tests/papers/test_propagator_response.py): moved only by surprises, a market fades at βc; with permanent
  impact nothing is hidden and no forecast gains from fading.
- **Known when the design was written:** all results of the ten development days; from later days of the same contracts, that a
  ten-second forecast from [the book](../predictable-horizon) gains about one basis point and loses after fees, and that waiting orders lose
  ([realized spreads](../realized-spread-term), [order flow](../order-flow-imbalance)); and that later work doubts such models for large orders.
  None was used for a choice.
- **What could overturn the result:** a forecast that sees from the book when the balance is broken.
