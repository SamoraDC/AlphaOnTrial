# Two contracts on the same asset: does speed close the gap between them, or only win it?

Budish, Cramton and Shim (2015), [The High-Frequency Trading Arms Race](https://doi.org/10.1093/qje/qjv027), *Quarterly Journal of Economics* 130(4), 1547–1621. We read the journal version ([open copy](https://hdl.handle.net/1814/38326)) and its
[appendix](https://ericbudish.org/files/online_appendix_high_frequency_trading_arms_race.pdf). We found no code by the authors, although a [draft](https://conference.nber.org/conf_papers/f69665.pdf) promised some (p. 10).

> **Summary.** Two contracts on the same asset sometimes move apart for an instant. The paper shows that the race for speed closed these gaps faster
> but did not make them smaller. The original data are not public, so we measured two Bitcoin contracts of Bybit, from 2023 to 2026: the average gap
> brought 0.73 basis points (in the paper it promised 0.74), and the number of gaps follows the movement of the price. The difference is that here
> the gain shrinks, by about 10% a year. It cannot be traded at public fees: a tenth of a second later nothing is left after walking through the
> book, and the four fees take 22 basis points, or 8 at the best public rate; being faster does not help. The payer is the owner of the waiting
> order in the inverse contract, who loses 0.82 basis points more when hit while the gap is open; that they charge it to investors through a wider
> spread is the authors' thesis, not something we measured.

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

Data: 628 public files, addresses and hashes in `results/results.json`. The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A future and a fund on the S&P 500 are worth the same. Over a minute their returns had a correlation of 0.98 in 2011, over a millisecond 0.008: one moves first, and for a moment the late one is too cheap or too dear. The authors look for every such gap from 2005 to 2011, after half of both spreads
(a spread is the distance between the best buying and the best selling price). They count about 800 a day, worth some 75 million dollars a year (p. 1568). Competition decides who gets this profit and does not remove it; they blame the rule that messages are handled one by one.
- **Gaps close faster but do not get smaller:** a median of 97 milliseconds became 7, the median profit stayed at 0.08 index points or 0.65 bp (basis points, 0.01%; p. 1571).
- **Their number follows the market:** the distance that the price travels in a day explains 87% of its variation (p. 1574).

## Reproduction

The feeds of the two US exchanges are not public, hence the verdict *not testable*. We use the same rule on two Bitcoin futures without an end date at Bybit, with a book every 0.1 second: the *perpetual* in the digital dollar USDT and the *inverse* one, settled in Bitcoin. Their usual distance is an average over the last seconds or minutes. A
gap is open when one can be bought and the other sold at least 0.41 bp better than that, the 0.05 index points of the paper. It must be there in two books in a row, because the two are not of the same instant. The code was written on ten days of early 2023; the last column was opened after that.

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
*Paper: Table I, p. 1569; correlations of 2011: appendix, p. 3; index points as bp of the average index, 1,224 ([Shiller](https://shillerdata.com/)). Ours: averages over days; a gap is closed when the mid-prices are back at their usual distance.*
- **The size of a gap is near the paper's**, in another market and decade: a mean promise of 0.95 bp on the development days and 0.77 later, against 0.74. The common entry of 0.41 bp is part of the reason. The numbers of gaps cannot be compared: the paper's two half-spreads, 0.175 index points (appendix, p. 5), are ten times our 0.13 bp of early 2023.
- **It hardly depends on the day.** On two of the ten days, 1,144 gaps had a median of 0.79 bp when the price travelled 39% in a day, 19,178 one of 0.84 when it travelled 729% (`results/days.csv`).
- **Correlation breaks down in the same way.** Between the Bitcoin perpetuals of Binance, whose quotes have milliseconds, it was 0.013 and 0.0037 over 1 millisecond and 0.44 and 0.47 over 100 on two days (`results/exact.csv`); the paper has 0.0080 and 0.46.
- **The speed is not the paper's.** In early 2023 a median gap stayed open for 6.0 seconds at Bybit, and for 4.3 and 18.5 on the two days at Binance. The likely reason is the fee: four orders cost a regular client 24 bp and the largest ones 14, but only one gap in a hundred promised more than 2.8.
- **Promised and kept.** The paper reports what a gap *promises* when it opens, above zero by definition. Our main number is what it *kept*: the promise if the distance came back within the length of its average, otherwise the result at that moment. Without a way back it would not exceed zero.

## After the sample

All our days lie after the paper's publication, so there is no split at that date. *Present* means above zero in this other market. It says nothing about the paper's own gaps today.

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
*The first line is the ten days on which the code was written, the first of which only feeds the average, and one later day. Fees are averages of the half-year. "Before fees": both legs of 10,000 dollars, 0.1 second late, after the book.*
- **The size is the paper's.** A gap kept 0.73 bp (interval 0.65 to 0.80); in the paper it promised 0.74. Do not read too much into the match: both studies count only gaps of 0.41 bp or more. The result mainly says that distances come back: 95% of the gaps closed in time. Their
  number still follows the market: its correlation with the distance that the price travels is 0.81 against 0.93, with a wide interval (from 0.39 up to the largest possible value, 1).
- **Here the size does shrink**, by 10.4% of its average a year (4.0 to 16.7; t = −3.8, the estimate divided by its uncertainty). The paper saw no fall in seven years. A median gap promised 0.81 bp in early 2023 and 0.62 in late 2026; counted from the entry of 0.41, nearly half of it is gone. Part of this could be our ruler: the average that
  defines the usual distance covered 300 seconds on most days of 2023 and 10 to 120 in 2026, and a short average sees smaller gaps. It is not all of it: on four days of autumn 2025 with 300 seconds a gap kept 0.72 to 0.79, less than on most days of 2023 ([days](results/days.csv)).
- **They close faster at the end, but not steadily.** Median 6.0 seconds in early 2023, 7.7 in late 2025, 1.8 in late 2026; gone in the next book 12%, 11% and 28%. They close faster when the price moves more. Allowing for that, only the fall of the size is clear (our check, not in a table).
- **Correlation breaks down as before,** by 0.23 from a minute to a tenth of a second (paper: 0.52; ours is measured too small, see the limits). Over one second it rose from 0.70 to 0.83.

**What the numbers can separate.** Luck of the authors' sample plays no part, since we do not use it. The gaps are measured before fees, so fees cannot shrink them directly, only by making smaller gaps worth a trade for somebody. More or better rivals would fit smaller gaps and the higher correlation, but this is a
hypothesis: we do not see who trades, and in the authors' model neither speed (p. 1592) nor the number of firms (p. 1583) changes the prize. The loser is still there on average (see below). Bitcoin and Ether spot against their perpetuals, from May 2025, look alike: 0.56 and 0.61 bp kept ([pairs](results/pairs.csv)).

## Can it be traded?

**No.** Buy the cheap contract and sell the dear one, 10,000 dollars each, 0.1 second after the gap was seen, and undo both when the distance is usual again: four orders at the market. The paper leaves out fees, "which on net would increase costs" (p. 1567, note 13). The reasons are the size of the
gap and the costs, not a lack of data: after everything −22.2 bp per round trip (−22.5 to −21.8). The steps, from [both legs](results/both_legs.csv):
- **At mid-prices 0.88 is left.** This is not the 0.73 from above. It is measured later, without the half-spreads, and with what the price overshoots when the distance comes back.
- **The book takes it.** The best price of the thinner side holds 7,147 dollars (median), so orders of 10,000 walk on, and the four together pay 0.90. What remains is −0.02 (t = −0.1), not to be told from zero. It was +0.74 in early 2023 and −0.72 and −0.49 in the two halves of 2026: a loss before any fee.
- **Fees are the wall.** Four regular fees are 22 bp now. The best public ones fell from 13.8 in early 2023 to 6.5 in late 2026, still about ten times what a gap promises; with them −8.3 is left on average over all days.
- **Speed does not help.** With no delay the same trade makes 0.20 before fees (t = 1.0) and loses 8.1 after the best ones. It would break even at a fee of 0.05 bp per order; a tiny order, which pays only the half-spreads (0.11 of 1.14), at 0.26. The best public fees are now 1.25 and 1.5.
- **Not counted:** 8 of the 86 days, all in 2025, on which the visible book was too thin for some order (this rather flatters the trade), and payments of funding. A perpetual needs no borrowing.

## Who pays

**In the authors' view.** First the owners of resting orders with a price that is a moment old. They ask for a wider spread, so investors pay: "all of the expenditure by trading firms on speed technology (RHS) is ultimately borne by investors via the cost of liquidity" (p. 1590).

**In the data.** A resting order in the inverse contract that is hit on the side of an open gap loses 0.82 bp more within five seconds than one that is hit at another moment (0.33 to 1.31, t = 4.0). The average is above zero in every half-year, but it leans on a few days: 1.92 in late 2023 and only 0.18 in late 2026 say little on their own. *This is evidence for the
authors' view,* with three reservations. Gaps stay open for seconds, so almost half of the dollars traded in that contract fall into one (our count, outside the saved tables): the number compares two halves of the flow, not rare shots at a price that is a moment old. The liquid contract opens only
56% of the gaps, against 89% in the paper; in the others the inverse contract moved more itself, so its quotes were not the late ones. And we see no names and no fees. The second payer is whoever trades the gap with public fees, and pays the exchange ten to thirty times the prize.

**Why they accept it.** The owner of a resting order also earns the spread from everybody who trades for other reasons. A filled order now costs 2 bp for a regular client and nothing in the best public tier ([our list](../../catalogue/fees.csv)), where the taker pays in both. A loss of a fraction of a basis point can
be part of a business that pays, or be covered by a wider spread or a rebate: *hypothesis, we measure neither.* Elsewhere (we read the abstracts), Foucault, Kozhan and Tham ([2017](https://doi.org/10.1093/rfs/hhw103)) find currency markets less liquid on days when more of the gaps come from late prices and arbitrageurs are
faster. Shkilko and Sokolov ([2020](https://doi.org/10.1111/jofi.12969)) find lower trading costs when bad weather takes away the lead of the fastest. In London, Aquilina, Budish and O'Neill ([2022](https://doi.org/10.1093/qje/qjab032)) put the cost of such races at about 0.5 bp of all trading.

**What changed.**
- *Fees.* The best public fee for an order at the market fell from 3 bp in March 2023 to 1.8 in August 2024 and, in December 2026, 1.25 and 1.5 ([our list, with sources](../../catalogue/fees.csv)). In the authors' model a tax on trades above the largest gap ends the race (p. 1609). A fee works like
  such a tax, which would fit gaps that stay open for seconds. That cheaper fees made them smaller is also a *hypothesis*.
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced a gateway for market makers with 5 milliseconds for a round trip. Gaps closed faster in 2026 than in late 2025, but the price also moved more. Not shown to be a cause.
- *Price step.* Until March 2025 that of the inverse contract was larger than the other's, now it is the same (seen in our books; we found no announcement). The two half-spreads fell from 0.13 to 0.02 bp, not steadily.

## What Lean proves

[`MechanicalArbitrage.lean`](MechanicalArbitrage.lean) has the core of the authors' model (section VI) and the arithmetic of the trade. The model has no fees; its profit equations, and that distances return, are assumed.
- **A spread without secrets.** All firms see the news at once and bear no risk. Still the one spread that balances the market is above zero: the firm with the resting order must win a race to withdraw it (Proposition 1).
- **Speed does not shrink the prize** if jumps and investors stay the same and competition leaves every firm just the cost of its speed; investors pay all of it (Propositions 3 and 5). Here the price travelled more in 2026 than in early 2023, so the jumps probably changed, and the theorem does not exclude smaller gaps.
- **What decides about a gap.** When the distance returns, a pair earns practically the gap, wherever the market goes. It pays exactly when this exceeds the book costs and fees of four orders.

**What went wrong.** [`MechanicalArbitrageOutcome.lean`](MechanicalArbitrageOutcome.lean) puts the fee into the paper's prize. If no kind of gap gets better by waiting, some speed and some choice of gaps earn money exactly when some gaps leave more than four fees without delay. A fee is a wall:
gaps below it earn nothing, however fast or choosy the trader. A lower fee adds at most the saving on the gaps that pay then.

Four of the best public fees cost 8.3 bp on average, and one gap in a hundred promises over 1.98. So on a day with these averages at most one gap in a hundred pays, plus those that keep over 5 bp more than they promised, twenty times the average overshoot. Whoever earns with every gap at the market pays less
than a seventh of that fee.

*Assumed:* such a day, and that waiting never helps, seen only on average at five delays. *Not shown:* the largest gaps, how many overshoot by 5 bp, a choice made after the opening, resting orders, a gap's first book.

## Deviations and limits
- **Another market:** one exchange instead of two in two cities, and fees far above spreads. No fall of durations below 0.1 second can be seen at Bybit, except in the share of gaps gone in the next book (20% on the later days). The exact times cover two days; Binance's clocks may differ.
- **The average** covers, as in the paper, the time after which averaged returns have a correlation of 0.99, here on the four sampled days before: 300 seconds on most days of 2023, 10 to 120 in 2026; the paper needed less than a minute in 2011 (appendix, p. 3). Another length could change the fall.
- **The entry of 0.41 bp stays fixed**, so a stable promised profit is partly built in. What a gap kept can fall below zero and is the stricter test. Gaps can overlap, our own trades stay in the book, and for one of the contracts "0.1 second late" is only half to three quarters of it.
- **One pair decides.** Bitcoin and Ether spot against their perpetuals exist only from 2025 on (`results/pairs.csv`). In the effects the correlation over 0.1 second counts all overlapping intervals, because the two books are not of the same instant, so the measured breakdown is too small.
- **Known when the design was written:** the fees until 2026, that Bitcoin became much more expensive after 2023, the designs of other studies on these days, later work on races in London. No gap, profit or correlation after 8 June 2023 had been seen.
- **What could overturn this:** the names and fees of the traders, a pair on two exchanges, or books in milliseconds for all years. A private fee near zero would have made the trade pay before 2025, but not in 2026.
