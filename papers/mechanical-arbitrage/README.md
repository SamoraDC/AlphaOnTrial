# Two contracts on the same asset: does speed close the gap between them, or only win it?

Budish, Cramton and Shim (2015), [The High-Frequency Trading Arms Race](https://doi.org/10.1093/qje/qjv027), *Quarterly Journal of Economics* 130(4), 1547–1621. We read the
journal version ([open copy](https://hdl.handle.net/1814/38326)) and its [appendix](https://ericbudish.org/files/online_appendix_high_frequency_trading_arms_race.pdf).
We found no code by the authors, although a [draft](https://conference.nber.org/conf_papers/f69665.pdf) promised some (p. 10).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2005-01 to 2011-12 |
| **Profit per gap between two contracts on the same asset, per dollar in each leg, before fees**, basis points | 0.74 |
| Correlation of the number of gaps in a day with the distance that the price travelled, correlation | 0.93 |
| Correlation of the two returns over a minute minus that over 0.1 second, correlation | 0.52 |
| Extra loss of a resting order in the inverse contract, 5 seconds after it was hit on the side of an open gap, basis points |  |
| Both legs at the market 0.1 second late: profit at mid-prices, and after the book and four fees, basis points per round trip |  |
| Change of the profit per gap, % per year |  |

\* the 95% interval excludes “no effect”.

![Profit per gap between two contracts on the same asset, per dollar in each leg, before fees over time](results/effect.svg)

Data: 44 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A future and a fund on the S&P 500 are worth the same. Over a minute their returns had a correlation of 0.98 in 2011, over a thousandth of a second 0.008: one moves first,
and for a moment the late one can be bought too cheaply or sold too dearly. The authors look for every such gap from 2005 to 2011, after half of both spreads (a spread is
the distance between the best buying and the best selling price). They count about 800 a day, worth some 75 million dollars a year (p. 1568). Competition does not remove
this profit, it decides who gets it; the authors blame the rule that an exchange handles one message after the other.
- **Gaps close faster but do not get smaller:** a median of 97 milliseconds became 7, the median profit stayed at 0.08 index points or 0.65 bp (basis points, 0.01%; p. 1571).
- **Their number follows the market:** the distance that the price travels in a day explains 87% of its variation (p. 1574).

## Reproduction

The feeds of the two US exchanges are not public. We use the same rule on two Bitcoin futures without an end date at Bybit, with a book every 0.1 second: the *perpetual* in
the digital dollar USDT and the *inverse* one, settled in Bitcoin. Their usual distance is an average over the last minutes. A gap is open when one can be bought and the
other sold at least 0.41 bp better than that, the 0.05 index points of the paper. It must be there in two books in a row, because the two are not of the same instant.

<!-- table paper -->
| Number | Paper | Development days | Later days |
| --- | ---: | ---: | ---: |
| Profit promised by a gap, median, bp | 0.65 | 0.81 |  |
| … mean, bp | 0.74 | 0.95 |  |
| … 99th percentile, bp | 1.80 | 2.77 |  |
| Profit kept, mean, bp |  | 0.89 |  |
| Gaps a day, mean | 801 | 5,457 |  |
| Gaps that closed in time % | 100.0 | 96.6 |  |
| Opened by the liquid contract % | 88.6 | 62.6 |  |
| Correlation over 0.1 s | 0.46 | 0.35 |  |
| Correlation over 1 s | 0.69 | 0.70 |  |
| Correlation over 60 s | 0.98 | 0.96 |  |
<!-- /table -->
*Paper: Table I, p. 1569; correlations of 2011: appendix, p. 3; index points as bp of the average index, 1,224 ([Shiller](https://shillerdata.com/)). Ours: averages over days; a gap is closed when the mid-prices are back at their usual distance.*

- **The size of a gap is close to the paper's**, in another market and decade; the common entry of 0.41 bp is part of the reason. The number of gaps cannot be compared: our
  two half-spreads add up to 0.14 bp, those of the paper to 0.175 index points (appendix, p. 5), ten times as much.
- **It hardly depends on the day.** 1,144 gaps had a median of 0.79 bp when the price travelled 39% in a day, 19,178 one of 0.84 when it travelled 729% (`results/days.csv`).
- **Correlation breaks down in the same way.** Between the Bitcoin perpetuals of Binance, whose quotes have milliseconds, it was 0.013 and 0.0037 over 1 millisecond and
  0.44 and 0.47 over 100 on two days (`results/exact.csv`); the paper has 0.0080 and 0.46.
- **The speed is not the paper's.** A median gap stays open for 5.6 seconds at Bybit, and for 4.3 and 18.5 on the two days at Binance. The likely reason is the fee: a round
  trip in both contracts costs a regular client 24 bp and the largest ones 14, and one gap in a hundred promises more than 2.8. Nobody hurries for a gap that he cannot use.

The paper reports what a gap *promises* when it opens, above zero by definition. Our main number is what it *kept*: the promise if the distance came
back within the length of its average, and otherwise the result at the mid-prices of that moment. If distances wandered freely, it would be minus the half-spreads or less.

## After the sample

TODO after opening

## Can it be traded?

Buy the cheap contract and sell the dear one, 10,000 dollars each, 0.1 second after the gap was seen, and undo both when the distance is usual again: four orders at the
market and four fees. The paper takes off half of both spreads on the way in and no fees, "which on net would increase costs" (p. 1567, note 13). TODO after opening

## Who pays

**In the authors' view.** First the resting orders whose price is a moment old: faster firms trade with them before they are withdrawn. Their owners know this and ask for a
wider spread, so investors pay: "all of the expenditure by trading firms on speed technology (RHS) is ultimately borne by investors via the cost of liquidity" (p. 1590).

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`MechanicalArbitrage.lean`](MechanicalArbitrage.lean) has the core of the authors' model (section VI) and the arithmetic of the trade. The model has no fees, and the proof
takes its profit equations as given: it does not show that firms behave so, that distances return, or that jumps stay the same.
- **A spread without secrets.** All firms see the news at the same moment and bear no risk. Still exactly one spread leaves nobody a reason to change his role, and it is
  above zero, because the firm with the resting order must win a race to withdraw it (Proposition 1).
- **Speed does not shrink the prize.** If technology and the number of firms change while jumps and investors stay the same, the spread, the prize and all that is spent on
  speed stay the same, and investors pay all of it (Propositions 3 and 5).
- **What decides about a gap.** When the distance returns, a pair earns the gap wherever the market goes. It pays exactly when this exceeds the book costs and fees of four orders.

## Deviations and limits

- **Another market:** one exchange instead of two in two cities, and fees much larger than spreads. No fall of durations below 0.1 second can be seen at Bybit; the share of
  gaps gone in the next book (12%) is the only trace. The exact times cover two days; whether the clocks of Binance's two markets agree is unknown.
- **The average** covers, as in the paper, the time after which averaged returns have a correlation of 0.99, here on the four sampled days before: at most 300 seconds,
  which most development days reach. In 2011 the paper needed less than a minute (appendix, p. 3).
- **The entry of 0.41 bp stays fixed**, so a stable promised profit is partly built in. What a gap kept can fall below zero and is the stricter test. Gaps can overlap, and
  we do not subtract our own trades from the book. "0.1 second late" is the next book of both contracts; for one of the two that is only half to three quarters of it.
- **One pair decides.** Bitcoin and Ether spot against their perpetuals exist only from 2025 on (`results/pairs.csv`). The correlation over 0.1 second in the effects counts all
  overlapping intervals, because the two books are not of the same instant: it is higher than the one in the table, and the measured breakdown is smaller.
- **Known when the design was written:** the fees until 2026, that Bitcoin became much more expensive after 2023, the designs of other studies on these days, later work on
  races in London. No gap, profit or correlation after 8 June 2023 had been seen.
