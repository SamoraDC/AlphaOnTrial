# Is the spread just wide enough to pay for the impact of trades?

Wyart, Bouchaud, Kockelkoren, Potters and Vettorazzo (2008),
[Relation between bid–ask spread, impact and volatility in order-driven markets](https://doi.org/10.1080/14697680701344515), *Quantitative
Finance* 8(1), 41–57. We read the open copy on [arXiv](https://arxiv.org/abs/physics/0603084) (version 3, March 2007), not the journal version.
No code by the authors was found in the article, on arXiv or on GitHub.

> **Summary.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **reversed** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  |  | 2023-06 to 2026-12 |
| **Spread against the line on which fast market making earns nothing**, % of the line | 108 | 26.4 (−24.3)\* |
| When the line of an hour is 1% higher, the spread of that hour is higher by, hundredths of 1% |  | 37.1 (4.1)\* |
| Correlation of the hourly spread with volatility per trade, less that with volatility per hour, hundredths |  | −8.05 (−10.1)\* |
| Paper's market maker who turns over with every trade, less one who holds for 100 trades, basis points of the value taken |  | 0.75 (17.2)\* |
| Resting order at the end of the queue after an hour with a wide spread, 10 s after its fill, basis points per fill |  | −1.76 (−16.3)\* |
| … the same after trading costs |  | −14.7 (−16.4)\* |
| Change per year of the spread against its line, % of the average |  | −14.2 (−1.1) |

\* the 95% interval excludes “no effect”.

- Size against the published number: −887% (95% interval −973% to −801%). Another market or period is used, so a difference may come from the market and not from time.

![Spread against the line on which fast market making earns nothing over time](results/effect.svg)

Data: 1569 public files, addresses and hashes in `results/results.json`. The design was public in commit `00b3cfc` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**The spread is what a market maker needs to survive the impact of trades, and no more.** A buyer at the market lifts the price. Whoever sold to
them by waiting earns half of the spread and loses the move. If this paid, more orders would wait and the spread would shrink. Hence a line:

> spread = 2 R₁ / (1 − C₁)

R₁ is the move of the mid-price from one trade to the next, in the direction of the trade, and C₁ the correlation between the sides of two trades
in a row. Spread and impact are weighted by value. On the line a fast market maker, who shares in every trade, earns nothing. A slow one loses.

In Paris in 2002 the slope of the spread on the impact was 2.86 across 68 stocks, against 2.64 on the line (Figure 4), and 2.14 against 2.32 for
France Telecom through the year (Figure 3). So the spread is proportional to the volatility *per trade* (1.58 times, Figure 10), not to that per
hour.

## Reproduction

**The authors' own table gives their numbers back; our market stands below their line.** Their trades are not public, but Table 2
has yearly averages of the 68 stocks. Only the later growth of the impact (1.82, not 1.75) and the R² (0.90, not 0.96) differ a little.

<!-- table paper -->
| Across stocks or contracts | Paper prints | Its Table 2 gives | Development | Later days |
| --- | ---: | ---: | ---: | ---: |
| Slope of spread on impact, by value traded | 2.86 |  | 2.12 | 1.35 |
| The line 2/(1-C1) | 2.64 | 2.65 | 2.73 | 3.57 |
| Slope of spread on impact, every trade alike |  | 5.18 | 3.17 | 2.31 |
| Impact later over impact at once | 1.75 | 1.82 | 1.87 | 1.95 |
| Variance per trade over squared impact | 10.9 | 11.0 | 5.04 | 4.33 |
| Spread over volatility per trade | 1.58 | 1.58 | 1.37 | 1.09 |
| … its R2 | 0.96 | 0.90 | 0.83 | 0.96 |
| Spread rises, % per 1% of the line |  | 1.01 | 0.77 | 1.18 |
<!-- /table -->

We test eight perpetual futures of Bybit. The two thinnest would decide a slope, so the main number is the spread in percent of its line, by contract and
day, averaged over contracts and tested over days. A hundred is the line; the paper has 108.

<!-- table law -->
| Spread, % of the line | Development | Later days | t against 100 | Fine steps | Coarse steps | Bitcoin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As in the paper: quoted spread, weighted by value | 51.2 | 26.4 | −24.3 | 14.5 | 38.3 | 3.84 |
| Correlation of signs weighted by value as well | 45.7 | 25.5 | −26.0 | 14.2 | 36.9 | 3.71 |
| Spread really paid, not the quoted one | 92.6 | 77.1 | −9.01 | 73.0 | 81.2 | 70.6 |
| Only orders that the best price could serve | 94.4 | 468 | 0.94 | 869 | 66.0 | 3,343 |
| Every order alike | 262 | 80.1 | −1.02 | 64.8 | 95.4 | 64.6 |
| Mid-price of the last book, up to 0.1 s old | 110 | 61.5 | −5.51 | 45.3 | 77.8 | 23.1 |
<!-- /table -->

The ten development days give 51%, and Bitcoin only 14%. Why:

- **Large orders eat through several prices.** The article calls this rare (footnote 11). Here only 63% of the traded value would have fitted into
  the best price. With the spread really paid the average is 93%: the passive side as a whole stands near the line, an order at the best
  price far below.
- **Size matters.** Counted one by one, trades leave the spread at more than twice the line. A few large ones take the money back.
- **The price step.** The spread is nearly always one step (85% to 99.5% of trades). The authors expect more than the line when it is large;
  our coarse half indeed has 77% against 25%.

**The error of our clock is known.** Bybit shows its book every 0.1 second, so the mid-price comes from the trade. On two days
of Binance with every quote this gives 38%, the exact way 44% (below 100 in all eight contracts), and the last book 77%. Ours is too low.

Speed helps as the authors say, but fast market makers lose too (basis points, hundredths of 1%):

<!-- table speed -->
| Holds for, trades | Development | Later days | t | Fine steps | Coarse steps | At prices paid | t of it |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | −0.71 | −1.20 | −20.4 | −0.74 | −1.65 | 0.088 | 1.63 |
| 10 | −1.32 | −1.80 | −17.9 | −1.30 | −2.30 | −0.42 | −4.30 |
| 100 | −1.37 | −1.94 | −30.9 | −1.59 | −2.30 | −0.52 | −7.52 |
| 1000 | −1.23 | −2.02 | −6.96 | −1.44 | −2.59 | −0.59 | −2.12 |
<!-- /table -->

From hour to hour the spread follows the line (1.05% for 1%, unevenly between contracts, and not the line of an hour twelve hours
away), but it follows the volatility per hour as well as that per trade.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

### In the authors' view

Nobody pays all the time. Market orders lose half a spread and win it back as the price goes on, so slow limit orders
lose, while the fast market maker is just paid (our effect "speed"). "This implies that a significant fraction of limit orders cannot be due to
market makers, since limit orders as a whole are in arrears" (arXiv version, p. 20). They do not say who waits instead.

### In the data

TODO after opening

### Why they accept it

TODO after opening

### What changed

TODO after opening

## What Lean proves

**The line means that nobody can forecast the prices of trades.** The authors derive it for one family of market makers, with approximations.
[`SpreadImpact.lean`](SpreadImpact.lean) needs neither, for trades of any size:

1. *Nobody earns if and only if the next price is a fair bet* (`nobody_earns_iff`). Take every rule that deals at the prices of trades, on either side, in
   bounded amounts, and knows only the past. None earns on average exactly when the best forecast of the next price is the last one.
2. *Then the spread stands on the line at every horizon* (`spread_on_the_line`): spread = 2 Rₙ / (1 − Cₙ) for the next trade and for the hundredth,
   also when the spread changes (later trades then count in Cₙ by their spread). The impact may grow only as fast as the order flow forgets its side.
   In Paris it grew by 1.75, against 1.32 from the authors' C₁: a sign that prices there could be forecast.
3. *A fee moves the line up by twice the fee* (`earns_after_fee_iff`). With a constant spread, nearly true here, the fast market maker earns exactly
   when it is wider than two fees plus 2 R₁ / (1 − C₁), whatever moves the prices. Before fees they earn what the price of trades comes back
   after a trade (`maker_gain`); so we measure it.

Two coins show that the assumptions can hold together.

**What real markets break** is the right to deal at the price of a trade: one must wait first in the queue, or pay the other side of the spread. So
a forecast can survive. A trader first checks whether the spread exceeds two fees; if not, waiting adds nothing to what the position earns at
mid-prices (`waiting_below_the_fee`). Then comes the line, and then whether orders fill like the average trade or only when the price
runs through them. Lean does not show that; the data must.

## Deviations and limits

- **Another market:** crypto futures with a spread of one step, a case that the authors treat apart (section 3.3).
- **Averages** over a day, not a year or 10,000 trades. The impact of an hour is measured twice, so that its noise does not bias the slope. A
  contract's day with fewer than 1,000 trades gives no line.
- **The traded version is ours.** The paper's market maker shares in every trade; a newcomer cannot. After an hour with a high spread for that day, a buy and a sell
  order go out every 10.1 seconds for 10 seconds, at the end of the queue; each leaves at the market 10 seconds after its fill.
- **The copy-cat** of section 2.3 holds for 10 seconds; the paper leaves the time open.
- **Known when the design was written:** the ten development days, two days of Binance among them, and two lessons of earlier studies: the
  queue decides what a waiting order earns, and thin books hold less than 10,000 dollars at the best price. The reviewer had read
  that ETC and ENJ have offers hidden from programs from 2025 on; orders that meet them take their mid-price from the last book.
- **What could overturn the result:** exact quotes and queue positions.
