# How long can a market maker hold a position?

Conrad and Wahal (2020), [The term structure of liquidity provision](https://doi.org/10.1016/j.jfineco.2019.09.008), *Journal of Financial Economics*
136(1), 239–259. We read and cite the [open working paper](https://conference.nber.org/conf_papers/f90128/f90128.pdf) of September 2016. Of the
journal version we know only the [abstract](https://ideas.repec.org/a/eee/jfinec/v136y2020i1p239-259.html). We found no code.

> **Summary.** One second after a trade, the maker who was filled has already lost money. On eight crypto futures at Bybit, from June 2023 to December
> 2026, the passive side is by then down 0.63 basis points of the value traded, before any fee. No contract and no half-year has an average above
> zero, and we see no clear change over time. In US stocks the paper still had 1.46 left for the maker in 2015, but those data must be bought, so ours
> is a test on another market. At the usual fees resting orders can't be traded for a profit: only a rebate above 0.63 would cover the average loss,
> and in the most traded contracts Bybit pays its largest market makers at most 0.50. It is different for a trader who has to trade anyway and doesn't
> know where the price is going. Our simulated orders suggest that waiting first would cost them 20% to 30% less than a market order.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is −43% of the published one (95% interval −49% to −37%). It comes from another market or period, so a difference need not be decay.

![What the passive side has left one second after a trade over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`371311b`](https://github.com/SamoraDC/AlphaOnTrial/blob/371311b0fa/papers/realized-spread-term/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

When a seller hits your bid, you are ahead by half the spread, and from then on the price decides how much of it you keep. What you have left some
time later, valued at the mid-price, is the *realized spread*. Conrad and Wahal follow it in US stocks from 0.1 second to ten minutes after every
trade. It drops fast, and makers have less and less time to get out. By the authors' regression the gain in large stocks was used up after 96 seconds
in 2000 and after 3 in 2015, in small stocks after 128 and 18 (p. 4).

One second after the trade, 17 basis points of the dollars traded were still there in 2000, 0.16 in 2012 and 1.46 in 2015 (pp. 10–11). We measure
ourselves against the last number. It comes from the text, although Figure 3 shows only about 0.9 for the same year. The journal version reports 1.9
for 2010 and 1.0 for 2017, both after 0.1 second.

## Reproduction

At Bybit we get a curve of the same shape, only lower. The quotes of US stocks must be bought, so we took the paper's formula (equation 2) to [eight
perpetual futures](../../docs/EXCHANGES.md), for which every trade and a book every 0.1 second are public. On the ten development days, January to
June 2023, the maker's gain drops at once, as in the paper, but one second after the trade it is at −0.73, where US stocks had 1.46.

The paper reports large and small stocks separately. The nearest thing we have is the price step. Every day we split the contracts in two halves by
the size of their step relative to the price, and the *coarse* half plays the small stocks. In Table 2 of the paper the realized spread falls by 0.65
basis points per second in large stocks and by 0.57 in small ones (2015). Ours falls by 0.25 with fine steps and by 0.56 with coarse ones. Don't read
much into that, though. It hangs on a single point, and without the one at 0.1 second we are at 0.14 and 0.29 ([table](results/regression.csv)).

## After the sample

A second after the trade the passive side was down 0.63 basis points, with an interval from −0.72 to −0.54, on 86 days from June 2023 to December
2026. If makers at Bybit had kept even a tenth of the 1.46, we would have seen it. The verdict *reversed* only says that the result is below zero in
another market. It doesn't say that time turned a profit into a loss.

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

*Basis points, positive when the passive side gains. At 0 seconds the table has the effective spread, which is what the taker pays. "All together" is
the paper's measure, with the dollars of all contracts added up, on the later days, and "Development days" is the same for the days before. All other
columns average over contracts on the later days. The last two separate market orders that were smaller than the queue at the best price from those
that took all of it. Our book can be 0.1 second old, so the first two rows are rough.*

So there is no time to get out. The maker is behind after 0.2 second and still behind after a minute, and only after ten minutes can we no longer tell
the loss from zero. (The fall of 0.37 per second depends on the first point again. Without it we get 0.15 with fine and 0.29 with coarse steps.)

It isn't the work of one contract or one bad year. The averages of the contracts go from −0.25 to −0.74 ([table](results/contracts.csv)) and those of
the half-years from −0.51 to −0.83 ([table](results/calendar.csv)). Only in ROSE and ENJ, the two small contracts, the loss may be chance, because the
passive side was ahead on 48% and 43% of the days. We can't show a trend either. The yearly fall comes out at −0.03 (interval −0.15 to 0.09), and a
fall of 0.13 a year, as in US stocks from 2010 to 2017, doesn't fit our data. Before and after publication we can't compare, since the article is
older than all our days.

It matters what hits you. A market order that fits into the queue leaves the passive side at −1.14 after a second, while one that takes the whole best
price leaves it at −0.38. The large order does move the price further, by 4.84 against 2.56 (what it paid plus what the other side lost). But it also
pays far more, 4.46 against 1.43, because it reaches into worse prices. So most of the loss seems to fall on orders at the best price. We have no test
of this difference and don't know the reason for it. The number of dollars in an order doesn't seem to be it: count every order the same instead of
every dollar, and the result changes by 0.07, with an interval (−0.28 to 0.42) that leaves even the sign open. Coarse price steps leave 0.08 more than
fine ones, but that test has no answer either (−0.07 to 0.24).

## Can it be traded?

At the end of the queue a resting order loses 1.56 basis points a fill before fees. Close the position with a market order, at the
[fees](../../catalogue/fees.csv) of a regular client, and the loss is 14.4. So the answer is no, and with a loss of this size more data wouldn't
change it.

This is the first of two rules, both our own, with orders of 10,000 dollars that arrive 0.1 second late. Every ten seconds it puts a buy and a sell
order at the best prices and pulls them ten seconds later. Where such an order stands in the queue is not public, so the table tries four answers to
the question of when it is filled.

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

*Basis points per fill. In the rows "front" our order is the first to be filled at its price, in "back" it comes after all orders that were there
before it, and in "through" only once the price passes it. "Two maker fees off" closes the position at the mid-price and charges the fee of 2 for each
fill. "Out at the market" closes it with a market order, which pays for the book and the fee. In the last column a negative number is a rebate.*

Not one line is positive, even before fees. The break-even rebate is 0.2 to 0.6 with fine and 0.4 to 1.1 with coarse steps, and that is if closing the
position costs nothing but the fee. If the way out is another resting order that loses as much, double it.

Do makers get that much? A regular client pays 2 per fill and the best public tier 0. Rebates are for market makers who apply, at rates that Bybit
publishes. On [7 December 2026](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) they were 0.20 to
0.50 in the most traded contracts and 0.20 to 0.60 in others, with the top rate for makers who have 1% of the weighted resting volume. From [August
2025](https://announcements.bybit.com/en/article/bybit-fee-structure-update-for-pro-and-market-maker-clients-blt06875b6d623e7581/) they had been 0.075
to 0.25 in the most traded and up to 1.25 in the least traded contracts. We found nothing older.

That leaves the very front of the queue. In Bitcoin, Ether, Dogecoin and XRP, which Bybit puts in [one
group](https://www.bybit.com/en/help-center/article/Group-Fee-Structure-Symbol-Grouping), the average dollar lost 0.59 to 0.70, more than the top
rebate of 0.50. But the first order in line lost only 0.17, 0.36, 0.34 and, in XRP, nothing. With the highest rebate that place might pay, if closing
the position is free. ROSE and ENJ look better on average, with losses of 0.55 and 0.25 against a rebate of up to 0.60 today, but there our orders
lost 1.83 and 1.09 even at the front ([table](results/contracts.csv)). So what we reject is the average resting order. A dealer who can predict when
to pull the order, or who reacts faster than our 0.1 second, could still overturn this.

The second rule copies the takers. When an unusual amount of market orders goes one way, it goes along and holds for 15 seconds. The price does keep
moving, by 0.63 after a minute (t = 12.5), but half of that is over in the first 0.1 second ([table](results/horizon.csv)). An order that is 0.1
second late keeps 0.29. Walking the book costs it 11.0, and it ends with a loss of 21.8 at regular fees and 14.7 at the best public ones
([table](results/delay.csv)).

## Who pays

Between two regular clients both lose, and the exchange earns. The maker gets 1.17 at the fill, the price then moves 1.80 against them within a
second, and that makes the 0.63. (How it splits is rough, the 0.63 itself is not.) The taker wins it and hands over 5.5 in fees. Our other studies see
makers lose as well. On [Binance's futures](../order-flow-imbalance) they are down 0.62 after ten seconds, and on [its spot market](../market-making)
by two half-spreads at the end of the second of the fill and by 3.5 at the end of a session of 200 seconds. Some of the winners are [fast orders that
hit an outdated price](../exploratory-latency). In a [crash](../intraday-crash-reversal) it is the resting buyers who get filled, and in that study
the price did not come back.

Conrad and Wahal see it in a similar way. The taker pays the spread, and part of it ends up with traders who know more: "Liquidity providers do not
earn effective spreads because of losses to information" (p. 10). They name fast traders (p. 2) and put the lower profits down to competition in price
and speed. US stocks even had a year like ours: in 2012 liquidity providers lost money there once more than a second had passed (p. 11). More is left
where the price step limits competition: in large stocks below 10 dollars, a spread of one cent adds 3.31 basis points (Table 9).

Then why does anyone wait? If you need the position anyway, hurrying costs more. With fine steps a filled order from the end of the queue cost 3.35,
which is its loss after a minute plus the fee. A market order cost 7.5 for the book and the fee (in the table above, "After 1 s" minus "Out at the
market" minus the maker's fee). With coarse steps it was 4.3 against 14.3. Only 51% and 33% of our orders were filled, but a buyer who then goes to
the market still ends up at 5.4 and 10.9 in all, 20% to 30% less than by hurrying from the start. This comes from simulated orders and holds for a
trader without a view on the next move. That many makers are in this position is a hypothesis. In a model by Li, Wang and Ye
([2021](https://ideas.repec.org/a/eee/jfinec/v141y2021i3p968-980.html), abstract only) programs that try to save costs do wait, although fast traders
dominate where the spread is one step.

For dealers there may be other reasons. The best contract gives back up to 0.50 of the 0.63, and it isn't public who has one. The average may also
hide skill, because with fine steps the front of the queue loses 0.45 and the end 1.07. Albers and others ([2025](https://arxiv.org/abs/2502.18625),
abstract only), who used real orders on Binance, find that the likelier an order is to be filled, the worse its return. That some dealers earn money
remains a hypothesis.

We can't test why the 1.46 and the −0.63 are so far apart, since they come from different markets and different years. Within our own years the loss
stayed while [the exchange changed around it](../../docs/EXCHANGES.md#what-changed-at-the-exchanges). In the half-year before Bybit's faster
connections of December 2025 it was 0.56, in the one after 0.58. The maker's fee of a regular client went from 1 in March 2023 to 2 by August, but the
0.63 is before fees, and a market order still costs 3.5 more, so that reason to wait stayed. Selected market makers could also offer prices that
[programs cannot hit](https://www.bybit.com/en/help-center/article/Retail-Price-Improvement-RPI-Order). We see such offers from 2025 on and only in
ETC and ENJ. With 2.6% of the dollars in late 2026, averaged over the eight contracts, they can't have moved the 0.63. That dealers fear programs is a
hypothesis.

## What Lean proves

Some takers know something, the quotes catch up a moment later, and by then the maker has sold too cheaply.
[`RealizedSpreadTerm.lean`](RealizedSpreadTerm.lean) makes a model of this for a single trade. The news reaches the quotes after a random time
(exponential law), large news as fast as small news, and nothing else pushes the price for or against the trade on average. What the maker can expect
to have left is then the half-spread less an impact that grows with time. If the news is worth more in the end than the half-spread, they are ahead up
to a certain moment and behind after it, and quotes that learn twice as fast halve that time.

With costs, a resting order makes money on average if, and only if, the half-spread is larger than the costs and either the news takes no more than
the difference or the order is closed in time. So once the costs reach the half-spread, no speed helps. A regular client is past that point, with 1.17
earned on the average dollar and a maker fee of 2. Real markets are harsher still, because orders are filled more often when the price is about to
pass them, and the model leaves that out.

[`RealizedSpreadTermOutcome.lean`](RealizedSpreadTermOutcome.lean) does without any assumption about news. On average, resting orders make money
exactly when what they get at the fill plus the rebate exceeds the move against them, and here that was 1.17 against 1.80. The more useful theorem is
about the buyer who waits first and goes to the market if no one has sold to them. Suppose they have no view on the next move. Then the rallies they
miss while unfilled cost exactly what the price takes from the filled orders, before the half-spread that these earn. So waiting is cheaper exactly
when the loss per fill plus the maker's fee is less than the half-spread plus the taker's fee.

With our numbers this buyer pays 70% to 80% of what a market order costs. For hurrying to be better, an average buyer would have to expect a rise of
more than 2.1 basis points (3.3 with coarse steps), over three times the 0.63 that our signal predicts on average. We assume and don't show that a
market order costs the same later on, and that the buyer is filled as often and loses as much as our orders, a minute after the fill.

## Deviations and limits

- Known before the design: the development days. On them all eight contracts kept less per dollar than per order, which the later days don't confirm.
  We also expected a loss, after Albers and others and after [our own study](../market-making) of Binance's spot market.
- The fills are simulated. No one reacts to our orders, our own size isn't counted in the queue, and no table includes rebates.
- We test another market in other years, and the journal version has another sample than the version that we could read. All our days weigh the same,
  while the paper adds up the dollars of a year.
- A market order counts once here, at its average price. The paper counts its parts. Orders that met the hidden offers for people are included, and
  orders without a valid book in the ten minutes after them, 0.5% to 2.0% of all, are left out ([table](results/calendar.csv)).
