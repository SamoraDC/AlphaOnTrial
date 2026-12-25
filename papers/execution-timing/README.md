# If you have to trade within a minute, is it worth choosing the moment?

Stoikov and Waeber (2016), [Reducing transaction costs with low-latency trading algorithms](https://doi.org/10.1080/14697688.2016.1151926),
*Quantitative Finance* 16(9), 1445–1451. **We could not read the article**: we found no legal open copy that a program may fetch. We rebuilt the
method from the [abstract](https://ideas.repec.org/a/taf/quantf/v16y2016i9p1445-1451.html) and from Stoikov's
[slides](https://av.fields.utoronto.ca/programs/scientific/13-14/finance/Stoikov.pdf) of October 2013, "Time is Money". We found no code.

> **Summary.** The paper of 2016 says that somebody who has to sell within a minute saves about a third of the spread (the gap between the best bid
> and the best ask) by letting the order book choose the moment. The original data must be bought, so we tested the rule on crypto futures. In the six
> contracts with a coarse price step, from 2023 to 2026, the saving without delay was larger, 72% of the spread. In all eight contracts, with a delay
> of 0.1 second and an order of 10,000 dollars, 0.31 basis points (hundredths of 1%) are left, or 31 cents per order, and the saving seems to shrink.
> A final test on 96 days that we had kept apart confirms the saving (0.30), but does not clearly confirm that it shrinks. The "yes" in the table is
> not a profit: it holds only for somebody who will trade anyway and uses market orders only. Waiting first with a limit order saves far more (4.11
> basis points, in a simulated queue), and the rule makes that waiting worse. Somebody who need not trade loses 21 basis points per round trip (one
> purchase and one sale). The payer is the owner of the last orders in a queue that is running out.

**What "yes" means here:** a client who must trade 10,000 dollars pays 0.31 basis points less than with a market order at the end of the minute. That
is 31 cents, after the cost of the book and the fees (t = 11.5, the saving divided by its standard error; 86 days). It is a smaller cost, not a
profit. Whoever can wait with a limit order, or need not trade, does worse with this signal than without it.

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

\* the 95% interval excludes “no effect”.

- Size against the published number: 216% (95% interval 182% to 250%). Another market or period is used, so a difference may come from the market and not from time.

![Saving against an order at the end of the minute, no delay, best price over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `579763b` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

**A client who must sell anyway saves a third of the spread by looking at two numbers in the book.** The authors sell one lot per minute. The
benchmark (TWAP: equal orders at equal times) sells at the end of each minute. Their rule watches the *imbalance*: the size waiting at the best bid,
as a share of the size at both best prices. When few buyers are left, the price is about to fall: sell. When many are left, wait. A dynamic program (a
calculation that starts at the last step and goes backwards) weighs this against the time left.

On five-year US Treasury bonds in July 2010 the rule got 31 dollars more per share than the benchmark, when the spread was 78 dollars (slide 24). With
one millisecond of delay it was about a third of the spread (abstract); from two seconds on the rule was "similar to TWAP" (slide 28).

## Reproduction

**The rule works on another market and saves more: 75% of the spread on the ten days used to write the code and 72% later, against 40% in the talk.**
The bond quotes are not free, so the number itself is *not testable*. We use the eight USDT perpetuals (futures without an end date) of Bybit that all
our order-book studies share. We compare the saving as a share of the spread only where the price step of the day is at least half a basis point, as
it was for the bond. That leaves out Bitcoin and Ether, where every price move is many spreads wide.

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

*Contracts with a coarse price step; the last line has all eight. Development: January to June 2023. Paper: slide 24; delays read off the curve of slide 28.*

- **Why more?** Probably because these prices move further within a minute: the result of one lot had a standard deviation of 464% and 695% of the
  spread, that of the bond 63%.
- **It is not chance.** A rule that sees the book of another hour saves nothing (−1.0% and 0.2%).
- **The simplification holds.** The authors minimise the imbalance at the sale, not the price. The imbalance explains 89% and 94% of our saving.
- **Do not rely on the agreement about the delay.** A delay of two seconds costs 65% of the saving here (interval 58 to 71). In the paper it costs 66%
  or 79%, depending on how its figure is read.

## After the sample

**The saving is there on the later days, and it is shrinking.** Without delay it is 72% of the spread (interval 61 to 83), which is *present*, the
word that we use for an effect found in another market. All our days come years after the article, so they cannot show what publication did.

- **What a real order keeps.** The client saves 0.90 basis points at the best price, 0.1 second late. An order of 10,000 dollars is larger than a thin
  queue and also takes worse prices, and 0.31 is left (interval 0.25 to 0.38).
- **The final test confirms it.** On 96 [reserved days](../../library/reserve/README.md), on which we had never tried this rule, the same program
  finds 0.30 (t = 13.7, interval 0.25 to 0.35). An order of 400,000 dollars keeps only 0.12 in Bitcoin, barely above zero, and nothing clear in Ether.
- **It fades.** The saving of 0.31 loses 17.7% of its average size per year (t = −2.6, interval −34 to −1.5): 0.40 in late 2023, 0.20 in late 2026
  ([table](results/calendar.csv)). By contract the fall is clear only in Bitcoin and Ether (our check of the saved rows, not a saved table). At the
  best price the saving fell from 1.18 to 0.78. As a share of the spread, the figure shows no steady fall. On the reserved days the fall is 12.0% per
  year and may be chance.
- **The signal is stable.** A rule learned 15 days before saves 71.9% of the spread, a fresh one 72.4% ([table](results/latency.csv)).
- **By contract** all eight averages are above zero ([table](results/contracts.csv)): 0.57 in Bitcoin, 0.38 in Ether, 0.19 in ENJ and 0.14 in ROSE,
  where only 61% of the days are above zero. The linked tables cover all 96 days, the ten development days included.

## Can it be traded?

**Yes, by one kind of user: somebody who has to trade anyway and uses market orders only.** The table gives the same signal to three users, 0.1 second
late, after fees, on all 96 days of the study (86 later ones and ten for the code), in basis points:

| Without the signal the user … | With the signal |
| --- | --- |
| sends a market order at the end of the minute | saves 0.32 per order |
| waits first with a limit order at the end of the queue | saves 1.40 *less* per order (t = −7.0) |
| does nothing, because they need not trade | loses 21.0 per round trip of a minute after a strong imbalance, 13.9 with the best public fee |

- **Plain waiting is far better.** This user places a limit order at the end of the queue, and sends a market order only if nobody has traded with it
  by the end of the minute. That saves 4.11 after fees, unfilled orders included. More than half of that comes from the cheaper fee, now 2 instead of
  5.5, on the 67% that are filled. Without the cheaper fee, waiting would lose in the four deepest books (our check of the saved rows). In thin books
  the 4.11 is too optimistic: the simulation fills the whole order at the first trade that reaches it.
- **The rule makes waiting worse.** It withdraws the limit order when it sees a bad book, and 41% are filled instead of 67%. The user gives up the
  half-spread and the cheaper fee on fills that would have come. This costs 0.44 before fees and 1.40 after them. The rule hurts at every [place in
  the queue](results/waiting.csv) and in every [contract](results/contracts.csv), from 0.37 in Bitcoin to 3.89 in ROSE.
- **Size.** These numbers are for 10,000 dollars only. The rule sells when few buyers wait: in seven contracts it finds a tenth to a fifth of the
  usual dollars at the best price, and only in Bitcoin is that enough for a whole order. A larger order should save less per dollar.
- **Speed.** After one second 0.21 is left, after two 0.16 ([table](results/latency.csv)).
- **Costs.** The [fee](../../catalogue/fees.csv) falls on both orders, with the rule and without it. For somebody who need not trade, the signal fails
  because the forecast is small compared with the cost of the book and the fees, not because data are lacking.

## Who pays

**In the authors' view.** The abstract and the talk do not say who pays. The talk only states that "selling on small imbalances can be profitable"
(slide 8). It follows from the rule that the payer is the owner of the last orders in a queue that is running out: they buy just before the price
falls.

**In the data.** *Evidence.* An owner whose order is hit by the clock (a client who trades at the end of the minute) still has half the spread ten
seconds later; that is so by construction. An owner whose order is hit by the rule has on average nothing left where the price step is coarse: −0.3%
of the spread (t = −0.1; later days: interval −8 to 8), and −8.7% after a minute (t = −2.3, only just beyond chance). Over all eight contracts 0.31
basis points of 1.08 are left after ten seconds ([table](results/owners.csv)), before the maker's fee. So the client mostly takes a half-spread that
the owner would have earned.

**Why they accept it.** Some have to trade, and waiting is still the cheaper way for them. Our own waiting client is such an owner: they get the bad
fills too, and still save 4.11 (*evidence*, from a simulated queue). Others may be slow or may not watch the book. [Lehalle and
Mounjid](https://arxiv.org/abs/1610.00261) know who traded in one stock, AstraZeneca in 2013: the book was most unfavourable when limit orders of
institutional brokers were filled, and least when those of fast proprietary traders were (pp. 6–8). The authors think that brokers watch the book too
little or must be quick for their clients. *That such people stand in our queues is a hypothesis*.

**What changed.** The saving after the cost of the book fell from 0.40 to 0.20, and we cannot say why. *Evidence:* the book did not take more. It took
0.78 in late 2023 (1.18 minus 0.40) and 0.58 in late 2026 (0.78 minus 0.20). The forecast brought less. *Luck* did not make the saving, as the test
with the book of another hour shows, but it may be part of the fall. *Fees* fall on both orders and cannot explain it. *Others who read the book* and
withdraw or trade sooner would explain it (*a hypothesis*). We cannot see whether *losers* left.
- *Fees* of a regular client for a market order: 6 in March 2023, 5.5 from August at the latest ([our list](../../catalogue/fees.csv)).
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced that a message from an institution now needs
  5 milliseconds for the way there and back, down from 30. The saving was 0.27 in late 2025 and 0.29 in early 2026: no jump.

## What Lean proves

**The mechanism.** [`ExecutionTiming.lean`](ExecutionTiming.lean) takes any price process and any rule that uses only what is known at its moment.

1. **The saving is the forecast**: compared with selling at the last moment, and before the cost of the book, it is on average exactly the fall of the
   price that could be foreseen after the order *arrived*. Without a forecast no rule saves anything.
2. **The authors' rule is the best one** if the present imbalance tells everything that the past can tell about the next one, and if the price plus a
   fixed multiple of the imbalance is a fair game (nobody can foresee its change). Then no rule with the same delay saves more on average, and a
   slower order never saves more. An example shows that both conditions can hold together.
3. **Who can use the forecast.** The owner of the orders that are hit loses when the foreseen fall exceeds what the book paid them.

*What real markets break:* the second point. The multiple may change within the day; the 89% and 94% above support it on average.

**Why it held.** [`ExecutionTimingOutcome.lean`](ExecutionTimingOutcome.lean) asks what the user of a forecast *gives up*. For any price, rule and
alternative, acting pays exactly when the foreseen fall exceeds this hurdle.
- *A user who would send a market order later* gives up only what the thinner book costs in addition. This took two thirds of the 0.90; the rest is
  the saving.
- *A user who waits first with a limit order* also gives up fills, and with each of them the difference between the two fees. A rule that adds nothing
  before fees does not help under any fee table in which market orders cost at least as much as filled limit orders. With our numbers a filled limit
  order would have to cost 1.66 *more* in fees than a market order.
- *A user who need not trade* pays both costs of the book and both fees. The book alone took more than seven times the gain at mid-prices.

If a round trip costs something, a rule that helps the third user helps the first too. If the fills given up were on average worth at least a market
order at the end, a rule that helps the second user helps the first too, when it is used only while the limit order is open. The reverse is false: an
example shows that the first user can be the only one who gains. **For a trader:** a weak forecast is useful for orders that you would send anyway.

*Why the final test counts.* The best of many rules looks good by luck: if each of a hundred worthless rules looks good with a chance of 5%, at least
one of them does so in more than 99% of all cases (`the_search_finds_luck`). A last test on new, independent days is not affected by how many were
tried. A worthless rule is chosen and confirmed at most as often as the test errs (`one_last_test`), and the new average is honest: on average it is
the true value (`the_new_average_is_honest`). *What real markets break:* our reserved days lie between the others and resemble them.

*Not shown by the data:* how much the lost fills alone were worth. *Not true in the data:* one fee for all days, which the theorem assumes. The 0.90
is from the 86 later days, the other numbers from all 96.

## Deviations and limits

- **What could overturn the "yes".** We assume that our order leaves no trace in later prices. The saving is small and falling.
- **An incident.** The first estimate after the opening found no later day: `replicate.py` keeps its rows on the study object, and `finalize`
  estimates twice with this object, first with the later days sealed and then with them open. Design and code were not changed; the study ran once
  more, on the same day, in a new process.
- **Sources.** Abstract and slides, not the article. Slide 24 calls 31.26 of 78 dollars, without delay, "1/3 of the spread"; it is 40%. We compare with
  the abstract's third at 1 ms. The 66% divides our reading of the curve by 31.26; the dashed line in that figure would make it 79%.
- **Our clock is coarse.** Books come every 0.1 seconds, so delays of milliseconds stay untested, and nobody can count on getting the price without
  delay.
- **Rule.** The authors learn the rule on the day before and only sell. We learn it on the first six hours of a day, trade on the rest, and also buy,
  so that trends cancel.
- **The price step of the bond**, 0.78 basis points, is our reading of the 78 dollars.
- **No queue in the data.** The waiting client stands in a simulated queue, which ignores the size of their own order.
- **Known when the design was written.** The ten development days. From our other reports, on later days of the same contracts: a forecast from the
  book is far too small for a round trip; [plain waiting](../realized-spread-term/README.md) saves 20% to 30% of the cost; learned coefficients become
  outdated within weeks; the best prices of ROSE and ENJ hold less than 10,000 dollars.
