# If you have to trade within a minute, is it worth choosing the moment?

Stoikov and Waeber (2016), [Reducing transaction costs with low-latency trading algorithms](https://doi.org/10.1080/14697688.2016.1151926),
*Quantitative Finance* 16(9), 1445–1451. **We could not read the article**, because we found no legal open copy that a program may fetch. We rebuilt
the method from the [abstract](https://ideas.repec.org/a/taf/quantf/v16y2016i9p1445-1451.html) and from Stoikov's
[slides](https://av.fields.utoronto.ca/programs/scientific/13-14/finance/Stoikov.pdf) of October 2013, "Time is Money". We found no code.

> **Summary.** If you have to send a market order within the next minute anyway, it helps to let the order book pick the moment. On eight crypto
> futures, with a delay of 0.1 second, that saves 0.31 basis points after fees, or 31 cents on 10,000 dollars. That is all the "yes" below means: a
> smaller bill, not a profit, for a client who trades in any case and uses market orders only. A client who waits first with a limit order saves 4.11
> without the signal (in a simulated queue) and less with it, and a trader who has no need to trade loses 21 basis points a round trip by following
> it. The paper found about a third of the spread on US Treasury bonds, whose data have to be bought. Our six contracts with a coarse price step gave
> 72% from 2023 to 2026, as long as nothing delayed the order. The saving seems to shrink from year to year, though a last test on 96 days that we had
> kept apart confirms only the saving itself (0.30) and not clearly the decline. On the losing side are the owners of the last orders in a queue that
> is running out.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **yes** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2010-07 to 2010-07 | 2023-06 to 2026-12 |
| **Saving against an order at the end of the minute, no delay, best price**, % of the spread | 33.3 | 72.0 (15.1)\* |
| Part of this saving that is lost when the order comes two seconds late, % of the saving | 66.0 | 64.8 (23.7)\* |
| Saving of a client who has to trade 10,000 dollars, 0.1 second late, basis points of the value traded |  | 0.90 (17.0)\* |
| … the same after trading costs |  | 0.31 (11.5)\* |
| Loss of the owner of the resting order that the rule hits, ten seconds later, net of the half-spread earned, % of the spread |  | 0.32 (0.1) |
| What the rule adds for a client who first waits with a limit order, after fees, basis points of the value traded |  | −1.49 (−7.7)\* |
| Change of the saving of the client who has to trade, after the book and the fees, % per year |  | −17.7 (−2.6)\* |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 216% of the published one (95% interval 182% to 250%). It comes from another market or period, so a difference need not be decay.

![Saving against an order at the end of the minute, no delay, best price over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`579763b`](https://github.com/SamoraDC/AlphaOnTrial/blob/579763bd00/papers/execution-timing/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

The authors have one lot to sell in every minute. The benchmark sells it when the minute is over (TWAP, equal orders at equal times). Their rule may
sell earlier, and for that it looks at two numbers in the book: the size waiting at the best bid and the size waiting at the best ask. The bid's share
of the two is the *imbalance*. When few buyers are left, the price is about to fall, so the rule sells. When many are left, it waits. How few is few
enough depends on the time that remains, and a dynamic program works that out, backwards from the last step.

On five-year US Treasury bonds in July 2010 this brought 31 dollars more per share than the benchmark, at a spread of 78 dollars (slide 24). With one
millisecond of delay it was about a third of the spread (abstract), and from two seconds on the rule was "similar to TWAP" (slide 28).

## Reproduction

In another market the rule works too, and it saves more. On Bybit's USDT perpetuals the saving was 75% of the spread on the ten development days and
72% later, against 40% in the talk. The published number itself is *not testable*, because the bond quotes aren't free.

You can only compare savings as a share of the spread if the price step isn't much finer than the bond's. That one was 0.78 basis points (our reading
of the 78 dollars), so we use contracts whose step on that day was at least half a basis point. Of the [eight that our order book studies
share](../../docs/EXCHANGES.md#days-contracts-and-orders) this leaves out Bitcoin and Ether, where every price move is many spreads wide.

<!-- table comparison: Average, Paper, Development, Later days -->
| Average | Paper | Development | Later days |
| --- | ---: | ---: | ---: |
| Saving, no delay, % of the spread | 40.1 | 75.3 | 72.0 |
| … 0.1 s late | 21.6 | 64.9 | 58.6 |
| … 2 s late | 13.5 | 37.0 | 25.4 |
| … when the rule sees the book of another hour |  | −1.04 | 0.20 |
| Standard deviation of one lot, % of the spread | 63.0 | 464 | 695 |
| Seconds until the order |  | 21.1 | 15.7 |
| Orders in the last second, % |  | 12.0 | 6.35 |
| Part of the saving that the imbalance explains, % |  | 89.1 | 94.2 |
| Minutes | 5,649 | 64,080 | 463,072 |
| 10,000 dollars, 0.1 s late, after fees, bp |  | 0.36 | 0.31 |
<!-- /table -->

*Contracts with a coarse price step; the last line has all eight. Development: January to June 2023. Paper: slide 24; delays read off the curve of
slide 28.*

We probably save more because these prices move further within a minute. The result of one lot has a standard deviation of 464% of the spread on the
development days and 695% later, against 63% for the bond. The saving itself isn't chance, since a rule that is shown the book of another hour saves
nothing (−1.0% and 0.2%). And the authors' shortcut works here too. Their program minimises the imbalance at the sale and not the price, but the
imbalance explains 89% and 94% of our saving.

Two comparisons with the paper are less solid than they look. Slide 24 calls 31.26 of 78 dollars, without delay, "1/3 of the spread", and that is 40%.
(The table of results uses the abstract's third, at 1 ms.) On the delay we seem to agree: two seconds cost 65% of the saving here (interval 58 to 71)
and 66% in the paper. But that 66% is our reading of the curve on slide 28, divided by the 31.26. With the dashed line of the same figure it would be
79%.

## After the sample

The rule also works on the 86 later days. An order that trades at once and at the best price saves 72% of the spread (interval 61 to 83). The verdict
for that is *present*, our word for an effect that we find in another market. All these days come years after the article, so they can't show what
publication did to it.

A real client gets less. With 10,000 dollars to trade and a delay of 0.1 second, 0.31 basis points are left after fees (t = 11.5, interval 0.25 to
0.38). Such a number can still be a fluke, because with many rules tried the best one looks good by luck alone. So we tested it once more, on 96
[reserved days](../../library/reserve/README.md) on which we had never tried this rule. The same program finds 0.30 (t = 13.7, interval 0.25 to 0.35).

The saving seems to wear off, though. On the days of the study it loses 17.7% of its average size per year (t = −2.6, interval −34 to −1.5), from 0.40
in late 2023 to 0.20 in late 2026 ([table](results/calendar.csv)). On the reserved days it loses 12.0% a year, which may be chance. Contract by
contract the fall is clear only in Bitcoin and Ether (our own check, not in a table). At the best price the saving also fell, from 1.18 to 0.78, but
as a share of the spread the figure above shows no steady fall.

The signal itself looks stable. A rule learned 15 days before saves 71.9% of the spread and a fresh one 72.4% ([table](results/latency.csv)). It also
saves in all eight contracts on average, from 0.57 basis points in Bitcoin down to 0.14 in ROSE, where only 61% of the days are above zero
([table](results/contracts.csv)). These linked tables cover 96 days as well, but other ones, the 86 later days and the ten development days.

## Can it be traded?

Yes, by a client who has to trade anyway and uses market orders only. Choosing the moment saves 0.90 basis points at the best price, 0.1 second late.
But the rule sells when the queue is thin, and 10,000 dollars is more than a thin queue holds, so part of the order takes worse prices. That takes
back two thirds of the saving and leaves the 0.31. The [fee](../../catalogue/fees.csv) falls on both orders, with the rule and without it.

In other hands the same signal costs money. Here are three users, 0.1 second late, after fees, on all 96 days of the study (86 later ones and ten for
the code), in basis points:

| Without the signal the user … | With the signal |
| --- | --- |
| sends a market order at the end of the minute | saves 0.32 per order |
| waits first with a limit order at the end of the queue | saves 1.40 *less* per order (t = −7.0) |
| does nothing, because they need not trade | loses 21.0 per round trip of a minute after a strong imbalance, 13.9 with the best public fee |

Plain waiting beats the rule by far. The second user places a limit order at the end of the queue and sends a market order only if the limit order
isn't filled by the end of the minute. That saves 4.11 after fees, unfilled orders included. More than half of it comes from the lower fee, now 2
instead of 5.5, on the 67% that are filled. Without the lower fee, waiting would lose in the four deepest books (our own check, not in a table), and
in thin books 4.11 is too optimistic, because our simulation fills the whole order at the first trade that reaches it.

Add the rule to this waiting and it gets worse. The rule withdraws the limit order when it sees a bad book, so 41% are filled instead of 67%, and the
user gives up the half-spread and the lower fee on fills that would have come. That costs 0.44 before fees and 1.40 after them. It hurts at every
[place in the queue](results/waiting.csv) and in every [contract](results/contracts.csv), from 0.37 in Bitcoin to 3.89 in ROSE. For the third user the
forecast is simply too small next to the cost of the book and two fees.

Even the first user has little room. When few buyers wait, the rule finds a tenth to a fifth of the usual dollars at the best price in seven of the
contracts, and only in Bitcoin is that enough for a whole order of 10,000. A larger order should save less per dollar, and on the reserved days one of
400,000 dollars did. It kept 0.12 in Bitcoin, barely above zero, and nothing clear in Ether. Time is short too: after one second 0.21 is left, after
two 0.16 ([table](results/latency.csv)).

One thing could still overturn the "yes". We assume that our order leaves no trace in later prices, and the saving is small and falling.

## Who pays

The owners of the last orders in a queue that is running out. They buy just before the price falls. The abstract and the talk don't say so (the talk
only states that "selling on small imbalances can be profitable", slide 8), but it follows from the rule, and we can see it in the data.

Compare two of these owners. If the order is hit by the clock, meaning by a client who trades at the end of the minute, its owner still has half the
spread ten seconds later. That is so by construction. If it is hit by the rule, on average nothing is left where the price step is coarse: −0.3% of
the spread (t = −0.1; on the later days the interval is −8 to 8), and −8.7% after a minute (t = −2.3, only just beyond chance). Over all eight
contracts 0.31 of 1.08 basis points are left after ten seconds ([table](results/owners.csv)), before the maker's fee. (This 0.31 is not the client's.)
So the client mostly takes a half-spread that the owner would have earned.

Some owners have to trade themselves, and waiting still costs them less than a market order. Our own waiting client is one of them. They get the bad
fills too and still save 4.11, in a simulated queue. Others may be slow or may not watch the book. [Lehalle and
Mounjid](https://arxiv.org/abs/1610.00261) know who traded in one stock, AstraZeneca in 2013. The book was most unfavourable when limit orders of
institutional brokers were filled, and least when those of fast proprietary traders were (pp. 6–8). The authors think that brokers watch the book too
little or must be quick for their clients. That such people stand in our queues is a hypothesis.

We can't say why the saving went from 0.40 to 0.20. The book didn't take more. It took 0.78 in late 2023 (1.18 minus 0.40) and 0.58 in late 2026 (0.78
minus 0.20), so the forecast itself brought less. Fees fall on both orders and can't explain it. Traders who read the same queues and withdraw or
trade sooner would explain it, but that is a hypothesis, and part of the fall may be luck. We can't see whether losers left. There was no jump when
[connections became faster](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) in December 2025: the saving was 0.27 in late 2025 and 0.29 in
early 2026.

## What Lean proves

The value of a forecast depends on what you give up to act on it. That is why the same signal helps one of our users and hurts the other two, and
[`ExecutionTimingOutcome.lean`](ExecutionTimingOutcome.lean) proves it for any price, any rule and any alternative. On average, acting pays if, and
only if, the predictable fall of the price exceeds what the user gives up.

A client who would send a market order later gives up only what the thinner book costs in addition, here two thirds of the 0.90. A client who waits
first with a limit order also gives up fills, and with each of them the difference between the two fees. So if the rule adds nothing before fees, it
does not help them under any fee table in which market orders cost at least as much as filled limit orders. With our numbers a filled limit order
would have to cost 1.66 *more* in fees than a market order before the rule helps. A trader who need not trade gives up both costs of the book and both
fees, and the book alone took more than seven times the gain at mid-prices.

The first user is also the first to benefit. If a round trip costs something, a rule that helps the third user helps the first too. If the fills given
up were on average worth at least a market order at the end, a rule that helps the second user helps the first too, when it is used only while the
limit order is open. The reverse is false: in one example the first user is the only one who benefits. So a weak forecast is useful for orders that
you would send anyway.

[`ExecutionTiming.lean`](ExecutionTiming.lean) shows where the saving comes from, for any price process and any rule that uses only what is known at
its moment. Compared with selling at the last moment, and before the cost of the book, the average saving is exactly the predictable fall of the price
after the order *arrived*. Without a forecast no rule saves anything, and the owner of the orders that are hit loses when that fall exceeds what the
book paid them. The authors' rule is even the best one if the present imbalance tells everything that the past can tell about the next one, and if the
price plus a fixed multiple of the imbalance is a fair game, whose change cannot be predicted. Then no rule with the same delay saves more on average,
and a slower order never saves more. (An example shows that both conditions can hold together.) This is the part that real markets break. The multiple
may change within the day, although the 89% and 94% above support it on average.

The last theorems of `ExecutionTimingOutcome.lean` are about the final test. If each of a hundred worthless rules looks good with a chance of 5%,
independently of the others, at least one of them does so in more than 99% of all cases (`the_search_finds_luck`). On new, independent days it no
longer matters how many were tried. A worthless rule is then chosen and confirmed at most as often as the test errs (`one_last_test`), and the new
average is on average the true value (`the_new_average_is_honest`). Our reserved days aren't quite like that, because they lie between the others and
resemble them.

Our data don't show how much the lost fills alone were worth, and the theorem assumes one fee for all days, which wasn't so. (The 0.90 is from the 86
later days, the other numbers from all 96.)

## Deviations and limits

- Known before the design: the ten development days, and four things from our other reports, on later days of the same contracts. A forecast from the
  book is far too small for a round trip, [plain waiting](../realized-spread-term/README.md) saves 20% to 30% of the cost, learned coefficients become
  outdated within weeks, and the best prices of ROSE and ENJ hold less than 10,000 dollars.
- Our sources are an abstract and slides, not the article.
- Our clock is coarse. Books come every 0.1 seconds, so delays of milliseconds stay untested, and nobody can count on getting the price that we call
  "no delay".
- The authors learn the rule on the day before and only sell. We learn it on the first six hours of a day, trade on the rest, and also buy, so that
  trends cancel.
- The queue of the waiting client is simulated, and the simulation ignores the size of their own order.
- The first estimate after the opening found no later day. `replicate.py` keeps its rows on the study object, and `finalize` estimates twice with this
  object, first with the later days sealed and then with them open. We changed neither design nor code. The study ran once more, on the same day, in a
  new process.
