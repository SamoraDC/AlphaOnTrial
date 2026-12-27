# If buyers follow buyers, why doesn't the price trend?

Bouchaud, Gefen, Potters and Wyart (2004), [Fluctuations and response in financial markets: the subtle nature of 'random' price
changes](https://doi.org/10.1080/14697680400000022), *Quantitative Finance* 4(2), 176–190. We read the [open second
version](https://arxiv.org/abs/cond-mat/0307332v2) of August 2003, and pages refer to it. We found no code for this paper.

> **Summary.** On an exchange, buyers follow buyers for thousands of trades. That should make the price trend, and yet it doesn't. The paper's
> explanation is that the push of each trade fades, at just the speed that cancels the orders still to come on the same side. In its data this hides
> 96% of the growth that the average price move after a trade would show if every push lasted. The Paris trades aren't public, so we measured crypto
> futures from 2023 to 2026. Most of the growth is hidden there too, 78.9% on average but only 56.3% in Bitcoin. What gets through isn't enough to
> trade on: going with the expected side for ten seconds makes 0.48 basis points before costs and loses 16.3 after them. Resting orders lose as well,
> because the price runs further against them than the half-spread they earn, most of all after orders that could be predicted.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 82% of the published one (95% interval 77% to 87%). It comes from another market or period, so a difference need not be decay.

![Growth of the response over 1,000 trades that the fading of old impact hides over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`0423a13`](https://github.com/SamoraDC/AlphaOnTrial/blob/0423a13403/papers/propagator-response/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Give every trade a sign, +1 if the market order was a buy and −1 if it was a sell, and you get a series with a very long memory. The correlation
between two signs that are ℓ trades apart falls only slowly, like ℓ to the power −γ. In France Telecom this means that out of 1,000 trades about 50
belong together (p. 13). If each of these moved the price for good, the average price move in the direction of a trade, which the authors call the
*response*, would grow 50 times. In fact it only doubles (p. 8). So orders can be predicted for thousands of trades, and prices hardly at all.

Their answer is a *propagator*. The price adds up the impacts of all past trades, and each of them fades like ℓ to the power −β. One speed, βc, is
special, because there the fading cancels the persistence of the orders and the price becomes a random walk. For pure power laws that happens at 2β +
γ = 1 (p. 17). With slower fading prices trend, with faster fading they turn back. France Telecom comes out at β = 0.42, close to its βc of 0.38 (p.
18).

## Reproduction

Crypto has the same puzzle and the same answer, only less complete. The paper's data aren't public, so we took [eight
futures](../../docs/EXCHANGES.md) at Bybit, first on the ten development days of 2023. With lasting impact the response would grow 20.6 times over
1,000 trades there. It grows 3.9 times, which is still more than in Paris. A contract counts if it has at least 10,000 orders, as many as France
Telecom, on at least half of the days. In this table ROSE and ENJ fall short of that, on the later days only ENJ.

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

*France Telecom: pages 8, 13 and 18, where 96 is our 1 − 2/50 and 98 our 1 − 1/50. Its curve: the power laws of page 18, read by our code. Error: from
leaving out one day at a time.*

As printed, the paper's two exponents are hard to compare. Its β of 0.42 depends on a shift of 20 trades in the formula, and its βc of 0.38 on a power
law that never ends. Read from the paper's own curve with one and the same fit, they are 0.44 and 0.50. So France Telecom's impact faded a little too
slowly, by 0.060, and its response still doubles. Bitcoin's does the same, with a gap of 0.084. Our average gap is −0.006 with an error of
0.012, and we can't tell that from exact balance.

Testing 2β + γ = 1 directly wouldn't work, because with our signs even exact balance gives 2 × 0.348 + 0.585 = 1.28. So we compute βc from the signs,
as in the paper's appendix (p. 26). And since our books are up to 0.1 second old, we take an order's first fill, less half of the spread, as the price
before it. With the paper's rule, the mid-price of the last book, 64.3% would be hidden instead of 80.5%.

## After the sample

On the 86 later days the fading hides 78.9% of the growth (interval 74.3% to 83.4%). After 1,000 trades the response is 5.1 times the first, where
lasting impact would have made it 24.6 times and exact balance would hide 95.0%. What gets through comes early: after 30 trades the response is
already at 4.3 times.

<!-- table curve: Trades, Correlation of signs, Response, … if impact stayed, Impact left -->
| Trades | Correlation of signs | Response | … if impact stayed | Impact left |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.45 | 1.00 | 1.00 | 1.00 |
| 3 | 0.30 | 1.95 | 1.81 | 1.32 |
| 10 | 0.15 | 3.26 | 3.32 | 1.34 |
| 30 | 0.075 | 4.28 | 5.40 | 1.13 |
| 100 | 0.037 | 4.83 | 8.89 | 0.91 |
| 300 | 0.022 | 4.92 | 14.4 | 0.72 |
| 1,000 | 0.0097 | 5.11 | 24.6 | 0.54 |
<!-- /table -->

*Averages of seven contracts, as multiples of the first trade. ENJ doesn't count, because on most days it has under 10,000 orders.*

Less is hidden than in the paper, and we can't tell why, because the market and the period both differ. The verdict *present* only means that the
effect is above zero in another market. The last two half-years are lower than those before, at 70.9% and 64.3%, but the intervals in the figure
overlap, so we can't call this a fall.

The average covers very different contracts. XRP, Dogecoin, Litecoin and Ethereum Classic hide 83% to 92%, Ether 72%, ROSE 68% and Bitcoin 56.3%. In
Bitcoin nothing at all is hidden after 100 trades. By then the response has grown 14.6 times, and lasting impact would have made it 13.6, because the
push of a trade first gets stronger, up to 3.7 times after ten trades, before it fades ([table](results/curve_bitcoin.csv)). But many Bitcoin orders
fall between two of our books. A book without gaps could overturn our result, there above all.

How close is the market to balance? Impact still fades too slowly, but only just. The gap between βc and β is 0.008, with an interval that begins
almost at zero (t = 2.4), and without any fading it would be 0.29. It comes from ROSE (0.033) and Bitcoin (0.031), while the other five contracts lie
between −0.010 and 0.009 ([by contract](results/contracts.csv)).

When the speed that balance asks for changed, the fading went along. From the development days to the later ones βc fell from 0.35 to 0.29 and β from
0.35 to 0.28, although γ was 0.59 both times, and in every [half-year](results/calendar.csv) the gap stayed between −0.007 and 0.012. This describes
the data and tests nothing. Both speeds are read from the same signs, and by our check part of the fall comes from ROSE, which counts only on the
later days.

For a forecaster this means that the orders can be predicted and the price hardly. Past signs predict the sum of the next 100 signs with an R² of
13.0%, but the price move over the same trades with only 0.14% ([table](results/foreseen.csv)), or 4.1% in Bitcoin. A forecast that takes impact to be
permanent does worse than no forecast at all, with an R² of −16.0%. The idea of fading is worth the difference, 16.1 points (t = 5.4).

## Can it be traded?

Going with the expected side makes 0.48 basis points in ten seconds, at mid-prices (t = 3.6, 81 days). Two half-spreads alone cost 1.30, and with
10,000 dollars walking the book brings this to 5.73. After two [fees](../../catalogue/fees.csv) of a regular client the trade loses 16.3, and at the
best public fee it still loses 9.28 ([table](results/delay.csv)). The move is simply too small, and a longer sample wouldn't help. Only a forecast
that sees when the balance is broken by more than the fees could change this.

The authors propose no strategy, so we tested the simplest one: when the forecast of the next 100 orders is among its strongest tenth, trade at the
market in that direction, 0.1 second late, and hold for ten seconds. Bitcoin has almost no spread, but even there a gain of 0.52 ends at −10.6
([table](results/rules.csv)). Whether the gain shrinks over the years we can't tell. It changes by +17.9% a year, with an interval from −63% to 99%.

## Who pays

The passive side pays, and it pays more for the orders that could be predicted. The table takes the half-spread that a resting order earns and
subtracts the price move over the next 100 trades, before the maker's fee or rebate:

<!-- table payers -->
| Market | Half-spread, bp | Move 100 trades after an expected order | after a surprise | Left for the waiting side, expected | surprise | Orders on the likelier side % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All contracts | 0.82 | 1.81 | 1.28 | −0.99 | −0.46 | 72.4 |
| Bitcoin | 0.027 | 0.74 | 0.033 | −0.71 | −0.0064 | 75.5 |
<!-- /table -->

*Basis points per order. An expected order is on the side that the past made likelier, a surprise on the other.*

An expected order costs the maker 0.99 and a surprise 0.46. In Bitcoin it is 0.71 against almost nothing. In exact balance we would see the opposite,
because there the unlikely orders move the price more. But expected orders have more followers, and fading that is only a little too slow is enough to
reverse the picture. [Another model](../next-trade-sign) finds the same on these days.

In small coins the resting orders partly get out of the way in time. Up to the next trade, an order on the *unlikely* side moves the price 0.065 more
than an expected one (t = 4.8), as the theory asks. But that comes from ROSE (0.46) and ENJ (0.28). Without them nothing is left, by our check, and in
Bitcoin and Ether the sign is the opposite (−0.07).

The authors trace the repeating orders to traders who split a large one so as not to be noticed. Such traders "must dilute their orders and create
long range correlations in the trade signs" (p. 23). In [London](https://arxiv.org/abs/1108.1632) and [Tokyo](https://arxiv.org/abs/2301.13505) this
has been found (we read the abstracts), but for Bybit it is a hypothesis. Makers, on the other side, earn the spread and lose the price move that
follows (equation 26, p. 22). So they push the price back, but slowly, because some buyers do know something, and both ways cost them. If they push
too fast, a trader who knows more buys a lot cheaply. If they push too slowly, they pay a high price to buy back what they sold (p. 22). A [later
paper](https://arxiv.org/abs/cond-mat/0406224) by two of the authors traces the fading to new limit orders against the flow and to quotes that move
back between trades. We know this from its abstract and didn't measure it.

Our guess is that many resting orders belong to traders who need the position anyway. For them waiting first is [20% to 30%
cheaper](../realized-spread-term) than a market order, by our simulated orders.

The balance itself hardly changed over our years. The flow did become harder to predict, from 18.6% in the first half of 2023 to 7.6% in the second
half of 2026, with ups and downs in between. The best public fee for a market order [fell](../../catalogue/fees.csv) from 3 basis points in March 2023
to 1.25 in December 2026, but it isn't shown that this touched the balance. Luck doesn't explain the fading that we see (t = 41). Whether the paper's
96% was partly luck, or whether the effect has weakened since, how fast and why, we can't say, because we have no earlier sample of the same market.

## What Lean proves

Picture a market in which old trades give back exactly what the expected next order brings, and call it balanced. However much its orders repeat, the
past says nothing about the next price change. [`PropagatorResponse.lean`](PropagatorResponse.lean) proves this in the paper's model, for any
dependence between orders and any shape of the impact. The response is the same after one trade and after any number of them, the variances of the
price changes add up as in a random walk, and apart from news only the *surprise* in an order moves the price. For power laws in continuous time the
variance grows in proportion to time if, and only if, 2β + γ = 1.

The file also says when following pays. Some rule that knows the past makes money after costs exactly when the best forecast of the *price* move is
sometimes larger than a round trip costs, so in balance no rule earns anything on average, even for free. The assumptions can hold together, but real
markets break two of them. One trade doesn't move the price like the next, and [the book](../predictable-horizon) predicts part of what is called news
here. And that a market is balanced we have measured, not proved.

But who would keep it in balance? [`PropagatorResponseOutcome.lean`](PropagatorResponseOutcome.lean) looks for the trader who would earn if impact did
not fade. If they go with every order, starting just before the next trade, they earn exactly the later growth of the response less the cost
(`growth_is_the_prize`). Where no trader can earn, this growth is therefore no more than the cost of the cheapest one. Up to that cost the fading has
to follow the persistence: if orders come to repeat more, more impact has to fade (`fading_must_follow_persistence`).

If impact stayed, such a follower would earn exactly when the later move exceeded the cost of a round trip. The passive side has no such shelter and
loses as soon as the whole move exceeds half of the spread (`who_would_notice`). With our numbers, 100 trades after an order, following every order
loses today, with or without a fee (`our_market`). With lasting impact it would make more than 4 basis points without a fee, but a regular client
would still lose more than 10. The passive side loses more than 0.8 an order today and would then lose more than 5.7. In Bitcoin the growth of the
response exceeds the spread, but not the fees.

So regular clients who follow every trade are unlikely to keep this balance. Makers feel every step, which makes them the likely keepers, as the
authors say. We haven't shown that they are, or that no one earns: a rule that trades only at strong moments could earn sooner. The theorem also
multiplies averages, though by our check each of the seven contracts alone gives the same signs, except that Ether behaves like Bitcoin. If you want
to trade on repeating orders, the number to look at is how much the response still grows after the first trade, compared with your costs.

## Deviations and limits

- Known before the design: the ten development days. From later days we knew that a ten-second forecast from [the book](../predictable-horizon) loses
  after fees and that resting orders lose ([realized spreads](../realized-spread-term), [order flow](../order-flow-imbalance)). We also knew that
  later work doubts such models for large orders. None of this was used for a choice.
- We look at futures on one day in 15, the paper at stocks over a year.
- We show no cause. Only orders of random sign would measure the impact (p. 14).
- We measure β in another way. The paper matched it to the response curve and gives no error. We fit it to the impact itself, from 10 to 1,000 trades,
  with the paper's shift of 20. The first trades are left out because in XRP and Dogecoin neighbouring orders alternated in the development days.
- We use the signs only and don't weight them by size.
- The forecasts are weighted sums of the last 100 signs, learned before noon UTC.
