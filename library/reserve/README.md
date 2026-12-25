# The final test

A result that survives a study can still be luck, because it is the best of many. So each survivor is tested once more, on days that were set aside
for this, with the same program and without any new choice. The design is public before the first of these days is read, and whatever comes out is
published.

All studies of order books share the same days: every 15th from 19 January 2023 to 14 December 2026. The days one week later, 26 January 2023 to 21
December 2026, are closed to every study that uses this calendar (`arena.RESERVE`). They have only one use: a last test of what survived.

**Seven of these 96 days had been read before.** The [study of order flow](../../papers/order-flow-imbalance/README.md) has a calendar of its own,
which this lock does not cover. It had read the best prices of five of them on Bybit, in four of our eight contracts (8 October 2023, 4 June 2024, 30
January and 27 September 2025, 25 May 2026), and of three on Binance (10 June and 8 October 2023, 5 February 2024). The design and the program say
"days that no study has read"; that was wrong. Nobody had tried the rule below on any of them, but on the three days of Binance that study did follow
a related signal, strong order flow, for a minute. Without these seven days the rule saves the same. (Prices and volumes of nearly all days, without
the order book, are in other studies too, as in every complete price history.)

- **One test per result**, with the program of the study. Rule, contracts, costs and hours stay as they are. A rule that learns afresh every day, as
  the one below does from the first six hours, does so here too and trades only in the hours after them.
- **The design comes first.** It is the first page of the test's own file, with the questions, the first results and the words for every outcome. The
  program refuses to run while that file is not public.
- **The program is checked on days already seen**, where it must repeat the study's own numbers.
- **What it can show:** that a result does not depend on the days that were chosen. What it cannot show: that it will last, for these days lie between
  the others.

| Result | Design | Outcome |
| --- | --- | --- |
| [Choosing the moment to trade](../../papers/execution-timing/README.md) | [execution_timing.py](execution_timing.py) | **confirmed** on 96 days, read on 25 December 2026 |

## Choosing the moment to trade

**The saving is confirmed; its fall from year to year is not.** On the 96 reserved days a client who has to trade 10,000 dollars within a minute saves
0.30 basis points (hundredths of a percent) by letting the order book choose the moment. This is with a delay of 0.1 second, and after the fees and
the worse prices that an order of this size meets in the book. The study had found 0.31. According to the design only this first question decides; the
other lines of the table are descriptions.

| Question | Study | Final test (t) | 95% interval | Answer |
| --- | ---: | ---: | ---: | --- |
| **Saving after the book and the fees**, basis points | 0.31 | 0.30 (13.7) | 0.25 to 0.35 | **confirmed** |
| Saving at the best price, basis points | 0.90 | 0.94 (11.8) | 0.76 to 1.13 | confirmed |
| Saving without delay, coarse price steps, % of the spread | 72.0 | 72.6 (17.6) | 63.1 to 82.1 | confirmed |
| Waiting first with a limit order, after fees, basis points | 4.11 | 4.07 (10.5) | 3.18 to 4.96 | confirmed |
| The rule added to that waiting, basis points | −1.49 | −1.40 (−8.0) | −1.80 to −1.00 | confirmed |
| Change of the saving per year, % of its average | −17.7 | −12.0 (−2.1) | −25.2 to 1.2 | not confirmed |

**New: a large order keeps far less.** With 400,000 dollars instead of 10,000 the rule saves 0.12 basis points in Bitcoin (0.003 to 0.24) instead of
0.56, and 0.04 in Ether (−0.05 to 0.12), which may be nothing, instead of 0.39. The Bitcoin number is barely above zero, and without the seven days
its interval includes zero (−0.01 to 0.25). The rule sells into the thin side of the book, so size takes the gain away.

**Checked again.** A second reader computed all answers from the rows, and the rows of six contract-days from the order book, with code of their own;
only the function that reads the book and the list of fees are shared. The numbers are the same. Without the seven days that another study had read,
89 are left, and the saving is 0.30 (t = 13.4, interval 0.25 to 0.35). The other answers in the table do not change either. This test opened its
first book after the design was public.

The rows for every contract and day are in [execution-timing.csv](execution-timing.csv), and the answers are in
[execution-timing.json](execution-timing.json); a test computes the answers again from the rows.

**What this test cannot show.**

- *That it will last.* The days come from the same years, contracts and exchange as those of the study.
- *That our order changes nothing.* The order is not in the data, so no test on them sees what it does to later prices.
- *That waiting really saves 4.07.* The limit order stands in a simulated queue, here as in the study.
- *That each of the eight contracts confirms it.* "Confirmed" is about the average over the contracts, and about its sign. The size is an estimate
  with an interval.

## Why one last test is enough

**Because the new days do not know how many rules were tried on the old ones.** The best of many worthless rules looks good on the days on which it
was chosen. On independent new days it is just one ordinary rule again.

Lean proves this in [`ExecutionTimingOutcome.lean`](../../papers/execution-timing/ExecutionTimingOutcome.lean), for any number of candidates and any way to choose:

- **`one_last_test`.** Say the last test confirms each worthless candidate with a chance of at most α. Then a worthless one is chosen *and* confirmed
  with at most α times the chance that a worthless one is chosen. The number of candidates is not in the bound. What counts as "confirmed" must be fixed
  before the new days are read; that is why the design is public first.
- **`the_new_average_is_honest`.** The new average of the chosen candidate is on average its true value, not more.
- **`the_search_finds_luck`**, the contrast: of a hundred unrelated worthless candidates, each with a chance of 5%, at least one looks good on the old days in
  more than 99% of all cases. Two other studies prove more about such a search:
  [151 trading strategies](../../papers/trading-strategies-151/README.md) that a bar n times as strict makes up for n
  tries, however the rules move together, and [turn of the month](../../papers/turn-of-the-month/README.md) that the best rule disappoints on average.

**Real markets break one assumption: that the new days are independent of the old ones.** Each reserved day but the last lies about a week from two
days of the study, and neighbours are alike: the saving of a reserved day and the average of its neighbours in the study have a correlation of 0.68
(our check of the saved rows). `one_last_test` says what that costs: if being chosen on the old days raises the chance that a worthless rule is
confirmed by at most some amount, that amount is added to α. We cannot measure it, and if it is large the bound says nothing. So luck that belongs to
single days is now a poor explanation; luck that belongs to the whole period from 2023 to 2026 is not excluded. Only days after December 2026 can test
that. The second assumption, that the test errs no more often than α, rests on `stats.mean_test`, which allows for days that resemble each other.
