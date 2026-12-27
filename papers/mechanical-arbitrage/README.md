# Does faster trading make price gaps smaller, or only decide who gets them?

Budish, Cramton and Shim (2015), [The High-Frequency Trading Arms Race](https://doi.org/10.1093/qje/qjv027), *Quarterly Journal of Economics* 130(4),
1547–1621. We read the journal version ([open copy](https://hdl.handle.net/1814/38326)) and its
[appendix](https://ericbudish.org/files/online_appendix_high_frequency_trading_arms_race.pdf). A
[draft](https://conference.nber.org/conf_papers/f69665.pdf) promised some code (p. 10), but we found none by the authors.

> **Summary.** Two Bitcoin futures on the exchange Bybit drift apart thousands of times a day, and from 2023 to 2026 the average gap brought 0.73 basis
> points before fees. Collecting it takes four market orders, whose fees come to 22 basis points, or 8 at the best public rate, so being faster
> doesn't help. With 10,000 dollars in each contract, the order book alone takes the whole gain if you arrive a tenth of a second late. The paper's
> gaps, between a future and a fund on the S&P 500, whose data aren't public, promised about the same, 0.74. There the race for speed closed the
> gaps sooner but didn't make them smaller, while ours shrink by about 10% a year. The losers are makers in one of the two contracts, the inverse one:
> a resting order that is hit while a gap is open loses 0.82 basis points more than at other times. The authors argue that investors bear this cost in
> the end, through a wider spread, which we did not measure.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 98% of the published one (95% interval 88% to 109%). It comes from another market or period, so a difference need not be decay.

![Profit per gap between two contracts on the same asset, per dollar in each leg, before fees over time](results/effect.svg)

Data: 628 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`6f71ab7`](https://github.com/SamoraDC/AlphaOnTrial/blob/6f71ab7c4a/papers/mechanical-arbitrage/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A future and a fund on the S&P 500 are worth the same, and over a minute they behave like it: in 2011 their returns had a correlation of 0.98. Over a
millisecond it was 0.008. One of the two moves first, and for a moment the other is too cheap or too expensive. The authors look for every such gap
from 2005 to 2011 that is still worth something after half the spread of each contract. They count about 800 a day, worth some 75 million dollars a
year (p. 1568).

Over those years the gaps closed faster and faster. The median duration went from 97 milliseconds to 7, but the median profit stayed at 0.08 index
points, or 0.65 basis points (p. 1571). How many gaps there are depends on the market: the distance that the price travels in a day, all its moves up
and down added together, explains 87% of the variation in their number (p. 1574). So competition decides who gets this profit but doesn't remove it.
In the authors' view the cause is a rule of the exchanges, which process messages one after the other.

## Reproduction

A gap on Bybit is about as large as one in the paper, but it stays open much longer.

The data of the two US exchanges aren't public, so the paper's own numbers are *not testable*. We apply its rule to two Bitcoin futures without an end
date, the *perpetual*, settled in USDT, and the *inverse* contract, settled in Bitcoin. We see both order books every 0.1 second. The usual distance
between the two prices is an average over the last seconds or minutes, and a gap is open when you can buy one contract and sell the other at least
0.41 basis points better than that. This corresponds to the 0.05 index points of the paper. Because the two books aren't recorded at the same instant,
a gap counts only if it is there in two books in a row. We wrote the code with ten days of early 2023 and opened the data of the last column after
that.

We count one thing differently. The paper reports what a gap *promises* when it opens, and that is above zero by definition. Our main number is what
the gap *kept*: the promise, if the distance came back to its usual value within a time limit (as long as the window of the average), and otherwise
the result when the time was up. If distances didn't come back, this number would not be above zero.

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

*The paper's numbers are from Table I (p. 1569), its correlations are those of 2011 (appendix, p. 3), and index points are given in basis points of
the average index, 1,224 ([Shiller](https://shillerdata.com/)). Ours are averages over days. A gap is closed when the mid-prices are back at their
usual distance.*

The average gap promised 0.95 basis points on the development days and 0.77 later, against 0.74 in the paper. One reason for the match is that both
studies count only gaps of at least 0.41. The size also hardly depends on the day. On the quietest of the ten development days the price travelled
39%, and 1,144 gaps had a median of 0.79. On the wildest it travelled 729%, and 19,178 gaps had a median of 0.84 ([days](results/days.csv)). The
numbers of gaps can't be compared with the paper's, which subtracts much more: its two half-spreads, 0.175 index points (appendix, p. 5), are ten
times our 0.13 basis points of early 2023.

Over short intervals the correlation between two contracts breaks down in the same way. Binance records the quotes of its Bitcoin perpetuals to the
millisecond, and on two days the correlation between two of them was 0.013 and 0.0037 over 1 millisecond, but 0.44 and 0.47 over 100
([table](results/exact.csv)). The paper has 0.0080 and 0.46.

Only the time doesn't fit. In early 2023 the median gap stayed open for 6.0 seconds at Bybit, and for 4.3 and 18.5 seconds on those two days at
Binance. The likely reason is the fee. Four orders cost a regular client 24 basis points and the largest clients 14, while only one gap in a hundred
promised more than 2.8. In the authors' model a tax on trades that is larger than the largest gap ends the race (p. 1609), and a fee works like such a
tax.

## After the sample

On the later days a gap kept 0.73 basis points on average (interval 0.65 to 0.80). That this is so close to the paper's 0.74 doesn't mean much, since
neither study counts a gap below 0.41. The number mainly shows that distances come back: 95% of the gaps closed in time. It says nothing about the
paper's own gaps today, and because all our days are later than its publication, we can't compare before and after. A pair on two exchanges, or books
in milliseconds for all years, could still change the picture.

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
are averages of the half-year. "Before fees" is the profit of a trade of 10,000 dollars in each of the two contracts, 0.1 second late, at the prices
of the waiting orders.*

The paper saw no fall in seven years. We do see one: the profit per gap shrinks by 10.4% of its average a year (4.0 to 16.7). The median gap promised
0.81 basis points in early 2023 and 0.62 in late 2026, and of the part above the minimum of 0.41 nearly half is gone.

Our method could explain a part of this. The average that defines the usual distance covered 300 seconds on most days of 2023 but only 10 to 120 in
2026, and a shorter average finds smaller gaps. But it doesn't explain all of it. On four days of autumn 2025 the average also covered 300 seconds,
and a gap kept 0.72 to 0.79, less than on most days of 2023 ([days](results/days.csv)).

So why do the gaps shrink? More or better competitors could be the reason. That would also explain why the two contracts now move more closely
together, with a correlation over one second that rose from 0.70 in early 2023 to 0.83 in late 2026. But we don't see who trades, and in the authors'
own model neither speed (p. 1592) nor the number of firms (p. 1583) changes the prize, that is, the total profit that can be won in the race. Cheaper
trading is the other candidate: the best public fee for a market order fell from 3 basis points in March 2023 to 1.25 and 1.5 in December 2026 ([our
list](../../catalogue/fees.csv)). We measure the gaps before fees, so a lower fee can shrink them only by making smaller ones worth a trade. Both
explanations are hypotheses.

Gaps also close faster at the end, but not steadily. The median gap was open for 6.0 seconds in early 2023, for 7.7 in late 2025 and for 1.8 in late
2026, and the share that was gone in the next book was 12%, 11% and 28%. It would be easy to credit the [faster
connections](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) that Bybit announced in December 2025, but we haven't shown that they are the
cause. The price also moved more in 2026, and gaps close faster when it does. Once we take that into account, only the decline in size is clear (our
own check, not in a table).

The rest looks much as it does in the paper. The number of gaps follows the market: its correlation with the distance that the price travels is 0.81,
against 0.93 in the paper, although the interval is wide, from 0.39 up to the largest possible value, 1. The correlation between the two contracts
falls by 0.23 when the interval shrinks from a minute to a tenth of a second (0.52 in the paper, but ours is too small, see the limits). Gaps between
spot and its perpetual look similar as well. Since May 2025 they have kept 0.56 basis points for Bitcoin and 0.61 for Ether
([pairs](results/pairs.csv)).

## Can it be traded?

You buy the cheap contract and short the expensive one, 10,000 dollars each, 0.1 second after the gap was seen, and close both when the distance is
back at its usual value. At mid-prices this earns 0.88 basis points. But the four market orders pay 0.90 to walk through the book and 22 in regular
fees, so the trade loses 22.2 per round trip (−22.5 to −21.8).

The 0.88 isn't the 0.73 from above, because it is measured 0.1 second later, doesn't subtract the half-spreads and includes the overshoot, the extra
gain when the distance moves beyond its usual value on its way back. The book takes all of it. On the side that has less, the best price holds only
7,147 dollars (median), so an order of 10,000 also has to accept worse prices. That leaves −0.02 before fees (t = −0.1). In early 2023 it was still
+0.74, and in the two halves of 2026 the trade lost 0.72 and 0.49 even before fees. A private fee near zero would therefore have made it pay before
2025, but not in 2026.

The paper leaves out fees, "which on net would increase costs" (p. 1567, note 13). Here they settle the matter. Four of the best public fees came to
13.8 basis points in early 2023 and to 6.5 in late 2026, which is still about ten times what a gap promises. With them the trade loses 8.3 on average
over all days ([both legs](results/both_legs.csv)).

Speed can't make up for that. With no delay at all the trade earns 0.20 before fees (t = 1.0) and loses 8.1 after the best public ones. It would break
even at a fee of 0.05 basis points per order. A tiny order, which pays only the half-spreads (0.11 of the 1.14 that it earns at mid-prices), would
break even at 0.26. The best public fees are now 1.25 for one contract and 1.5 for the other.

We had to leave out 8 of the 86 days, all in 2025, because the visible book had too few orders for some of ours. This probably makes the trade look
better than it is. Funding isn't counted either. Borrowing is no issue, since a perpetual can be shorted without it.

## Who pays

The first to pay is the maker whose price is a moment old. The authors say so, and our data support them. A resting order in the inverse contract that
is hit on the side of an open gap loses 0.82 basis points more within five seconds than one that is hit at another moment (0.33 to 1.31). The average
is above zero in every half-year, but it depends on a few days, so single values such as 1.92 in late 2023 or 0.18 in late 2026 say little on their
own.

We have some reservations, though. Gaps stay open for seconds, and almost half of the dollars traded in that contract are traded while one is open
(our own count, not in a table). So we compare two halves of all trades here and not rare attacks on an old price. The liquid contract, the perpetual,
opens only 56% of the gaps, against 89% in the paper. In the others the inverse contract itself moved more, so its quotes were not the late ones. And
we see neither the names nor the fees of the traders, which could still overturn this answer.

In the authors' view makers ask for a wider spread to make up for the loss, so that in the end "all of the expenditure by trading firms on speed
technology (RHS) is ultimately borne by investors via the cost of liquidity" (p. 1590). We didn't measure that. There is evidence from other markets,
though we read only the abstracts. Foucault, Kozhan and Tham ([2017](https://doi.org/10.1093/rfs/hhw103)) find that currency markets are less liquid
on days when more of the gaps come from late prices and arbitrageurs are faster. Shkilko and Sokolov ([2020](https://doi.org/10.1111/jofi.12969)) find
lower trading costs when bad weather removes the advantage of the fastest traders. For London, Aquilina, Budish and O'Neill
([2022](https://doi.org/10.1093/qje/qjab032)) put the cost of such races at about 0.5 basis points of all trading.

Or the maker simply lives with it. The same orders earn the spread from everyone who trades for other reasons, and the fees are on their side: when a
resting order is filled, a regular client now pays 2 basis points and the best public tier nothing ([our list](../../catalogue/fees.csv)), while the
taker pays in both cases. Losing a fraction of a basis point can be part of a profitable business, or be covered by a wider spread or a payment from
the exchange. That is a hypothesis, and we measured neither.

The second loser is easier to name. A trader who goes after the gaps at public fees pays the exchange ten to thirty times what a gap is worth.

## What Lean proves

Even if every firm sees the news at the same time and bears no risk, the spread doesn't go to zero. The firm with the resting order must win a race to
withdraw it, so exactly one spread balances the market, and that one is above zero. This is Proposition 1 of the paper, and
[`MechanicalArbitrage.lean`](MechanicalArbitrage.lean) proves it together with Propositions 3 and 5 (section VI). If the jumps of the price and the
investors stay the same, and competition leaves every firm only what its speed costs, then faster technology doesn't shrink the prize, and investors
pay for all of the speed. The proof takes the model's profit equations as given, and the model has no fees. On Bybit the price travelled more in 2026
than in early 2023, so the jumps probably changed, and the theorem doesn't exclude smaller gaps.

For the trade the arithmetic is simple. When the distance returns, the pair of positions earns practically the gap, wherever the market goes, and it
pays if, and only if, this is more than four orders cost in the book and in fees. That the distance returns is assumed.

[`MechanicalArbitrageOutcome.lean`](MechanicalArbitrageOutcome.lean) adds the fee to the paper's prize and asks how far speed can help. Suppose that
waiting makes no kind of gap better. Then a trader can earn money with some speed and some choice of gaps exactly when some gaps leave more than four
fees without any delay. So a fee works like a wall: gaps below it earn nothing, however fast the trader is and however carefully they choose. A lower
fee adds at most the saving on the gaps that pay at the lower fee.

With our numbers the wall is high. Four of the best public fees cost 8.3 basis points on average, and one gap in a hundred promises over 1.98. On a
day with these averages at most one gap in a hundred pays, plus the gaps that keep over 5 basis points more than they promised, which is twenty times
the average overshoot. A trader who takes every gap with market orders and still earns money must pay less than a seventh of the best public fee.

These statements assume that a day has our averages and that waiting never helps, and we saw the latter only on average, at five delays. They don't
cover the largest gaps, how many gaps overshoot by 5 basis points, a choice made after the opening of the gap, trading with resting orders, or the
first book in which a gap appears.

## Deviations and limits

- Known before the design: the fees until 2026, that Bitcoin became much more expensive after 2023, the designs of other studies that use the same
  days, and later work on races in London. We had not seen any gap, profit or correlation after 8 June 2023.
- This is another market, with one exchange instead of two in two cities and with fees far above the spreads. The result also rests on one pair of
  contracts. For Bitcoin and Ether spot against their perpetuals we have data only from 2025 on ([pairs](results/pairs.csv)).
- The length of the average is chosen as in the paper. It is the time after which averaged returns have a correlation of 0.99, here on the four
  sampled days before. This gives 300 seconds on most days of 2023 and 10 to 120 in 2026, while the paper needed less than a minute in 2011 (appendix,
  p. 3). Another length could change the measured decline.
- The minimum of 0.41 basis points stays fixed, so a stable promised profit is partly a result of the method. What a gap kept can be below zero, which
  makes it the stricter test.
- At Bybit we can't see how durations below 0.1 second change, except through the share of gaps that are gone in the next book (20% on the later
  days). We have exact times for only two days, and the clocks of Binance's markets may differ.
- The two books are not recorded at the same instant, so our estimate of the correlation over 0.1 second counts all overlapping intervals. This makes
  the measured breakdown too small. For one of the contracts the delay of "0.1 second" is in fact only half to three quarters of that.
- Gaps can overlap, and the orders that we trade with stay in the recorded book.
