# How long can a market maker hold what was bought?

Conrad and Wahal (2020), [The term structure of liquidity provision](https://doi.org/10.1016/j.jfineco.2019.09.008), *Journal of Financial Economics* 136(1), 239–259. We read and cite the [open working paper](https://conference.nber.org/conf_papers/f90128/f90128.pdf) of September 2016 and, of the journal version, only the [abstract](https://ideas.repec.org/a/eee/jfinec/v136y2020i1p239-259.html). We found no code.

> **Summary.** In US stocks, one second after each trade, 1.46 basis points (hundredths of 1%) of the value traded were still left for whoever had put
> the offer in the book (2015). These data must be bought, so we measured the same in eight crypto futures of Bybit, from June 2023 to December 2026.
> There the waiting side loses 0.63 before any fee. The average is negative in every contract and in every half-year, with no clear change over time.
> Waiting orders cannot be traded for profit at the usual fees: only a rebate (a payment from the exchange per fill) above 0.63 would cover the
> average loss, and Bybit pays at most 0.50 to its largest market makers in the most traded contracts. The payer is the owner of the waiting order.
> Still, for somebody who has to trade and does not know where the price is going, our simulated orders suggest that waiting first would be 20% to 30%
> cheaper than a market order.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **reversed** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2010-01 to 2017-12 | 2023-06 to 2026-12 |
| **What the passive side has left one second after a trade**, basis points of the dollars traded, all contracts together | 1.46 | −0.63 (−16.1)\* |
| How fast that falls within the first second, basis points per second, average contract | 0.65 (4.6)\* | 0.37 (25.5)\* |
| What is left after one second: contracts with coarse price steps minus those with fine ones, basis points |  | 0.082 (1.2) |
| What is left after one second: every order alike minus every dollar alike, basis points, average contract |  | 0.070 (0.5) |
| Profit of a filled resting order that is closed one second later, basis points per fill, average contract |  | −1.56 (−13.6)\* |
| … the same after trading costs |  | −14.4 (−16.1)\* |
| Yearly fall of what is left after one second, basis points per year, all contracts together | 0.13 | −0.029 (−0.6) |

\* the 95% interval excludes “no effect”.

- Size against the published number: −43% (95% interval −49% to −37%). Another market or period is used, so a difference may come from the market and not from time.

![What the passive side has left one second after a trade over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `371311b` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Whoever leaves an offer in the book and has it accepted earns half of the spread (the gap between the best buying and the best selling price), unless
the price then moves the wrong way. The *realized spread* is what is left some time later, measured at the mid-price, halfway between these two
prices. The authors measure it from 0.1 second to ten minutes after every trade in US stocks and find a quick fall. After one second 17 basis points
(bp, hundredths of a percent) of the dollars traded were left in 2000, 0.16 in 2012 and 1.46 in 2015 (pp. 10–11; Figure 3 shows only about 0.9 for
2015, we keep the number of the text). According to their regression, nothing is left for large stocks after 96 seconds in 2000 and after 3 in 2015,
and for small stocks after 128 and 18 (p. 4). The journal version has 1.9 bp in 2010 and 1.0 in 2017, after 0.1 second.

## Reproduction

The quotes of US stocks must be bought, so we could not recompute the number. We use the same formula (equation 2) on eight cryptocurrency futures
without an end date at Bybit, with every trade and a book every 0.1 second. *Fine* and *coarse steps* are two halves of the contracts, sorted every
day by the size of the price step relative to the price; coarse ones stand in for small stocks. On the ten development days, January to June 2023, the
curve had **the same shape at another level**: it fell at once, but after a second it was at −0.73, not at 1.46. **The fall per second depends on one
point.** Table 2 of the paper has 0.65 bp for large and 0.57 for small stocks (2015). We found 0.25 with fine and 0.56 with coarse steps, but only
0.14 and 0.29 without the point at 0.1 second ([table](results/regression.csv)).

## After the sample

***Reversed* means that the result is below zero in another market, not that time turned a profit into a loss.** On 86 days, June 2023 to December
2026, the passive side lost 0.63 bp within a second (interval −0.72 to −0.54). Our data would have shown even a tenth of the 1.46.

<!-- table curve: Seconds, Paper, Development days, All together, t, Fine steps, Coarse steps, Smaller than the queue, Whole best price -->
| Seconds | Paper | Development days | All together | t | Fine steps | Coarse steps | Smaller than the queue | Whole best price |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.00 | 2.00 | 1.04 | 1.17 | 23.0 | 1.98 | 4.78 | 1.43 | 4.46 |
| 0.10 | 1.30 | −0.17 | −0.21 | −8.08 | −0.16 | 0.18 | −0.41 | 0.15 |
| 0.20 |  | −0.53 | −0.52 | −19.1 | −0.54 | −0.34 | −0.84 | −0.31 |
| 0.50 |  | −0.68 | −0.59 | −16.4 | −0.62 | −0.44 | −1.03 | −0.33 |
| 1.00 | 1.46 | −0.73 | −0.63 | −16.1 | −0.64 | −0.56 | −1.14 | −0.38 |
| 5.00 |  | −0.68 | −0.70 | −11.1 | −0.73 | −0.77 | −1.33 | −0.49 |
| 15.0 |  | −0.68 | −0.70 | −7.64 | −0.75 | −0.70 | −1.39 | −0.44 |
| 60.0 |  | −0.79 | −0.64 | −4.73 | −0.62 | −0.70 | −1.45 | −0.32 |
| 600 |  | 0.30 | −0.42 | −1.45 | −0.22 | 0.078 | −1.53 | 0.74 |
<!-- /table -->
*Basis points; above zero the passive side, which waits in the book, gains. The row for 0 seconds is the effective spread: what the trader in a hurry
pays. "All together" is the paper's measure and adds up the dollars of all contracts on the later days; "Development days" is the same measure on the
days before them. The other columns are averages over contracts on the later days. The last two split the market orders into those smaller than what
waited at the best price and those that took all of it. Our book is up to 0.1 second old, so the first two rows are rough.*

- **There is no time to get out.** The loss is there after 0.2 second and lasts for a minute; after ten minutes it cannot be distinguished from zero.
  The fall of 0.37 per second depends on the first point; without this point it is 0.15 (fine) and 0.29 (coarse).
- **The loss does not come from one contract or one year.** The average is below zero in each contract, from −0.25 to −0.74
  ([table](results/contracts.csv)), and in each half-year, from −0.51 to −0.83 ([table](results/calendar.csv)). But in the two small contracts, ROSE
  and ENJ, the passive side gained on 48% and 43% of the days. There the loss may be chance.
- **No change with time is shown.** The yearly fall is −0.03 (interval −0.15 to 0.09); the 0.13 of US stocks from 2010 to 2017 does not fit our data.
  All our days come after the article, so we cannot compare the time before publication with the time after it.
- **Orders that fit into the queue left the larger loss.** After a second, a market order smaller than the queue left −1.14 to the passive side, and
  one that took the whole best price left −0.38. The large order moved the price further, by 4.84 against 2.56 (what it paid plus what the other side
  lost). But it also paid far more, 4.46 against 1.43, because it reached worse prices. So those who wait at the best price seem to bear most of the
  loss. The table has no test of this difference, and *why it exists is open*. The number of dollars in an order does not seem to explain it: see the
  next line.
- **Two tests gave no answer.** Coarse steps leave 0.08 more than fine ones (−0.07 to 0.24), and counting orders instead of dollars adds 0.07 (−0.28 to 0.42).

## Can it be traded?

No, and the reason is the size of the loss, not a lack of data. We made up both rules below. They use orders of 10,000 dollars that arrive 0.1 second
late.

**Waiting.** Every ten seconds this rule places a buy and a sell order at the best prices, and withdraws them after ten seconds. The public data do
not show the places in the queue, so the table gives four answers to the question of when an order is filled:

<!-- table maker: Price steps, Filled, % filled, After 1 s, After 60 s, Two maker fees off, Out at the market, Break-even fee -->
| Price steps | Filled | % filled | After 1 s | After 60 s | Two maker fees off | Out at the market | Break-even fee |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fine | front | 72.8 | −0.45 | −0.58 | −4.45 | −9.93 | −0.23 |
| fine | middle | 53.1 | −1.00 | −1.28 | −5.00 | −10.5 | −0.50 |
| fine | back | 51.1 | −1.07 | −1.35 | −5.07 | −10.6 | −0.54 |
| fine | through | 49.2 | −1.17 | −1.46 | −5.17 | −10.7 | −0.58 |
| coarse | front | 43.3 | −0.87 | −1.20 | −4.87 | −17.2 | −0.44 |
| coarse | middle | 34.2 | −1.95 | −2.25 | −5.95 | −18.2 | −0.98 |
| coarse | back | 33.4 | −2.04 | −2.32 | −6.04 | −18.3 | −1.02 |
| coarse | through | 32.4 | −2.21 | −2.48 | −6.21 | −18.4 | −1.10 |
<!-- /table -->
*Basis points per fill. "Front": the order is filled first at its price; "back": after all orders that came before it; "through": only when the price
passes it. "Two maker fees off": the position is closed at the mid-price, and each fill pays the fee of 2. "Out at the market": a market order closes
the position and pays for the book and the fee. A number below zero in the last column is a rebate.*

- **Every line loses before fees**, on average 1.56 at the end of the queue. Whoever closes with a market order at the
  [fees](../../catalogue/fees.csv) of a regular client loses 14.4.
- **The rebate it would take** is 0.2 to 0.6 with fine and 0.4 to 1.1 with coarse steps, if closing the position costs nothing but the fee. If it is
  closed with another resting order that loses as much, the rebate must be twice as large.
- **What clients pay.** A regular client pays 2 per filled resting order, the best public tier 0. Market makers have to apply, but Bybit publishes its
  rates. According to its page of [7 December 2026](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program)
  it returns 0.20 to 0.50 in the most traded contracts and 0.20 to 0.60 in others, the most to those with 1% of the weighted resting volume. From
  [August 2025](https://announcements.bybit.com/en/article/bybit-fee-structure-update-for-pro-and-market-maker-clients-blt06875b6d623e7581/) it was
  0.075 to 0.25 in the most traded and up to 1.25 in the least traded. We did not find earlier rates.
- **Where something could be left.** In Bitcoin, Ether, Dogecoin and XRP ([same
  group](https://www.bybit.com/en/help-center/article/Group-Fee-Structure-Symbol-Grouping)) the average dollar lost 0.59 to 0.70, more than 0.50. The
  order at the very front lost 0.17, 0.36, 0.34 and, in XRP, nothing: the first place together with the highest rebate might pay, if closing the
  position costs nothing. In ROSE and ENJ the average dollar lost 0.55 and 0.25, less than today's 0.60, but our orders lost 1.83 and 1.09 even at the
  front ([table](results/contracts.csv)).

**Following.** The opposite rule trades in the direction of an unusual amount of market orders and holds for 15 seconds. The price does move on in
that direction, by 0.63 after a minute (t = 12.5), but half of that comes within the first 0.1 second ([table](results/horizon.csv)). An order 0.1
second late keeps 0.29, pays 11.0 to walk through the book, and loses 21.8 after regular fees, 14.7 after the best public ones
([table](results/delay.csv)).

## Who pays

**In the authors' view.** Traders in a hurry pay the spread, and part of it goes on to those who know more: "Liquidity providers do not earn effective
spreads because of losses to information" (p. 10). They name fast traders (p. 2). They explain the lower profits by competition in price and speed; in
2012 even in US stocks the liquidity providers lost money once more than a second had passed (p. 11). Where the price step limits competition, more is
left: a spread of one cent adds 3.31 bp in large stocks below 10 dollars (Table 9).

**In the data** the owner of the resting order pays. The fill earns 1.17, and within a second the price moves 1.80 against it, the sum of 1.17 and
0.63. *Evidence*; the split is rough, but the 0.63 is not. In other markets we find such losses too: 0.62 after ten seconds on [Binance's
futures](../order-flow-imbalance), and on [its spot market](../market-making) two half-spreads by the end of the second of the fill and 3.5 by the end
of a session of 200 seconds. The trader in a hurry wins these 0.63 but pays a fee of 5.5, so two regular clients both lose and the exchange earns.
Winners include [fast orders that hit an outdated price](../exploratory-latency). In a [crash](../intraday-crash-reversal) waiting buyers are filled,
and in that study the price did not come back.

**Why they accept it.**
1. *Waiting is cheaper than hurrying.* With fine steps a filled order from the end of the queue cost 3.35: its loss after a minute plus its fee. A
   market order cost 7.5 for the book and the fee ("After 1 s" minus "Out at the market" in the table above, minus the maker's fee). With coarse steps
   it is 4.3 against 14.3. But only 51% and 33% were filled. Whoever then buys at the market pays 5.4 and 10.9 in all, a fifth to three tenths less
   than by hurrying (see the proof). *Evidence from simulated orders, for somebody without a view on the next move. That many owners are such traders
   is a hypothesis.* In the model of Li, Wang and Ye ([2021](https://ideas.repec.org/a/eee/jfinec/v141y2021i3p968-980.html), abstract) programs that
   try to save costs wait too, but fast traders dominate where the spread is one step.
2. *Rebates.* A dealer with the best contract gets back up to 0.50 of the 0.63. *The rates are public, who gets them is not.*
3. *The average hides the skilled.* With fine steps the loss is 0.45 at the front of the queue and 1.07 at its end. On Binance, with real orders,
   Albers and others ([2025](https://arxiv.org/abs/2502.18625), abstract) find that the likelier an order is to be filled, the worse its return. *That
   some earn is a hypothesis.*

**What changed.** The 1.46 and the −0.63 come from different markets and different years. Profits can shrink because the first result was luck,
because readers learned from it, because costs or rules changed, or because the loser left. For US stocks we can test none of these four. Our own
years show no clear change, although the market did change:
- *Fees and rebates.* A regular client paid 1 for a filled resting order in March 2023 and 2 from August at the latest ([our list](../../catalogue/fees.csv)); the 0.63 is before fees. A market order still costs 3.5 more in fees, so that reason to wait stayed. The top rebate for the
  most traded contracts rose from 0.25 in August 2025 to 0.50 in December 2026.
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced that a message from an institution now needs
  5 milliseconds for the way there and back, down from 30. The loss was 0.56 in the half-year before and 0.58 in the one after.
- *Orders for people only.* Selected market makers could offer prices that [programs cannot hit](https://www.bybit.com/en/help-center/article/Retail-Price-Improvement-RPI-Order). In our data they appear from 2025 on and only in ETC and ENJ (2.6% of the dollars in late 2026, averaged over the eight contracts), so they cannot have moved the 0.63. Bybit [announced their end](https://announcements.bybit.com/en/article/new-fee-structure-rpi-phase-out-passive-liquidity-protection-plan--arta469efa4263c/) for 15 December 2026. *That dealers fear programs is a hypothesis.*

## What Lean proves

[`RealizedSpreadTerm.lean`](RealizedSpreadTerm.lean) describes one trade. The trader in a hurry may know where the price will go. The quotes learn
this news after a random time (exponential law), and they learn large news as fast as small news. Nothing else moves the price for or against the
trade on average. The expected realized spread is then the half-spread minus an impact that grows with time. If in the end the news costs the waiting
side more than the half-spread, there is a profit before one moment and a loss after it; quotes that learn twice as fast halve that time. On average a
waiting order earns money after costs exactly when the half-spread exceeds these costs and either the news takes no more than the difference or the
order is closed in time. If the costs reach the half-spread, no speed helps: the average dollar earned 1.17, a regular client's maker fee is 2. Left
out: orders are filled more often when the price is about to pass.

**What went wrong.** [`RealizedSpreadTermOutcome.lean`](RealizedSpreadTermOutcome.lean) asks two questions. *Does waiting earn money?* It does exactly
when what is earned at the fill plus the rebate exceeds the average move against the order. That move was 1.80, and only 1.17 was earned. *Why wait
then?* Take a buyer who first waits, and buys at the market if nobody has sold to them. If this buyer has no view on the next move, the rises in price
that they miss while their order is not filled cost exactly as much as the price takes from the filled orders, before the half-spread that these earn.
Waiting is then cheaper exactly when the loss per fill plus the maker's fee is less than the half-spread plus the taker's fee. With our numbers this
buyer then pays 70% to 80% of the cost of a market order. An average buyer should hurry only when expecting a rise above 2.1 (coarse steps: 3.3), over
three times the 0.63 that our signal predicts on average. We assume, but do not show, that a later market order costs the same, and that this buyer is
filled as often and loses as much as our orders (loss a minute after the fill).

## Deviations and limits

- **What could overturn the result:** first place in the queue together with a high rebate, a forecast that withdraws the order in time, or a reaction faster than our 0.1 second. We reject the average resting order, not every dealer.
- **Another market and other years.** The journal version uses another sample than the version that we could read. Every day counts the same here; the
  paper adds up the dollars of a year.
- **One market order counts once** at its average price; the paper counts its parts. Orders that met the hidden offers for people only are included.
  Orders without a valid book in the ten minutes after them, 0.5% to 2.0% of all, are left out ([table](results/calendar.csv)).
- **Fills are simulated.** Nobody reacts to our orders, and our own size is not counted in the queue. No table includes rebates.
- **Known when the design was written:** the development days. There all eight contracts kept less per dollar than per order; the later days do not confirm it. A loss was expected after Albers and others and [our study](../market-making) of Binance's spot market.
