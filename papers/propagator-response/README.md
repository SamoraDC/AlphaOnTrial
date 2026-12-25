# If buyers follow buyers, why does the price not trend?

Bouchaud, Gefen, Potters and Wyart (2004), [Fluctuations and response in financial markets: the subtle nature of 'random' price
changes](https://doi.org/10.1080/14697680400000022), *Quantitative Finance* 4(2), 176–190. We read the [open second
version](https://arxiv.org/abs/cond-mat/0307332v2) of August 2003; pages are its pages. We found no code of this paper.

> **Summary.** Buyers follow buyers for thousands of trades, and yet the price does not trend. The paper explains it: the push of each trade fades at
> just the right speed. If every push lasted, the average price move after a trade would grow with every later trade on the same side; in the paper
> the fading hides 96% of this growth. The Paris data are not public. In crypto futures, from 2023 to 2026, most of the growth is hidden too: 78.9%,
> but only 56.3% in Bitcoin. The fading leaves nothing to trade: following the expected side for ten seconds gains 0.48 basis points (hundredths of
> 1%) before costs and loses 16.3 after them. Whoever waits in the book pays: the price runs further against them than the half-spread they earn, most
> of all after orders that could be foreseen.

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

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `0423a13` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**Orders can be foreseen for thousands of trades and prices hardly at all, because the impact of each trade fades at just the right speed.** Buyers
follow buyers: the correlation of the signs (+1 buy, −1 sell) falls very slowly, like ℓ to the power −γ after ℓ trades. So of 1,000 trades of France
Telecom about 50 belong together (p. 13). If each moved the price for good, the average move in the direction of a trade, the *response*, would grow
50 times. In fact it only doubles (p. 8).

The answer is a *propagator*: the price is the sum of the impacts of all past trades, and each fades like ℓ to the power −β. At one speed, βc, this
cancels the persistence and the price is a random walk; for pure power laws 2β + γ = 1 (p. 17). If impact fades more slowly, prices trend; if it fades
faster, they turn back. France Telecom fits β = 0.42, close to βc = 0.38 (p. 18).

## Reproduction

**In another market both halves of the claim are there, but the response grows more than in Paris:** 3.9 times over 1,000 trades, while it would grow
20.6 times if impact stayed. The paper's data are not public; we use eight crypto futures of Bybit and, for this table, ten development days of 2023.
We count a contract if it has at least 10,000 orders, as many as France Telecom, on at least half of the days. These are all but ROSE and ENJ here,
and all but ENJ on the later days.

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

- **France Telecom's impact faded a little too slowly, and so does Bitcoin's.** The paper's β of 0.42 depends on a shift of 20 trades in its formula,
  and its βc of 0.38 on a power law that never ends. When we read both from the paper's curve by one and the same fit, we get 0.44 and 0.50. So the
  impact fades too slowly by 0.060, and the response still doubles. For Bitcoin this gap is 0.084. Our average, −0.006 with an error of 0.012, cannot
  be told from exact balance.
- **Why not test 2β + γ = 1?** With our signs even a market in exact balance gives 2 × 0.348 + 0.585 = 1.28. So we compute βc from the signs by the
  paper's appendix (p. 26).
- **Our books are up to 0.1 second old.** So the price before an order is its first fill less half of the spread; with the mid-price of the last book,
  which is the paper's rule, 64.3% is hidden.

## After the sample

**On 86 later days most of the growth is hidden too: 78.9% (interval 74.3% to 83.4%).** After 1,000 trades the response is 5.1 times the first; if
impact stayed it would be 24.6 times. Exact balance would hide 95.0%. The verdict *present* only means that the effect is above zero in another
market. In XRP, DOGE, Litecoin and Ethereum Classic 83% to 92% is hidden, in Ether 72%, in ROSE 68%. ENJ does not count: on most days it has under
10,000 orders. Most of the growth comes early: 4.3 times after 30 trades. We cannot tell why less is hidden than in the paper: the market and the
period both differ.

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
*Averages of seven contracts, as multiples of the first trade.*

- **On average impact fades a little too slowly, but barely:** βc less β is 0.008, and its interval begins almost at zero (t = 2.4; the t-value is
  the estimate divided by its standard error). Without any fading the gap would be 0.29. The small gap comes from ROSE (0.033) and Bitcoin (0.031);
  the other five contracts lie between −0.010 and 0.009 ([by contract](results/contracts.csv)).
- **The speed of fading moved together with the speed that balance asks for.** From the development days to the later ones β went from 0.35 to 0.28,
  and βc, the value in exact balance, from 0.35 to 0.29. The exponent γ, 0.59 both times, does not show this. In every
  [half-year](results/calendar.csv) the gap stayed between −0.007 and 0.012. *This is a description:* both are read from the same signs, and by our
  check part of the fall comes from ROSE, which counts only later.
- **Bitcoin is different.** Fading hides 56.3% there after 1,000 trades and nothing after 100: at 100 the response is 14.6 times the first, and would be
  13.6 if impact stayed. The push of a trade first grows, to 3.7 times after ten ([table](results/curve_bitcoin.csv)).
- **Orders can be foreseen, prices hardly.** Past signs foresee 13.0% of the squared sum of the next 100 signs (this share is the R²), but only 0.14%
  of the squared price move ([table](results/foreseen.csv)); in Bitcoin 4.1%. A forecast that assumes that impact stays does worse than no forecast at
  all: its R² is −16.0%. The difference, 16.1 points (t = 5.4), is what the idea of fading adds.

In the last two half-years less was hidden than before: 70.9% and 64.3%. But the intervals in the figure overlap: no fall is shown.

## Can it be traded?

**No: the move is too small; this is not for lack of data.** The authors propose no strategy. We test the simplest one: when the forecast of the next
100 orders is among its strongest tenth, trade 10,000 dollars at the market in that direction, 0.1 second late, and hold for ten seconds.

- **It gains 0.48 basis points** at mid-prices (t = 3.6, 81 days). Two half-spreads alone cost 1.30, and going through the book with this size costs
  5.73. After two [fees](../../catalogue/fees.csv) of a regular client, who has no discount, −16.3 is left; with the best public fee it is −9.28
  ([table](results/delay.csv)).
- **Bitcoin** has almost no spread and gains 0.52, but still ends at −10.6 ([table](results/rules.csv)).
- **Does this gain shrink over the years?** We cannot tell: +17.9% a year, interval −63% to 99%.

## Who pays

**In the authors' view** traders split large orders so as not to be noticed: they "must dilute their orders and create long range correlations in the
trade signs" (p. 23). Market makers earn the spread and lose what the price then moves against them (equation 26, p. 22). So they push the price back,
but slowly, because some buyers do know something.

**In the data** it is the waiting side. The table takes half of the spread and subtracts the move of the price 100 trades later, before the maker's fee
or rebate:

<!-- table payers -->
| Market | Half-spread, bp | Move 100 trades after an expected order | after a surprise | Left for the waiting side, expected | surprise | Orders on the likelier side % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All contracts | 0.82 | 1.81 | 1.28 | −0.99 | −0.46 | 72.4 |
| Bitcoin | 0.027 | 0.74 | 0.033 | −0.71 | −0.0064 | 75.5 |
<!-- /table -->
*Basis points per order. An expected order is on the side that the past made likelier, a surprise on the other side. The second and third columns give
the move of the price over the next 100 trades, the fourth and fifth what the waiting side keeps: half of the spread less that move.*

- **They lose, and more to the orders that could be foreseen:** 0.99 against 0.46; in Bitcoin 0.71 against almost nothing (*evidence*). In exact
  balance it would be the other way round: the unlikely orders would move the price more. Fading that is only a little too slow is enough to reverse
  this, because expected orders have more followers. [Another model](../next-trade-sign) finds the same on these days.
- **In small coins the waiting orders partly move away in time.** Up to the next trade, an order on the *unlikely* side moves the price more, by 0.065
  (t = 4.8), as the theory asks. But this comes from ROSE (0.46) and ENJ (0.28): without them nothing is left, by our check. In Bitcoin and Ether it
  is the reverse (−0.07).

In [London](https://arxiv.org/abs/1108.1632) and [Tokyo](https://arxiv.org/abs/2301.13505) orders repeat because large ones are cut into pieces
(abstracts); that this is so on Bybit is a *hypothesis*.

**Why they accept it.**
- *Both ways cost them:* if they push the price back too fast, somebody who knows more buys a lot cheaply; if too slowly, they must pay a high price
  to buy back what they sold (the authors' argument, p. 22).
- *They do fight it.* A [later paper](https://arxiv.org/abs/cond-mat/0406224) by two of the authors traces the fading to new limit orders against the
  flow and to quotes that move back between trades (abstract; *evidence there, not here*).
- *Many have to trade anyway* (*hypothesis*). For them waiting first is [20% to 30% cheaper](../realized-spread-term) than a market order, by our
  simulated orders.

**What changed.** The balance hardly did. *Luck* does not explain the fading here (t = 41). We cannot say whether the paper's 96% was lucky, or
whether *readers*, *costs* or *a loser who left* weakened the effect, or how fast: we have no earlier sample of the same market. What moved:
- *The flow is harder to foresee:* 18.6% in the first half of 2023, 7.6% in the second half of 2026, unevenly.
- *Fees:* the best public fee for a market order [fell](../../catalogue/fees.csv) from 3 basis points in March 2023 to 1.25 in December
  2026. *That this changed the balance is not shown.*

## What Lean proves

[`PropagatorResponse.lean`](PropagatorResponse.lean) has the paper's model, for any dependence between orders and any shape of the impact.

1. **The puzzle and its solution.** Call a market balanced when old trades give back exactly what the expected next order brings. Then nobody who
   knows the past can forecast the next price change, the response is the same after one trade and after any number, and the variances of the price
   changes add up as in a random walk. Apart from news, only the *surprise* in an order moves the price.
2. **The exponents.** For power laws in continuous time the variance grows in proportion to time exactly when 2β + γ = 1.
3. **When following pays.** Some rule that knows the past earns money after costs exactly when the best forecast of the *price* move is sometimes
   larger than the cost of a round trip. So in balance no rule earns anything on average, even without costs.

The file shows that the hypotheses can hold together. *What markets break:* one trade does not move the price like the next, and
[the book](../predictable-horizon) foresees a part of what is called news here. That a market is balanced is measured, not proved.

**Why it held.** [`PropagatorResponseOutcome.lean`](PropagatorResponseOutcome.lean) asks who would earn if impact did not fade.

- **The growth of the response is a prize** (`growth_is_the_prize`). Whoever trades in the direction of every order, starting just before the next
  trade, earns exactly this growth less the cost. So where nobody can earn, this growth is no more than the cost of the cheapest trader.
- **So the fading must follow the persistence** (`fading_must_follow_persistence`), up to that cost: if orders come to repeat more, more impact has to
  fade.
- **Who would notice** (`who_would_notice`). If impact stayed, such a follower would earn only if the later move exceeded the cost of a round trip;
  the waiting side loses as soon as the whole move exceeds half of the spread.
- **Our numbers** (`our_market`), 100 trades after an order. As the market is, following every order loses, with or without a fee. If impact stayed,
  it would bring more than 4 basis points without a fee, but a regular client would still lose more than 10. The waiting side loses more than 0.8 an
  order now and would then lose more than 5.7. In Bitcoin the growth of the response exceeds the spread, but not the fees.

So regular clients who follow every trade are unlikely to be the ones who keep this balance. Those who wait feel every step: they are the likely
keepers, as the authors say. *Not shown:* that they are, and that nobody earns; a rule that trades only at strong moments could earn sooner. The
theorem multiplies averages; by our check each of the seven contracts alone gives the same signs, except that Ether behaves like Bitcoin.

**For a trader:** ask not whether orders repeat, but whether the response still grows after the first trade by more than your costs.

## Deviations and limits

- **Another market:** futures, one day in 15, instead of stocks over a year.
- **Signs only,** not weighted by size.
- **β is measured in another way.** The paper matched it to the response curve and gives no error. We fit it to the impact itself, from 10 to 1,000
  trades with the paper's shift of 20. We leave out the first trades because in XRP and DOGE neighbouring orders alternated in the development days.
- **No cause is shown.** Only orders of random sign would measure the impact (p. 14).
- **Forecasts** are weighted sums of the last 100 signs, learned before noon UTC.
- **Known when the design was written:** the ten development days. From later days we knew that a ten-second forecast from [the
  book](../predictable-horizon) loses after fees and that waiting orders lose ([realized spreads](../realized-spread-term), [order
  flow](../order-flow-imbalance)). We also knew that later work doubts such models for large orders. None of this was used for a choice.
- **What could overturn the result:** a book without gaps, above all in Bitcoin, where many orders fall between two books; for the trade, a forecast
  that sees when the balance is broken by more than the fees.
