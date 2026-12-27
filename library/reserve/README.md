# The final test

A result can survive its study and still be luck, because it is the best of many. So we test each survivor once more, on days that were set aside for
this, with the same program and no new choices. The design is public before we read the first of these days, and we publish whatever comes out.

Nearly all order book studies share a calendar: every 15th day from 19 January 2023 to 14 December 2026. The days one week later, from 26 January 2023
to 21 December 2026, are closed to every study that uses it (`arena.RESERVE`). They have only one use, a last test of what survived.

This lock had a gap. The design and the program say that no study had read these days, and that was wrong. Seven of the 96 had been read before. The
[study of order flow](../../papers/order-flow-imbalance/README.md) has a calendar of its own, which the lock doesn't cover. It had read the best
prices of five of them on Bybit, in four of our eight contracts (8 October 2023, 4 June 2024, 30 January and 27 September 2025, 25 May 2026), and of
three on Binance (10 June and 8 October 2023, 5 February 2024). We had never tried the rule below on any of them. On the three days of Binance,
though, that study did follow a related signal, strong order flow, for a minute. Without the seven days the rule saves the same. (Prices and volumes
of nearly all days, without the order book, are in other studies too, as in every complete price history.)

Each result gets one test, with the program of its study. Rule, contracts, costs and hours stay as they are. If a rule learns afresh every day, it
does so here too: the one below learns from the first six hours and trades only in the hours after them. The design comes first. It is the first page
of the test's own file, with the questions, the results of the study and the wording for each outcome, and the program refuses to run while that file
is not public. We also check the program on days already seen, where it must repeat the study's own numbers.

Such a test can show that a result doesn't depend on the days that were chosen. It can't show that the result will last, because these days lie
between the others.

| Result | Design | Outcome |
| --- | --- | --- |
| [Choosing the moment to trade](../../papers/execution-timing/README.md) | [execution_timing.py](execution_timing.py) | **confirmed** on 96 days, read on 25 December 2026 |

## Choosing the moment to trade

The test confirms the saving, but not its fall from year to year. On the 96 reserved days, a client who has to trade 10,000 dollars within a minute
saves 0.30 basis points by letting the order book choose the moment. That is with a delay of 0.1 second, after the fees and after the worse prices
that an order of this size meets in the book. The study had found 0.31. According to the design, only this first question decides. The other lines of
the table are descriptions.

| Question | Study | Final test (t) | 95% interval | Answer |
| --- | ---: | ---: | ---: | --- |
| **Saving after the book and the fees**, basis points | 0.31 | 0.30 (13.7) | 0.25 to 0.35 | **confirmed** |
| Saving at the best price, basis points | 0.90 | 0.94 (11.8) | 0.76 to 1.13 | confirmed |
| Saving without delay, coarse price steps, % of the spread | 72.0 | 72.6 (17.6) | 63.1 to 82.1 | confirmed |
| Waiting first with a limit order, after fees, basis points | 4.11 | 4.07 (10.5) | 3.18 to 4.96 | confirmed |
| The rule added to that waiting, basis points | −1.49 | −1.40 (−8.0) | −1.80 to −1.00 | confirmed |
| Change of the saving per year, % of its average | −17.7 | −12.0 (−2.1) | −25.2 to 1.2 | not confirmed |

One question was new: how much does a large order keep? Far less. With 400,000 dollars instead of 10,000, the rule saves 0.12 basis points in Bitcoin
(0.003 to 0.24) instead of 0.56. In Ether it saves 0.04 instead of 0.39, and with an interval of −0.05 to 0.12 that may be nothing. The Bitcoin number
is barely above zero, and without the seven days its interval includes zero (−0.01 to 0.25). The rule sells into the thin side of the book, so size
takes the gain away.

In review, a second AI agent computed all answers again from the rows, and the rows of six contract-days from the order book, with code of its own.
Only the function that reads the book and the list of fees are shared. The numbers are the same. Without the seven days that another study had read,
89 are left, and the saving is still 0.30 (t = 13.4, interval 0.25 to 0.35). The other answers in the table don't change either. The test opened its
first book after the design was public.

The rows for every contract and day are in [execution-timing.csv](execution-timing.csv), and the answers are in
[execution-timing.json](execution-timing.json). An automatic test computes the answers again from the rows.

The limits of this test:

- The days come from the same years, contracts and exchange as those of the study, so it can't show that the saving will last.
- Our order is not in the data, so no test on them can show that it leaves later prices alone.
- We can't show that waiting really saves 4.07. The limit order stands in a simulated queue, here as in the study.
- "Confirmed" is about the average over the contracts, and about its sign. It doesn't mean that each of the eight contracts confirms the saving, and
  the size is an estimate with an interval.

## Why one last test is enough

The new days don't know how many rules were tried on the old ones. The best of many worthless rules looks good on the days on which it was chosen. On
independent new days it is just one ordinary rule again.

Lean proves this in [`ExecutionTimingOutcome.lean`](../../papers/execution-timing/ExecutionTimingOutcome.lean), for any number of candidates and any
way to choose. Say the new days are independent of the old ones, and the last test confirms each worthless candidate with a chance of at most α. Then
a worthless one is chosen *and* confirmed with at most α times the chance that a worthless one is chosen (`one_last_test`). The number of candidates
is not in the bound. But what counts as "confirmed" must be fixed before the new days are read, which is why the design is public first. The new
average is honest too: for the chosen candidate it is on average the true value, not more (`the_new_average_is_honest`).

The old days alone are not enough. Of a hundred independent worthless candidates, each with a 5% chance of looking good on them, at least one does so
in more than 99% of all cases (`the_search_finds_luck`). Two other studies prove more about such a search. In [151 trading
strategies](../../papers/trading-strategies-151/README.md), a bar n times as strict makes up for n tries, however the rules move together. In [turn of
the month](../../papers/turn-of-the-month/README.md), the best rule disappoints on average.

Real markets break one assumption: the new days are not independent of the old ones. Each reserved day but the last lies about a week from two days of
the study, and neighbours are alike. The saving on a reserved day and the average of its neighbours in the study have a correlation of 0.68 (our own
check of the saved rows, not in a table). `one_last_test` says what that costs. Suppose that being chosen on the old days raises a worthless rule's
chance of being confirmed, but by no more than some amount. Then that amount is added to α. We can't measure it, and if it is large the bound says
nothing. So luck that belongs to single days is now a poor explanation, but luck that belongs to the whole period from 2023 to 2026 is not excluded.
Only days after December 2026 can test that.

The other assumption is that the test errs no more often than α. That rests on `stats.mean_test`, which allows for days that resemble each other.
