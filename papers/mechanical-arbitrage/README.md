# Two contracts on the same asset: does speed close the gap between them, or only win it?

Budish, Cramton and Shim (2015), [The High-Frequency Trading Arms Race](https://doi.org/10.1093/qje/qjv027), *Quarterly Journal of Economics* 130(4),
1547–1621. We read the journal version ([open copy](https://hdl.handle.net/1814/38326)) and its
[appendix](https://ericbudish.org/files/online_appendix_high_frequency_trading_arms_race.pdf). We found no code by the authors, although a
[draft](https://conference.nber.org/conf_papers/f69665.pdf) promised some (p. 10).

> **Summary.** Two contracts on the same asset sometimes move apart for an instant. The paper shows that the race for speed closed these gaps faster
> but did not make them smaller. The original data are not public, so we measured two Bitcoin futures of the exchange Bybit, from 2023 to 2026. The
> average gap brought 0.73 basis points (hundredths of a percent); in the paper it promised 0.74. As in the paper, there are more gaps when the price
> moves more. The difference is that here the gain shrinks, by about 10% a year. The gaps cannot be traded at public fees: a tenth of a second later,
> the prices at which one can really buy and sell leave no gain, and the four fees take another 22 basis points, or 8 at the best public rate. Being
> faster does not help. The payers are the owners of waiting orders in one of the two contracts, the inverse one: they lose 0.82 basis points more
> when somebody trades with their order while a gap is open. The authors argue that they pass this loss on to investors through a wider spread; we did
> not measure that.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2005-01 to 2011-12 | 2023-06 to 2026-12 |
| **Profit per gap between two contracts on the same asset, per dollar in each leg, before fees**, basis points | 0.74 | 0.73 (22.0)\* |
| Correlation of the number of gaps in a day with the distance that the price travelled, correlation | 0.93 | 0.81 (4.6)\* |
| Correlation of the two returns over a minute minus that over 0.1 second, correlation | 0.52 | 0.23 (12.3)\* |
| Extra loss of a resting order in the inverse contract, 5 seconds after it was hit on the side of an open gap, basis points |  | 0.82 (4.0)\* |
| Both legs at the market 0.1 second late: profit at mid-prices, and after the book and four fees, basis points per round trip |  | 0.88 (13.2)\* |
| … the same after trading costs |  | −22.2 (−146.5)\* |
| Change of the profit per gap, % per year |  | −10.4 (−3.8)\* |

\* the 95% interval excludes “no effect”.

- Size against the published number: 98% (95% interval 88% to 109%). Another market or period is used, so a difference may come from the market and not from time.

![Profit per gap between two contracts on the same asset, per dollar in each leg, before fees over time](results/effect.svg)

Data: 628 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A future and a fund on the S&P 500 are worth the same. Over a minute their returns had a correlation of 0.98 in 2011, over a millisecond 0.008: one
moves first, and for a moment the late one is too cheap or too expensive. The authors look for every such gap from 2005 to 2011 that is left after
subtracting half of the spread of each contract (a spread is the distance between the best buying and the best selling price). They count about 800
gaps a day, worth some 75 million dollars a year (p. 1568). Competition decides who gets this profit but does not remove it. In their view the cause
is a rule of the exchanges: they process messages one after the other.
- **Gaps close faster but do not get smaller:** a median of 97 milliseconds became 7, the median profit stayed at 0.08 index points or 0.65 bp (basis
  points, 0.01%; p. 1571).
- **Their number follows the market:** the distance that the price travels in a day (the sum of all its moves, up and down) explains 87% of the
  variation of this number (p. 1574).

## Reproduction

The data of the two US exchanges are not public, hence the verdict *not testable*. We use the same rule on two Bitcoin futures without an end date at
Bybit: the *perpetual*, settled in the digital dollar USDT, and the *inverse* contract, settled in Bitcoin. Our data show the order book, the list of
waiting orders, every 0.1 second. The usual distance between the two prices is an average over the last seconds or minutes. A gap is open when one
contract can be bought and the other sold at least 0.41 bp better than this usual distance; this corresponds to the 0.05 index points of the paper.
The gap must be there in two books in a row, because the books of the two contracts are not recorded at the same instant. We wrote the code with ten
days of early 2023; the data of the last column were opened after that.

<!-- table paper -->
| Number | Paper | Development days | Later days |
| --- | ---: | ---: | ---: |
| Profit promised by a gap, median, bp | 0.65 | 0.81 | 0.68 |
| … mean, bp | 0.74 | 0.95 | 0.77 |
| … 99th percentile, bp | 1.80 | 2.77 | 1.98 |
| Profit kept, mean, bp |  | 0.89 | 0.73 |
| Gaps a day, mean | 801 | 5,457 | 11,823 |
| Gaps that closed in time % | 100.0 | 96.6 | 94.7 |
| Opened by the liquid contract % | 88.6 | 62.6 | 55.6 |
| Correlation over 0.1 s | 0.46 | 0.35 | 0.45 |
| Correlation over 1 s | 0.69 | 0.70 | 0.79 |
| Correlation over 60 s | 0.98 | 0.96 | 0.98 |
<!-- /table -->
*Paper: Table I, p. 1569; correlations of 2011: appendix, p. 3; index points as bp of the average index, 1,224 ([Shiller](https://shillerdata.com/)).
Ours: averages over days; a gap is closed when the mid-prices are back at their usual distance.*
- **The size of a gap is close to the paper's**, in another market and decade: the average gap promised 0.95 bp on the development days and 0.77
  later, against 0.74. One reason is that both studies count only gaps of at least 0.41 bp. The numbers of gaps cannot be compared, because the paper
  subtracts much more: its two half-spreads, 0.175 index points (appendix, p. 5), are ten times our 0.13 bp of early 2023.
- **The size hardly depends on the day.** On one of the ten days the price travelled 39%, and 1,144 gaps had a median of 0.79 bp. On another it
  travelled 729%, and 19,178 gaps had a median of 0.84 (`results/days.csv`).
- **Correlation breaks down in the same way.** Binance records the quotes of its Bitcoin perpetuals to the millisecond. On two days the correlation
  between two of them was 0.013 and 0.0037 over 1 millisecond, and 0.44 and 0.47 over 100 (`results/exact.csv`); the paper has 0.0080 and 0.46.
- **The gaps close much more slowly than in the paper.** In early 2023 the median gap stayed open for 6.0 seconds at Bybit, and for 4.3 and 18.5
  seconds on the two days at Binance. The likely reason is the fee: four orders cost a regular client 24 bp and the largest clients 14, but only one
  gap in a hundred promised more than 2.8.
- **Promised and kept.** The paper reports what a gap *promises* when it opens, which is above zero by definition. Our main number is what the gap
  *kept*. This is the promise if the distance came back to its usual value within a time limit, which is as long as the window of the average;
  otherwise it is the result at the time limit. If distances did not come back, this number would not be above zero.

## After the sample

All our days are later than the paper's publication, so we cannot compare the time before and after it. *Present* means that the effect is above zero
in this other market. It says nothing about the paper's own gaps today.

<!-- table years -->
| Half-year | Days | Kept per gap, bp | Promised, median | Gaps a day | Travelled, % | Seconds open, median | Gone in the next book % | Correlation 1 s | Half-spreads, bp | Before fees at 0.1 s | Four regular fees | Four best fees | Extra loss when stale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023, first half | 11 | 0.89 | 0.81 | 5,101 | 191 | 6.02 | 12.3 | 0.70 | 0.13 | 0.74 | 24.0 | 13.8 | 0.36 |
| 2023, second half | 13 | 0.89 | 0.77 | 6,086 | 223 | 4.67 | 15.7 | 0.74 | 0.097 | 0.51 | 22.6 | 11.7 | 1.92 |
| 2024, first half | 12 | 0.79 | 0.71 | 12,498 | 493 | 2.25 | 19.7 | 0.80 | 0.056 | 0.21 | 22.0 | 10.0 | 0.86 |
| 2024, second half | 12 | 0.72 | 0.66 | 11,790 | 314 | 2.27 | 21.2 | 0.80 | 0.045 | 0.29 | 22.0 | 7.90 | 0.74 |
| 2025, first half | 12 | 0.67 | 0.68 | 11,979 | 407 | 4.10 | 18.6 | 0.80 | 0.022 | 0.011 | 22.0 | 7.20 | 0.81 |
| 2025, second half | 12 | 0.70 | 0.67 | 8,238 | 294 | 7.72 | 11.4 | 0.77 | 0.010 | −0.12 | 22.0 | 6.70 | 0.53 |
| 2026, first half | 12 | 0.63 | 0.61 | 16,770 | 378 | 2.16 | 25.5 | 0.84 | 0.050 | −0.72 | 22.0 | 6.60 | 0.62 |
| 2026, second half | 12 | 0.66 | 0.62 | 16,704 | 360 | 1.84 | 28.0 | 0.83 | 0.020 | −0.49 | 22.0 | 6.51 | 0.18 |
<!-- /table -->
*The first line contains the ten days with which the code was written, the first of which only serves to compute the average, and one later day. Fees
are averages of the half-year. "Before fees": the profit of a trade of 10,000 dollars in each of the two contracts (its two legs), 0.1 second late, at
the prices of the waiting orders.*
- **The size is the paper's.** A gap kept 0.73 bp (interval 0.65 to 0.80); in the paper it promised 0.74. This match does not mean much, because both
  studies count only gaps of 0.41 bp or more. What the result mainly shows is that distances come back: 95% of the gaps closed in time. The number of
  gaps still follows the market: its correlation with the distance that the price travels is 0.81, against 0.93 in the paper, with a wide interval
  (from 0.39 up to the largest possible value, 1).
- **Here the size does shrink**, by 10.4% of its average a year (4.0 to 16.7; t = −3.8, the estimate divided by its standard error). The paper saw no
  fall in seven years. The median gap promised 0.81 bp in early 2023 and 0.62 in late 2026; if one counts only the part above the minimum of 0.41,
  nearly half of it is gone. Our method of measuring could explain a part of this: the average that defines the usual distance covered 300 seconds on
  most days of 2023 and 10 to 120 in 2026, and a shorter average finds smaller gaps. But it does not explain all of it: on four days of autumn 2025
  that also had an average over 300 seconds, a gap kept 0.72 to 0.79, less than on most days of 2023 ([days](results/days.csv)).
- **They close faster at the end, but not steadily.** The median gap was open for 6.0 seconds in early 2023, 7.7 in late 2025 and 1.8 in late 2026;
  the share of gaps that were gone in the next book was 12%, 11% and 28%. Gaps close faster when the price moves more. If we take that into account,
  only the decline of the size is clear (our own check, not in a table).
- **Correlation breaks down as in the paper:** it falls by 0.23 between intervals of a minute and of a tenth of a second (paper: 0.52; our number is
  too small, see the limits). Over one second it rose from 0.70 in early 2023 to 0.83 in late 2026.

**Which reasons for the decline can we separate?** Luck in the authors' sample plays no part, since we do not use that sample. We measure the gaps
before fees, so lower fees cannot shrink them directly; they can do so only by making smaller gaps worth a trade for somebody. More or better
competitors could explain both the smaller gaps and the higher correlation, but this is a hypothesis: we do not see who trades, and in the authors'
model neither speed (p. 1592) nor the number of firms (p. 1583) changes the prize, that is, the total profit that can be won in the race. The loser is
still there on average (see below). Gaps between the direct purchase of a coin (spot) and its perpetual look similar: since May 2025 they have kept
0.56 bp for Bitcoin and 0.61 for Ether ([pairs](results/pairs.csv)).

## Can it be traded?

**No.** The trade is to buy the cheap contract and sell the expensive one, 10,000 dollars each, 0.1 second after the gap was seen, and to close both
positions when the distance is back at its usual value. This takes four orders at the market, that is, orders that accept the prices on offer. The
paper leaves out fees, "which on net would increase costs" (p. 1567, note 13). The trade fails because the gap is small and the costs are high, not
because of a lack of data: after all costs the result is −22.2 bp per round trip (−22.5 to −21.8). The steps, from [both legs](results/both_legs.csv):
- **At mid-prices the trade earns 0.88.** A mid-price is the middle between the best buying and the best selling price. This number differs from the
  0.73 above for three reasons: it is measured 0.1 second later, it does not subtract the half-spreads, and it includes the overshoot, the extra gain
  when the distance moves beyond its usual value on its way back.
- **The order book takes all of it.** The waiting orders at the best price are worth only 7,147 dollars on the side that has less (median), so an
  order of 10,000 also has to accept worse prices, and the four orders together pay 0.90. What remains is −0.02 (t = −0.1), which cannot be
  distinguished from zero. It was +0.74 in early 2023 and −0.72 and −0.49 in the two halves of 2026, when the trade lost money even before fees.
- **Public fees make it impossible.** Four regular fees are 22 bp now. The best public ones fell from 13.8 in early 2023 to 6.5 in late 2026, still
  about ten times what a gap promises. With the best public fees the result is −8.3 on average over all days.
- **Speed does not help.** With no delay the same trade earns 0.20 before fees (t = 1.0) and loses 8.1 after the best public fees. It would break even
  at a fee of 0.05 bp per order. A tiny order, which pays only the half-spreads (0.11 of the 1.14 that it earns at mid-prices), would break even at a
  fee of 0.26. The best public fees are now 1.25 for one contract and 1.5 for the other.
- **Not counted:** 8 of the 86 days, all in 2025, on which the visible book had too few orders for some of ours (leaving them out probably makes the
  trade look better than it is), and funding, the payments between the buyers and sellers of such a future. One can sell a perpetual short without
  borrowing.

## Who pays

**In the authors' view.** The first to pay are the owners of resting orders, orders that wait in the book, when their price is a moment old. To make
up for this they ask for a wider spread, so in the end investors pay: "all of the expenditure by trading firms on speed technology (RHS) is ultimately
borne by investors via the cost of liquidity" (p. 1590).

**In the data.** A resting order in the inverse contract that is hit (filled by somebody who trades at once) on the side of an open gap loses 0.82 bp
more within five seconds than one that is hit at another moment (0.33 to 1.31, t = 4.0). The average is above zero in every half-year, but it depends
on a few days: single values such as 1.92 in late 2023 and only 0.18 in late 2026 say little on their own. *This is evidence for the authors' view,*
with three reservations. First, gaps stay open for seconds, so almost half of the dollars traded in that contract are traded while a gap is open (our
count, not in the saved tables). So the number compares two halves of all trades, not rare attacks on a price that is a moment old. Second, the liquid
contract, the perpetual, opens only 56% of the gaps, against 89% in the paper; in the others the inverse contract itself moved more, so its quotes
were not the late ones. Third, we see no names and no fees. The second group of payers are those who trade the gap with public fees: they pay the
exchange ten to thirty times the prize.

**Why they accept it.** The owner of a resting order also earns the spread from everybody who trades for other reasons. When a resting order is
filled, its owner now pays 2 bp as a regular client and nothing in the best public tier ([our list](../../catalogue/fees.csv)); the other side, who
trades at once, pays in both cases. A loss of a fraction of a basis point can be part of a profitable business, or be covered by a wider spread or a
payment from the exchange: this is a *hypothesis, and we measure neither.* There is evidence from other markets (we read only the abstracts).
Foucault, Kozhan and Tham ([2017](https://doi.org/10.1093/rfs/hhw103)) find that currency markets are less liquid on days when more of the gaps come
from late prices and arbitrageurs are faster. Shkilko and Sokolov ([2020](https://doi.org/10.1111/jofi.12969)) find lower trading costs when bad
weather removes the advantage of the fastest traders. In London, Aquilina, Budish and O'Neill ([2022](https://doi.org/10.1093/qje/qjab032)) put the
cost of such races at about 0.5 bp of all trading.

**What changed.**
- *Fees.* The best public fee for an order at the market fell from 3 bp in March 2023 to 1.8 in August 2024 and, in December 2026, 1.25 and 1.5 ([our
  list, with sources](../../catalogue/fees.csv)). In the authors' model a tax on trades that is larger than the largest gap ends the race (p. 1609). A
  fee works like such a tax, which could explain why gaps stay open for seconds. That lower fees made the gaps smaller is also a *hypothesis*.
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced a faster connection for market makers, with
  5 milliseconds for a message and its answer. Gaps closed faster in 2026 than in late 2025, but the price also moved more, so we have not shown that
  the connection is the cause.
- *Price step.* Until March 2025 the smallest possible price step of the inverse contract was larger than that of the perpetual; now it is the same
  (we see this in the books and found no announcement). The two half-spreads together fell from 0.13 to 0.02 bp, though not steadily.

## What Lean proves

[`MechanicalArbitrage.lean`](MechanicalArbitrage.lean) contains the core of the authors' model (section VI) and the arithmetic of the trade. The model
has no fees. We assume its profit equations, and we assume that distances return.
- **A spread without private information.** All firms see the news at the same time and bear no risk. Still, exactly one spread balances the market,
  and it is above zero, because the firm with the resting order must win a race to withdraw it (Proposition 1).
- **Speed does not shrink the prize** if the jumps of the price and the investors stay the same and competition leaves every firm only what its speed
  costs; investors pay all of it (Propositions 3 and 5). Here the price travelled more in 2026 than in early 2023, so the jumps probably changed, and
  the theorem does not exclude smaller gaps.
- **What decides whether a gap pays.** When the distance returns, the pair of positions earns practically the gap, wherever the market goes. The trade
  pays exactly when this is more than four orders cost in the book and in fees.

**What went wrong.** [`MechanicalArbitrageOutcome.lean`](MechanicalArbitrageOutcome.lean) adds the fee to the paper's prize. Suppose that waiting
makes no kind of gap better. Then a trader can earn money with some speed and some choice of gaps exactly when some gaps leave more than four fees
without any delay. So a fee works like a wall: gaps below it earn nothing, however fast the trader is and however carefully they choose. A lower fee
adds at most the saving on the gaps that pay at the lower fee.

Four of the best public fees cost 8.3 bp on average, and one gap in a hundred promises over 1.98. So on a day with these averages at most one gap in a
hundred pays, plus the gaps that keep over 5 bp more than they promised, which is twenty times the average overshoot. Whoever takes every gap with
orders at the market and still earns money must pay less than a seventh of that fee.

*Assumed:* that a day has these averages, and that waiting never helps; we saw the latter only on average, at five delays. *Not covered:* the largest
gaps, how many gaps overshoot by 5 bp, a choice made after the opening of the gap, trading with resting orders, and the first book in which a gap
appears.

## Deviations and limits
- **Another market:** one exchange instead of two in two cities, and fees far above spreads. At Bybit we cannot see how durations below 0.1 second
  change, except through the share of gaps that are gone in the next book (20% on the later days). We have exact times for only two days, and the
  clocks of Binance's markets may differ.
- **The length of the average** is chosen as in the paper: it is the time after which averaged returns have a correlation of 0.99, here on the four
  sampled days before. This gives 300 seconds on most days of 2023, 10 to 120 in 2026; the paper needed less than a minute in 2011 (appendix, p. 3).
  Another length could change the measured decline.
- **The minimum of 0.41 bp stays fixed**, so a stable promised profit is partly a result of the method. What a gap kept can be below zero, so it is
  the stricter test. Gaps can overlap, the orders that we trade with stay in the recorded book, and for one of the contracts the delay of "0.1 second"
  is in fact only half to three quarters of that.
- **The result depends on one pair of contracts.** For Bitcoin and Ether spot against their perpetuals we have data only from 2025 on
  (`results/pairs.csv`). The two books are not recorded at the same instant, so our estimate of the correlation over 0.1 second counts all overlapping
  intervals. This makes the measured breakdown too small.
- **Known when the design was written:** the fees until 2026, that Bitcoin became much more expensive after 2023, the designs of other studies that
  use the same days, and later work on races in London. We had not seen any gap, profit or correlation after 8 June 2023.
- **What could overturn this:** the names and fees of the traders, a pair on two exchanges, or books in milliseconds for all years. A private fee near
  zero would have made the trade pay before 2025, but not in 2026.
