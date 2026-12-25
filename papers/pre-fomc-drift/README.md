# Does the stock market rise before the Fed speaks?

Lucca and Moench (2015), [The Pre-FOMC Announcement Drift](https://doi.org/10.1111/jofi.12196), *Journal of Finance* 70(1), 329–371. We read
not the article but the open [staff report 512 of the New York Fed](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf),
public since September 2011 and revised in August 2013; page and table numbers are its own. We found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1994-09 to 2011-03 | 1994-09 to 2011-03 |
| **Market above bills on the day of a Fed announcement**, % per meeting | 0.36 (3.7)\* | 0.36 (2.4)\* |
| … the same after trading costs |  | 0.26 (1.7) |
| The same minus all other days, % per meeting | 0.35 (3.5)\* | 0.34 (2.2)\* |
| Announcement day without the minutes around the announcement, % per meeting (data 1996-01 to 2011-03) | 0.34 (5.6)\* | 0.42 (2.7)\* |
| European market above bills, closed before the announcement, % per meeting |  | 0.47 (2.8)\* |
| Extra return when the VIX is one standard deviation higher, % per meeting | 0.31 (3.9)\* | 0.32 (1.2) |
| Sharpe ratio of holding only these days, minus holding always, per year |  | 0.50 (1.7) |

\* the 95% interval excludes “no effect”.

![Market above bills on the day of a Fed announcement over time](results/effect.svg)

Data: 18 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Eight days a year seemed to hold most of the reward for owning stocks. The committee of the Federal Reserve that sets interest rates (FOMC)
meets on days known long before. From September 1994 to March 2011 it announced its decision at about 2:15 pm. In the 24 hours to
2 pm the S&P 500 gained 0.49% on average above bills (Table 2), and nothing more after the announcement. Such windows made 80% of the
premium of those years.

The days were not riskier than others: the standard deviation was 1.2% in both groups (Table 3). Treasury bonds
did not move, and other economic news had no such rise before it.

## Reproduction

Reproduced, but not with the famous window. Free data have one price a day, so we measure from the close before the announcement day to its
close. The paper prints this version too (Table B.3), and with its method our numbers are nearly the same:

<!-- table like_the_paper -->
| Measure | Paper | t, paper | Ours | t, ours |
| --- | ---: | ---: | ---: | ---: |
| Mean on meeting days, % | 0.36 | 3.70 | 0.35 | 3.60 |
| Meeting days minus others, % | 0.35 | 3.50 | 0.34 | 3.45 |
| The same since 1980, % | 0.27 | 3.90 | 0.26 | 3.98 |
| Yearly gain on meeting days, % | 2.90 |  | 2.82 |  |
| Yearly gain on other days, % | 2.34 |  | 2.23 |  |
| Share of the premium on meeting days, % | 55.3 |  | 55.9 |  |
| Sharpe ratio of the meeting days | 0.92 |  | 0.89 |  |
| Slope on the VIX, % | 0.31 | 3.90 | 0.32 | 2.02 |
| Slope on the VIX with 29 October 2008, % |  |  | 0.23 | 1.28 |
<!-- /table -->

*Log returns (simple ones for the VIX) and the paper's standard errors, which treat meetings as unrelated. Its VIX row (Table 9) uses 2 pm to 2 pm.*

Our own t-value for the main effect is 2.4, not 3.6: good and bad meetings come in runs, as the authors find too (p. 19), and our errors allow for that.

- **It comes before the news.** Without the minutes around the announcement the day earned 0.42%, on 121 meetings since 1996. The paper has 0.34% up to
  2 pm. Ours still holds the late afternoon.
- **It was not only American.** European stocks, in dollars, gained 0.47%, and Europe's exchanges close before the announcement. In five
  countries the paper has 0.29% to 0.52% more than on other days (Table 6).
- **More fear, more gain, but this hangs on one date.** A higher VIX, the volatility that option prices imply, came with 0.32% more per standard
  deviation, as published, but with t = 1.2. The authors leave out 29 October 2008, when their window gained 9.5%. Most of that belongs to our
  day before. With that meeting our slope falls to 0.23%.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** nobody has been identified: the drift "is a puzzle" (p. 25). They discuss four candidates (pp. 19–23):

- *A reward for risk.* But prices move less and fewer shares change hands before the announcement.
- *Good surprises.* They would have to be 0.12 points of interest rate per meeting; futures show about 0.01.
- *Leaks.* But the gain before the announcement does not predict the reaction to it.
- *Investors who step aside.* In a model of [Duffie (2010)](https://doi.org/10.1111/j.1540-6261.2010.01569.x) some sell before the date, and pay the others for
  holding all shares. The authors doubt it: "it is not immediately clear why it would be optimal for the inattentive investors to sell
  out of their positions" (p. 20).

**In the data**: TODO after opening

**Why they accept it**: TODO after opening

**What changed**: TODO after opening

## What Lean proves

A calendar can only win if risk and reward fall on different days. [`PreFomcDrift.lean`](PreFomcDrift.lean) proves this for any number of days and any
distribution with a variance.

**When the calendar wins.** If returns of different days are uncorrelated and the market earns something in total, holding only chosen days has the better
Sharpe ratio (gain above bills per unit of risk) exactly when their share of the premium exceeds the square root of their share of the variance. With equal risk,
a chosen day must earn more than 1 + √(n/k) times as much as another: 6.6 times for eight days in 252.

<!-- table shares: Days, Meetings, Premium on meeting days %, Variance on them %, Share needed %, Capacity absent % -->
| Days | Meetings | Premium on meeting days % | Variance on them % | Share needed % | Capacity absent % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1980 to 1993 | 114 | 20.6 | 3.12 | 17.7 | 87.6 |
| The paper's sample | 132 | 41.0 | 2.62 | 16.2 | 96.1 |
<!-- /table -->

In the sample the days had 41% of the premium (of simple returns, not logarithms) and needed 16%. Their Sharpe ratio was 0.86 a year against 0.35 for
holding always. The difference, before costs, is not clearly above zero (t = 1.7).

**When no calendar wins.** No timetable fixed in advance, with any sizes, beats holding always exactly when the market earns no less than bills and every day pays in
proportion to the risk that it adds. Here days may be correlated. So if the premium were only a reward for variance, this calendar could not win. A reward for another
danger, such as a rare shock that never came, escapes the theorem.

**How many must step aside.** Suppose every investor weighs expected gain against variance, and the high premium comes only from those who leave. Then the absent share of the
capacity to bear risk is one minus the ordinary premium per unit of variance divided by that of the day: 96% in the sample, hard to believe.
The authors' objection is proved too: whoever leaves does worse than by keeping the usual shares.

**For a trader:** few days are enough, but only if they pay many times more than the others. Lean does not show that the measured averages are the true ones.
Real days are only roughly uncorrelated, and nobody knows the averages in advance.

## Deviations and limits

- **Another window.** Close to close also holds the reaction to the announcement and, later, most of the press conference. The minutes that we take out then
  reach to one hour after its start.
- **Dates.** Meetings since 1994 come from the [San Francisco Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/),
  earlier ones from the [Federal Reserve](https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm). As in the paper, 18 December 1990 and 26 March 1996
  are left out, because news came earlier, and February to August 1994, when the hour still changed. From 1980 to 1993 we count 114 meetings, the paper 113 (Table 4).
  The meeting planned for 18 March 2020 does not count: an unscheduled one replaced it.
- **Few observations.** A gain as large as in the sample shows with a probability of 80% after 102 unrelated meetings (13 years), or after 214 (27 years) with
  runs like those of the sample. Half of it needs 347 or 784. *Inconclusive* is a likely answer.
- **Errors.** On made-up data with such runs, an error taken over all days gave 16% false alarms in the comparison with other days. Meetings now have
  their own (6%).
- **Related studies.** [Turn of the month](../turn-of-the-month) and [days before holidays](../preholiday-returns) test other calendars; here an event is on the date.
- **Costs.** We charge 0.10% for a round trip, as in the other two calendar studies; 100 million dollars in the largest S&P 500 fund cost 0.065%
  ([CME Group, April 2015](https://thehedgefundjournal.com/the-big-picture-d1/)). Early in the sample it was probably more.
- **Known when the design was written.** We computed no later number, but knew that the drift is said to have shrunk
  ([Kurov, Wolfe and Gilbert 2021](https://doi.org/10.1016/j.frl.2020.101781) call it "disappearing") and moved to meetings with a press conference, and that the authors
  wrote an [update](https://ideas.repec.org/p/fip/fednls/87294.html). The later table of meetings with and without a press conference was chosen for this, so it is no test.
