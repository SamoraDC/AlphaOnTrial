# Is the spread just wide enough to pay for the impact of trades?

Wyart, Bouchaud, Kockelkoren, Potters and Vettorazzo (2008), [Relation between bid–ask spread, impact and volatility in order-driven
markets](https://doi.org/10.1080/14697680701344515), *Quantitative Finance* 8(1), 41–57. We read the open copy on
[arXiv](https://arxiv.org/abs/physics/0603084) (version 3, March 2007), not the journal version. No code by the authors was found.

> **Summary.** In Paris in 2002 the spread, the gap between the best prices to buy and to sell in the order book, was just wide enough to pay fast
> market makers for the price moves that trades cause. On eight crypto futures of Bybit, from June 2023 to December 2026, the quoted spread is far too
> *narrow* for that: it is only 26% of what a market maker needs. This is all that "reversed" means here. At the worse prices that large orders really
> pay, the spread is 77% of it. Waiting at the best price does not pay on average: our simulated orders at the end of the queue lose 1.76 basis points
> (hundredths of 1%) per fill before any fee. The owners of such orders pay. The fees may explain why they stay: for somebody who has to trade anyway,
> a market order costs more.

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

- Distance from "no effect" (100), as a share of the same distance in the paper: −887% (95% interval −973% to −801%). Another market or period is used, so a difference may come from the market and not from time.

![Spread against the line on which fast market making earns nothing over time](results/effect.svg)

Data: 1,569 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `00b3cfc` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**The spread is what a market maker needs to survive the impact of trades, and no more.** A market order to buy lifts the price. Whoever sold to it
with a waiting order earns half of the spread and loses the move. If this paid, more orders would wait and the spread would shrink. This gives a line:

> spread = 2 R₁ / (1 − C₁)

R₁ is the average move of the mid-price (the middle between the best prices to buy and to sell) from one trade to the next, in the direction of the
trade. C₁ is the correlation between the sides, buy or sell, of two trades in a row. Spread and impact are weighted by the value traded. On the line a
fast market maker, who takes a share of every trade, earns nothing; a slow one loses.

In Paris in 2002 the slope of the spread on the impact was 2.86 across 68 stocks, against 2.64 on the line (Figure 4). So the spread is proportional
to the volatility *per trade* (1.58 times, Figure 10), not to the volatility per hour.

## Reproduction

**The authors' own table reproduces their numbers; our market stands below their line.** Their trades are not public, but Table 2 has yearly averages
of the 68 stocks. Only two of the numbers that we compute from it differ from the printed ones by more than 1%.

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

We test eight perpetual futures (futures without an end date) of Bybit. The two thinnest contracts would decide a slope across only eight points. So
our main number is the spread in percent of its line, computed for each contract and day and then averaged (paper: 108).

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

On the ten development days, which we used to design the study, the spread was at 51% of its line, and in [Bitcoin](results/development.csv) at only
14%. Here is why, with the numbers of those days:

- **Large orders eat through several prices.** In the article this happens in a few percent of all cases (footnote 11). Here only 63% of the value
  comes from orders that would have fitted into the best price. With the spread really paid the average is 93%.
- **The price step.** The authors expect a spread above the line where the price step, the smallest possible change of a price, is large. The half of
  our contracts with the coarser steps did stand higher, at 77% against 25%, but still below the line.

Ignore the fourth row in the later days: by our check, a single day of Bitcoin, on which the line was almost zero, produces the 468.

**We measured the error of our method on another exchange.** Bybit publishes its book only every 0.1 second, so we infer the mid-price from the price
of the trade itself. On two days of Binance, where every quote is recorded, this method gives 38%, the exact mid-price 44% (below 100 in all eight
contracts), and the mid-price of the last book 77%. So our number is probably too low.

## After the sample

**The quoted spread stands at 26% of the line (95% interval 19% to 34%, t = −24 against 100, 86 days)**, below it [in every
contract](results/contracts.csv) (3% to 49%) and [in every half-year](results/calendar.csv). The t-value is the distance from 100 divided by its
standard error. Chance does not explain such a distance: the interval reaches only 7 points to each side, and our method missed by only 6 to 7 points
on Binance. (The −887% above divides our distance from 100 by the paper's.)

- **Much depends on which waiting orders one looks at.** With the spread really paid, the average is 77% (t = −9.0). That formula assumes that the
  next order is as expensive as this one. We can also measure the result directly: somebody who takes a share of every fill at every price and holds
  it for one trade earns 0.09 basis points, which cannot be told from zero (t = 1.6). So for the waiting side *as a whole* the authors' balance nearly
  holds, before fees. The same maker, if paid only the best price, loses 1.20. Counting small and large orders alike, the spread is at 80% and cannot
  be told from the line (t = −1.0).
- **Being fast helps, as the authors say:** a maker who holds for one trade does better by 0.75 basis points than one who holds for 100 trades
  (t = 17). The slow one loses at both prices: 1.94 at the best price and 0.52 at the prices really paid ([table](results/speed.csv)).
- **Across contracts the spread is still proportional to the volatility per trade:** it is 1.09 times as large, and this rule explains 96% of the
  differences between contracts (R² 0.96; paper 1.58 and 0.96). But eight points are few.
- **Through the day it is not.** When the line of an hour is 1% higher, the spread is higher by 0.37% (at most 0.59% in the interval). And the spread
  moves with the volatility per *hour* a little more closely than with the volatility per *trade* (correlations of 0.54 and 0.46, t = −10 for the
  difference). This speaks against the paper.

There is no clear trend: the estimate is −14% of the average per year, but anything from −45% to +17% fits. All our days come long after the
publication, so we cannot compare the time before it with the time after it.

## Can it be traded?

**No, and the reason is the size of the loss, not the costs or a lack of data.** An order at the end of the queue loses 1.76 basis points per fill
within ten seconds, before any [fee](../../catalogue/fees.csv); 42% of the orders were filled ([table](results/maker.csv)).

- **Choosing the hours does not help:** an order loses 1.76 after an hour with a wide spread and 1.75 after the others. With costs the loss is 14.7.
  The costs are the fees of a regular client, who has no discount (2 for the waiting order, the maker's fee, and 5.5 for the market order that closes
  the position, the taker's fee), and the cost of going through the book with 10,000 dollars.
- **The paper's own rule**, waiting only where the spread was above its line, loses 2.21 at the end of the queue. At the front it earns 0.29, by our
  check mostly in XRP, and this is less than the maker's fee.
- **Copying market orders** 0.1 second late and holding for ten seconds gains 0.34 at mid-prices and loses 21.5 after costs
  ([table](results/delay.csv)).

## Who pays

### In the authors' view

Whoever sends a market order loses half a spread and wins it back as the price goes on. So slow limit orders (orders that wait at a fixed price) lose,
while the fast market maker is just paid. "This implies that a significant fraction of limit orders cannot be due to market makers, since limit orders
as a whole are in arrears" (arXiv version, p. 20). The authors do not say there who waits instead; the introduction (p. 4) speaks of traders who
choose between the two kinds of order. They leave out fees, as very small compared with the spread (p. 13).

### In the data

**The owners of orders at the best price pay**, in every contract. At the end of the queue they lose from 1.04 a fill in Bitcoin to 3.31 in ENJ; even
at its front they lose 0.82 on average. *Evidence, from simulated orders, per filled order.* Large market orders use up the best price and go on to
worse ones, where the waiting side is paid better. The trader in a hurry wins this move, but it is less than their fee. So of two regular clients both
lose, and the exchange earns.

### Why they accept it

**They may compare waiting with something else.** A market maker compares it with doing nothing. Somebody who has to trade anyway compares it with a
market order, which costs half a spread and a fee of 5.5 instead of 2. The difference of 3.5 is larger than the average loss of a fill in each of our
contracts. So for a trader without a view of the next move waiting was cheaper, even if a market order had cost nothing but its fee. [Another
study](../realized-spread-term/README.md) here found that waiting first saves such a client 20% to 30% of the costs, even when the orders that were
never filled are included. *The sizes are evidence; that many owners are such traders is a hypothesis.*

Stocks show that fees move the spread. When the exchange of Toronto divided its fees differently between those who wait and those who hurry, quoted
spreads fell, and a market order together with its fee cost the same as before (Malinova and Park [2015](https://doi.org/10.1111/jofi.12230),
abstract). The largest makers at Bybit also get a
[rebate](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program), a payment instead of a fee, of up to 0.50
basis points in the most traded contracts. For the first in the queue that may be enough.

### What changed

Paris is another market in other years. The difference may come from luck, from readers who learned, from new rules or from a loser who left: we
cannot separate these causes. Within our own years:

- *Fees.* The gap between the taker's and the maker's fee was 5 basis points in March 2023 and 3.5 from August at the latest ([our
  list](../../catalogue/fees.csv)). This change came too early in our data to see an effect.
- *The price step no longer keeps Bitcoin's spread wide.* The spread is one step in 96% of the trades, but that makes only 0.056 basis points on
  average, while a trade moves the price by 0.39. On the development days the spread was 0.18 and the move 0.46. *Evidence.*
- *Hidden offers.* Bybit let chosen makers show prices [to people
  only](https://www.bybit.com/en/help-center/article/Retail-Price-Improvement-RPI-Order), and not to programs, until [15 December
  2026](https://announcements.bybit.com/en/article/new-fee-structure-rpi-phase-out-passive-liquidity-protection-plan--arta469efa4263c/). Orders that
  met such offers were 0% of the value until 2024 and 4.5% in late 2026, all in ETC and ENJ. For these orders we take the mid-price from the last
  book, which gives higher values. But in the six other contracts the spread rose as well on average, so this is hardly the main reason for the rise
  from 21% to 30% within 2026.

## What Lean proves

**The line means that nobody can forecast the prices of trades.** The authors derive it for one family of market makers, with approximations.
[`SpreadImpact.lean`](SpreadImpact.lean) needs neither:

1. *Nobody earns if and only if the next price is a fair bet* (`nobody_earns_iff`). Take all rules that deal at the prices of trades and know only the
   past. If the best forecast of the next price is always the last one, none of these rules earns on average. If it is not, some rule earns.
2. *Then the spread stands on the line at every horizon* (`spread_on_the_line`): spread = 2 R<sub>n</sub> / (1 − C<sub>n</sub>) holds for the next trade as well as for the
   hundredth, also when the spread changes from trade to trade. R<sub>n</sub> and C<sub>n</sub> compare a trade with the *n*-th one after it.
3. *A fee moves the line up by twice the fee* (`earns_after_fee_iff`). With a constant spread, which is nearly true in most of our contracts, the fast
   market maker earns exactly when the spread is wider than two fees plus 2 R₁ / (1 − C₁), whatever moves the prices.

**What real markets break** is the assumption that one may deal at the price of any trade. In fact one must first wait in the queue, or pay the other
side of the spread. So orders may be filled just when the price runs through them; only data can show that. Examples in both files show that the
assumptions can hold together.

**What went wrong.** The authors expect that a market below the line "would not be sustainable in the absence of any incentive to provide liquidity"
(p. 14). A gap between the fees can be such an incentive. To find the line, the authors set the cost of waiting to zero.
[`SpreadImpactOutcome.lean`](SpreadImpactOutcome.lean) compares it instead with the cost of a market order, for any distribution of prices and fills.
Whoever must trade, without a view of the next move, waits exactly when the loss of a fill plus the maker's fee is less than the cost of a market
order with its fee; the chance of a fill does not matter (`who_must_trade_waits_iff`). So the paper's market has *two* lines (`two_lines`). Market
making ends when the spread falls below the paper's line plus two maker's fees. Waiting ends only when it falls below **half** of the paper's line
less the gap between the fees. Between the two lines the paper's market makers leave, and those who must trade still wait. Who sends the market orders
then, and whether the spread stays there, is not proved.

With our numbers: when the spread is at 26% of its line, the fast maker earns nothing without a rebate, while those who must trade still wait if the
line is not above 14.8 basis points (`at_a_quarter_of_the_line`). With the average loss per fill that we measured they wait in all eight contracts. If
both fees were equal, a small order would be better off as a market order in seven of them (`fees_keep_them_waiting`); a larger one might still wait.
*Not shown by the data:* that the owners must trade and have no view; that the price moves against their fills by the average move of the paper (for
`two_lines`); that a later market order costs the same; that the loss at the end of their wait is the one we saw 10 seconds after the fill; that
losses would stay the same under other fees. In ROSE and ENJ the margin is so small that it may be chance.

## Deviations and limits

- **Another market:** crypto futures whose spread is mostly one price step, a case that the authors treat separately (section 3.3). Our averages are
  over a day, not a year; for a day with fewer than 1,000 trades we compute no line.
- **A misprint, it seems:** equation 14 of the arXiv version has twice the impact that follows from its equations 11 and 13. We use what follows from
  these two; only that gives the authors' line.
- **The traded version is ours.** The paper's market maker takes a share of every trade; a newcomer cannot. We send a buy and a sell order every 10.1
  seconds and leave each in the book for 10 seconds.
- **Known when the design was written:** the ten development days. From earlier studies we also knew that the place in the queue decides what a
  waiting order earns, that thin books hold less than 10,000 dollars at the best price, and that ETC and ENJ have hidden offers from 2025 on.
- **What could overturn the result:** exact quotes and queue positions. A maker who is first in the queue and gets a rebate, or one who cancels in
  time, may earn.
