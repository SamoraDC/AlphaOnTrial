# If you have to trade within a minute, is it worth choosing the moment?

Stoikov and Waeber (2016), [Reducing transaction costs with low-latency trading algorithms](https://doi.org/10.1080/14697688.2016.1151926),
*Quantitative Finance* 16(9), 1445–1451. **We could not read the article**: no legal open copy was found that a program may fetch. We rebuilt the
method from the [abstract](https://ideas.repec.org/a/taf/quantf/v16y2016i9p1445-1451.html) and from Stoikov's
[slides](https://av.fields.utoronto.ca/programs/scientific/13-14/finance/Stoikov.pdf) of October 2013, "Time is Money". We found no code (GitHub,
web search).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2010-07 to 2010-07 |
| **Saving against an order at the end of the minute, no delay, best price**, % of the spread | 33.3 |
| Part of this saving that is lost when the order comes two seconds late, % of the saving | 66.0 |
| Saving of a client who has to trade 10,000 dollars, 0.1 second late, basis points of the value traded |  |
| Loss of the owner of the resting order that the rule hits, ten seconds later, net of the half-spread earned, % of the spread |  |
| What the rule adds for a client who first waits with a limit order, after fees, basis points of the value traded |  |
| Change of the saving of the client who has to trade, after the book and the fees, % per year |  |

\* the 95% interval excludes “no effect”.

![Saving against an order at the end of the minute, no delay, best price over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

**A client who must sell anyway saves a third of the spread by looking at two numbers in the book.** The authors sell one lot per minute. The
benchmark (TWAP: equal orders at equal times) sells at the end of the minute. Their rule watches the *imbalance*: the
size waiting at the best bid, as a share of the size waiting at both best prices. When few buyers are left, the price is about to fall: sell.
When many are left, wait, but the minute runs out. A dynamic program weighs the two.

On five-year US Treasury bonds in July 2010 the rule got 31 dollars more per share than the benchmark, with a spread of 78 (slide 24). With one
millisecond of delay it was about a third of the spread (abstract); from two seconds on the rule was "similar to TWAP" (slide 28). A fee cannot kill
this use of a forecast, because both orders pay it.

## Reproduction

**The rule works on the development days, and saves more than in the paper: 75% of the spread instead of 40%.** The bond quotes are sold, so the
number itself is *not testable*. We use the eight USDT perpetuals of Bybit that all our order-book studies share, on ten days from January to June
2023. A saving is compared as a share of the spread only where the price step of the day is at least half a basis point (hundredth of 1%), as it was
for the bond; in Bitcoin and Ether every move is many spreads.

<!-- table comparison: Average, Paper, Development -->
| Average | Paper | Development |
| --- | ---: | ---: |
| Saving, no delay, % of the spread | 40.1 | 75.3 |
| … 0.1 s late | 21.6 | 64.9 |
| … 2 s late | 13.5 | 37.0 |
| … when the rule sees the book of another hour |  | −1.04 |
| Standard deviation of one lot, % of the spread | 63.0 | 464 |
| Seconds until the order |  | 21.1 |
| Orders in the last second, % |  | 12.0 |
| Part of the saving that the imbalance explains, % |  | 89.1 |
| Minutes | 5,649 | 64,080 |
| 10,000 dollars, 0.1 s late, after fees, bp |  | 0.36 |
<!-- /table -->

*Contracts with a coarse price step; the last line has all eight. Paper: slide 24; for delays the curve of slide 28, read off by eye. Orders in the
last second are mostly forced: the good moment never came.*

- **Why more?** Probably because a minute moves these prices much further: the result of one lot varies by 464% of the spread, against 63% for the bond.
- **It is not chance.** A rule that looks at the book of another hour saves nothing (−1%).
- **Delay costs similar amounts.** Two seconds cost 27% of the spread there and 38% here.
- **The simplification holds.** The authors minimise the imbalance at the sale, not the price. The slope of price on imbalance times the imbalance
  gained explains 89% of our saving.
- **A real order keeps far less**: 0.36 basis points for 10,000 dollars, 0.1 seconds late. The rule sells into the thin side of the book.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** They do not say. The talk only states that "selling on small imbalances can be profitable" (slide 8). By the rule itself,
it is the owner of the last resting orders on a queue that is running out: they buy just before the price falls.

**In the data.** TODO after opening

**Why they accept it.** TODO after opening

**What changed.** TODO after opening

## What Lean proves

[`ExecutionTiming.lean`](ExecutionTiming.lean) takes any price process and any rule that uses only what is known at its moment.

1. **The saving is the forecast.** The average saving is exactly the fall of the price that could be foreseen after the order *arrived*. A delay
   costs what could be foreseen until then. If nothing can be foreseen, no rule saves anything at any speed.
2. **The authors' rule is the best one**, under two hypotheses: the imbalance of now tells all that the past can tell about the next one, and the price
   plus a fixed multiple of the imbalance is a fair game (nobody can foresee its change). Then a saving *is* that multiple times the imbalance
   gained, so minimising the imbalance is right. No rule with the same delay beats theirs on average, not even one that remembers the whole
   past, and a slower order never saves more. The trade region only grows as time runs out.
3. **Who can use the forecast.** A client who has to sell gains exactly when the foreseen fall exceeds what the book takes *in addition* at
   that moment, compared with the end; the fee has no say. A trader who does not have to trade needs a fall above both costs of the book and both
   fees. The owner of the resting orders that the client hits loses when the fall exceeds what the book paid them.

An example with two coins shows that the hypotheses of the second theorem can hold together, with a positive saving.

**What real markets break.** The first and third statements need only finite averages. The second is a picture: the multiple may change
within the day, and the past may tell more. The 89% above support it on average only.

**For a trader:** the hurdle depends on who uses the forecast. For the client it is only the thinner book. It grows with the order, so the same signal
can save money on a small lot and lose it on a large one.

## Deviations and limits

- **Sources.** Abstract and slides, not the article. Slide 24 calls 31.26 of 78 dollars, without delay, "1/3 of the spread"; it is
  40%. The abstract gives about a third at 1 ms, and the main effect is compared with that. The published loss at two seconds (66%) divides our
  reading of the curve by 31.26; the dashed line in that figure, near 26 dollars, would make it 79%.
- **Our clock is coarse.** Books come every 0.1 seconds. "No delay" trades at the price of the same book, which nobody can count on. The paper's
  milliseconds stay untested.
- **Learning.** They learn on the day before. Our days lie 15 days apart, so we learn on a day's first six hours and trade on the rest, ten
  minutes later. The rule learned 15 days before is a column of the [latency table](results/latency.csv).
- **Both sides.** They only sell. We buy and sell in every minute, so that trends cancel.
- **The price step of the bond** is our reading of the 78 dollars: 1/128 of a point on a million dollars, 0.78 basis points.
- **No impact, no queue.** Our order leaves no trace in later prices. The client who first waits with a limit order stands at the end of
  the queue (a table shows all four rules) and goes to the market as soon as the rule says so; a better combination may exist.
- **Known when the design was written.** The ten development days. From our other reports, on later days of the same contracts: a forecast from the
  book is far too small for a round trip; plain waiting saves 20% to 30% of the cost; learned coefficients age within weeks; the best prices of
  ROSE and ENJ hold less than 10,000 dollars; a point at 0.1 seconds is unreliable; and the [report on order flow](../order-flow-imbalance/README.md).
