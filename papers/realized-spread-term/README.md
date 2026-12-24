# How long can a market maker hold what he bought?

Conrad and Wahal (2020), [The term structure of liquidity provision](https://doi.org/10.1016/j.jfineco.2019.09.008), *Journal of Financial Economics* 136(1),
239–259. We read the [open working paper](https://conference.nber.org/conf_papers/f90128/f90128.pdf) of September 2016, whose pages and tables we cite, and of the
journal version only the [abstract](https://ideas.repec.org/a/eee/jfinec/v136y2020i1p239-259.html). We searched and found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2010-01 to 2017-12 |
| **What the passive side has left one second after a trade**, basis points of the dollars traded, all contracts together | 1.46 |
| How fast that falls within the first second, basis points per second, average contract | 0.65 (4.6)\* |
| What is left after one second: contracts with coarse price steps minus those with fine ones, basis points |  |
| What is left after one second: every order alike minus every dollar alike, basis points, average contract |  |
| Profit of a filled resting order that is closed one second later, basis points per fill, average contract |  |
| Yearly fall of what is left after one second, basis points per year, all contracts together | 0.13 |

\* the 95% interval excludes “no effect”.

![What the passive side has left one second after a trade over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Whoever leaves an offer in the market and is taken at it earns half of the spread, the gap between the best buying and the best selling price, unless the
price then moves against him. The *realized spread* measures what is left: the distance between the price of a trade and the mid-price some time later, usually
five minutes. The authors take 0.1 second to ten minutes after every trade in US stocks and find a quick fall. One second after the trade 17 basis points (bp,
hundredths of a percent) of the dollars traded were left in 2000, 0.16 in 2012 and 1.46 in 2015 (pp. 10–11; Figure 3 shows only about 0.9 for 2015, we keep the
number of the text). A line through the points gives the moment at which nothing is left: 96 seconds for large stocks in 2000 and 3 in 2015, 128 and 18 for small
ones (p. 4). The journal version has 1.9 bp in 2010 and 1.0 in 2017, after 0.1 second. So a market maker needs speed, and the horizon decides what one finds.

## Reproduction

The quotes of all US stocks are sold, so the number cannot be repeated. We use the same formula (equation 2) on another market: eight futures on
cryptocurrencies at Bybit, contracts without an end date, with every trade and a book every 0.1 second. The ten development days run from January to June
2023. *Fine* and *coarse steps* are two halves of the contracts, sorted every day by the price step against the price; the coarse ones stand in for small stocks.

<!-- table curve: Seconds, Paper, Development days, All together, t, Fine steps, Coarse steps, Every order alike -->
| Seconds | Paper | Development days | All together | t | Fine steps | Coarse steps | Every order alike |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 2.00 | 1.04 | 1.04 |  | 1.75 | 4.16 | 1.87 |
| 0.10 | 1.30 | −0.17 | −0.17 |  | −0.16 | 0.19 | 0.38 |
| 0.20 |  | −0.53 | −0.53 |  | −0.70 | −0.59 | 0.054 |
| 0.50 |  | −0.68 | −0.68 |  | −0.94 | −0.76 | −0.080 |
| 1.00 | 1.46 | −0.73 | −0.73 |  | −0.99 | −0.85 | −0.14 |
| 5.00 |  | −0.68 | −0.68 |  | −1.04 | −0.97 | −0.29 |
| 15.0 |  | −0.68 | −0.68 |  | −1.06 | −1.18 | −0.43 |
| 60.0 |  | −0.79 | −0.79 |  | −0.73 | −1.59 | −0.55 |
| 600 |  | 0.30 | 0.30 |  | 0.18 | −0.35 | −0.087 |
<!-- /table -->
*Basis points. 0 seconds: the effective spread that the trader in a hurry pays. Paper: 2015, working paper (pp. 10–11). The columns after "Development days"
use the later days once they are open; ten days are too few for a t. "All together" adds up dollars, as the paper does; the rest are averages over contracts.
Our book is up to 0.1 second old: horizons below half a second are rough, above all the first, and the effective spread is too high in a hurry.*

- **Same shape, another level.** The curve falls at once, but where stocks had 1.46 bp left after a second, these futures were at −0.73.
- **The fall per second hangs on one point.** Table 2 has 0.65 bp for large and 0.57 for small stocks (2015). We find 0.25 with fine and 0.56 with coarse steps, but only
  0.14 and 0.29 without the unreliable first point (`results/regression.csv`). Only the coarse half has a moment without profit, after 0.85 second.
- **The likely reason is the spread:** in Bitcoin one price step, less than a tenth of a basis point (`results/contracts.csv`). Two markets differ; no decay is shown.

## After the sample

TODO after opening

## Can it be traded?

Two traders can use the curve. **The passive one** leaves a buy and a sell order at the best prices every ten seconds, withdraws them after ten, and closes each
fill after a second. **The follower** stands on the other side: when the market orders of a tenth of a second add up to an unusual amount, he trades in their
direction and holds for 15 seconds, the time in which most of the impact in large stocks happens (abstract). Each order is worth 10,000 dollars and arrives
0.1 second late, at the [fee](../../catalogue/fees.csv) of a client without discount. The data show no queue, so `results/maker.csv` has four answers for a resting
order; the one that counts here puts it behind everybody who was there before. TODO after opening

## Who pays

**In the authors' view.** Traders in a hurry pay the spread, and part of it goes on to those who know more: "Liquidity providers do not earn effective spreads
because of losses to information" (p. 10). As an example of the informed they name fast traders (p. 2). They explain the lower profits by competition in price and
speed (p. 11). Where the price step stops competition in price, more is left: a spread of one cent, the smallest step, adds 3.31 bp in large stocks below 10
dollars (2015, Table 9, pp. 23–24). Coarse against fine steps is our version of that test.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`RealizedSpreadTerm.lean`](RealizedSpreadTerm.lean) describes one trade. With some probability the trader in a hurry knows where the price will go, and the quotes learn
it after a random time (exponential law). All other movements favour neither side. This does not show that a market behaves so: in the model every order is
filled at once; a real one is filled more often when the price is about to pass it.

1. The expected realized spread is the half-spread minus an impact that grows with the horizon: the falling curve.
2. If the news takes more in the end than the half-spread, there is a profit before one moment and a loss after it. Quotes that learn twice as fast halve that time.
3. After costs a waiting order earns exactly when the half-spread exceeds all costs of the round trip and either the news is worth no more than the difference
   or the order is closed in time. Otherwise no speed helps.

## Deviations and limits

- **Another market and other years.** A difference from 1.46 mixes both. Only our own days, half-year by half-year, can show a change over time. The journal has
  another sample than the version we could read. Every day counts the same here; the paper adds up the dollars of a year.
- **One market order counts once**, at its average price; the paper counts its parts. Orders that met hidden offers for retail clients count too. Orders without
  a valid book up to ten minutes later are left out (`results/calendar.csv`).
- **Fills are simulated.** Nobody reacts to our orders, and our own size is not counted in the queue. The paper proposes no trade: both rules are ours.
- **Known when the design was written:** the development days. There all eight contracts kept less per dollar than per order, so we made that the test of who
  pays; small orders against orders that take the whole best price showed nothing clear (`results/curve.csv`). A loss was expected: on Binance's bitcoin perpetual,
  the likelier a resting order is filled, the worse the return after it (Albers and others, [2025](https://arxiv.org/abs/2502.18625)); on its spot market simple
  resting quotes lost before fees from 2020 to 2026 ([our study](../market-making)); a fee of 2 bp is many times the spread of Bitcoin.
