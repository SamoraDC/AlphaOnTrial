# Does the stock market rise before the Fed speaks?

Lucca and Moench (2015), [The Pre-FOMC Announcement Drift](https://doi.org/10.1111/jofi.12196), *Journal of Finance* 70(1), 329–371. We did not read
the article but the open [staff report 512 of the New York Fed](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf),
public since September 2011 and revised in August 2013; page and table numbers are those of the report. We found no code by the authors.

> **Summary.** From 1994 to 2011 the US stock market rose before the interest rate decisions of the Federal Reserve (the Fed), and eight days a year
> held a large part of the gain of stocks. We reproduced this with closing prices: 0.36% per meeting. In the 124 meetings since, 0.13% was left, and
> the data do not say whether this is what remains of the effect or only chance. After costs 0.03% is left, so a profit is not shown. In these later
> years, whoever held stocks only on these days earned less per unit of risk than whoever stayed invested, which may also be chance: these days earned
> less, and the other days almost three times as much as before. The payer was whoever sold before the announcement; not even the authors know who
> that was.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1994-09 to 2011-03 | 1994-09 to 2011-03 | 1980-01 to 1993-12 | 2011-04 to 2026-10 | 2011-04 to 2015-01 | 2015-03 to 2026-10 |
| **Market above bills on the day of a Fed announcement**, % per meeting | 0.36 (3.7)\* | 0.36 (2.4)\* | 0.20 (2.6)\* | 0.13 (1.2) | 0.26 (1.5) | 0.087 (0.7) |
| … the same after trading costs |  | 0.26 (1.7) | 0.096 (1.3) | 0.031 (0.3) | 0.16 (0.9) | −0.013 (−0.1) |
| The same minus all other days, % per meeting | 0.35 (3.5)\* | 0.34 (2.2)\* | 0.17 (2.2) | 0.082 (0.8) | 0.21 (1.2) | 0.041 (0.3) |
| Announcement day without the minutes around the announcement, % per meeting (data 1996-01 to 2026-10) | 0.34 (5.6)\* | 0.42 (2.7)\* |  | 0.069 (0.8) | 0.16 (0.7) | 0.039 (0.6) |
| European market above bills, closed before the announcement, % per meeting (data 1994-09 to 2026-10) |  | 0.47 (2.8)\* |  | 0.25 (2.2) | 0.15 (0.8) | 0.28 (2.0) |
| Extra return when the VIX is one standard deviation higher, % per meeting (data 1994-09 to 2026-10) | 0.31 (3.9)\* | 0.32 (1.2) |  | 0.38 (1.6) | 0.36 (0.3) | 0.39 (1.9) |
| Sharpe ratio of holding only these days, minus holding always, per year |  | 0.50 (1.7) | 0.074 (0.2) | −0.42 (−1.4) | −0.42 (−0.8) | −0.45 (−1.2) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **36%** of the effect in the sample (95% interval −34% to 445%). The drop is 0.23 (t = 1.24, p = 0.12).
- Half-life, if it decayed exponentially from the end of the sample: 4.24 years (95% interval: 0 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 85%; the smallest effect that would be found with a probability of 80% is 0.33. If half of the effect were lost, this would show as a drop with probability 24%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2012-10, from 0.39 to 0.074, p = 0.43 (searched from 1999-10 to 2022-01).

![Market above bills on the day of a Fed announcement over time](results/effect.svg)

Data: 18 public files, addresses and hashes in `results/results.json`. The design was public in commit `7755d5f` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Eight days a year seemed to hold most of the reward for owning stocks. The committee of the Federal Reserve that sets interest rates (FOMC) meets on
days known long before. From September 1994 to March 2011 it announced its decision at about 2:15 pm. In the 24 hours to 2 pm the S&P 500 gained 0.49%
on average above bills (Table 2), and after the announcement it gained nothing more. These windows account for 80% of the premium of those years, that
is, of the gain of stocks above bills.

The days were not riskier than others: the standard deviation was 1.2% in both groups (Table 3). Bonds did not move, and no such rise came before
other news.

## Reproduction

We reproduce the result, but not with the famous window. Free data have one price a day, so we measure from close to close on the announcement day.
The paper prints this version too (Table B.3), and with its method our numbers are nearly the same:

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

Our own t-value for the main effect (the estimate divided by its standard error; about two is needed) is 2.4, not 3.6: good and bad meetings come in
runs, as the authors find too (p. 19), and our errors allow for that.

- **The news itself did not pay.** Without the minutes around the announcement the day earned 0.42%, on 121 meetings since 1996. This number still
  contains the last hour and a half of trading. The paper, with prices from within the day, has 0.34% from the previous close to 2 pm.
- **It was not only American.** European stocks, in dollars, gained 0.47%, and Europe's exchanges close before the announcement. The paper has 0.29%
  to 0.52% in five countries, in their own currencies (Table 6).
- **More fear, more gain: not clear here.** When the VIX, the volatility that option prices imply, was one standard deviation higher, the day gained
  0.32% more, as published, but with t = 1.2. The authors leave out 29 October 2008, when their window gained 9.5%. If we include that meeting, our
  0.32% falls to 0.23%.

## After the sample

The later data show neither that the effect is still alive nor that it is dead. A meeting day earned 0.13% (t = 1.2, 124 meetings), and the interval
for what is left runs from less than nothing to more than the whole effect. An unchanged effect would have shown with a probability of 85%, so the
full 0.36% is doubtful, though not excluded. A loss of half would have been seen with a probability of only 24%.

- **The split at publication does not help.** The day earned 0.26% on the 31 meetings before it and 0.09% on the 93 after it; neither is clearly above
  zero.
- **The part outside the news shrank most.** Without the minutes around the announcement 0.07% is left of 0.42% (t = 0.8). Taken alone, this fall is
  clear (one-sided p = 0.03, the probability that chance alone makes such a fall), but it is one of six that we tested.
- **Europe kept more.** European stocks gained 0.25% (t = 2.2), and 0.28% since publication (t = 2.0). Both intervals include zero. The returns are in
  dollars, so part of this may be the exchange rate.
- **Did it move to press conferences?** From 2011 to 2018 the market gained 0.37% at the 32 meetings with one (t = 1.8) and lost 0.11% at the 30
  without (t = −0.7). Since 2019 every meeting has one, and the gain was 0.12% (t = 0.8), not clearly different from zero or from the earlier 0.37%.
  We chose this split after reading about it, so it is not a test.

## Can it be traded?

A profit is not shown, because the gain is small and the meetings are few; costs come on top. A round trip (one purchase and one sale) costs 0.10% and
leaves 0.03% per meeting (t = 0.3), and −0.01% since publication. The amount of money is no obstacle: an S&P 500 fund or future can take large orders.

After the sample, holding stocks only on these days had a Sharpe ratio (gain above bills per unit of risk) of 0.31 a year before costs, and holding
them always 0.73. In the sample it was 0.86 against 0.35. Neither difference is clear: 0.50 in the sample (t = 1.7), −0.42 later (t = −1.4).

## Who pays

**In the authors' view** the drift "is a puzzle" (p. 25). They discuss four candidates (pp. 19–23):

- *A reward for risk.* But in the hours before the news, prices move less and people trade less.
- *Good surprises.* To explain the drift, investors would have to be surprised at each meeting by an interest rate at least 0.12 percentage points
  lower than expected; futures show about 0.01.
- *Leaks.* But the gain before the announcement does not predict the reaction to it.
- *Investors who step aside.* In a variant of a model of [Duffie (2010)](https://doi.org/10.1111/j.1540-6261.2010.01569.x) some sell before the date,
  and the others want to be paid for holding all shares. The authors doubt it: "it is not immediately clear why it would be optimal for the
  inattentive investors to sell out of their positions" (p. 20).

**In the data** the payer is whoever sold at the close before the announcement day and came back later. On average this cost 0.36% per meeting in the
sample, and later 0.13%, which may be zero. Everybody who holds shares gains, and those who stepped aside miss the gain. Prices do not show who they
were.

**Why they accept it** is a hypothesis. One candidate is fear of the event: somebody who dislikes a surprise sells first and pays for calm. Hu, Pan,
Wang and Zhu ([2022](https://doi.org/10.1016/j.jfineco.2021.09.015)) find such a rise before other big news too, unlike Lucca and Moench, and link it
to uncertainty that builds up and fades before the news. Guo, Hung and Kontonikas ([2020](https://repository.essex.ac.uk/26788/1/untitled.pdf)) point
the other way: they see the drift only when investors are optimistic. Our own test, more gain with a higher VIX, was clear neither in the sample (t = 1.2)
nor later (t = 1.6).

**What changed.** Dated facts, none of them shown to be the cause:

- *September 2011*: the paper was public. The authors later saw the gain begin [some hours
  earlier](https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence/) at meetings with a press
  conference, from the open of the day before, and suspected that some traders buy early, before the others. Our daily prices over all later meetings
  do not show it: the day before gained 0.04% (t = 0.4), against 0.17% in the sample.
- *April 2011*: [press conferences](https://www.federalreserve.gov/newsevents/pressreleases/monetary20110324a.htm) at every other meeting; *January
  2019*: [at every one](https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20180613.pdf).
- *March 2013*: since then the statement always comes [at 2 pm](https://www.federalreserve.gov/newsevents/pressreleases/monetary20130313a.htm).
- *From 2016 to 2019*: calmer markets. Kurov, Wolfe and Gilbert ([2021](https://doi.org/10.1016/j.frl.2020.101781)) find the drift nearly gone and
  explain this by lower uncertainty, not by traders who had read the paper.

**Luck, rivals, new rules, or a loser who went away?** Our numbers cannot separate them. The fall from 0.36% to 0.13% may itself be luck (one-sided p
= 0.12). From 1980 to 1993, when the Fed did not yet announce its decisions, the last day of a meeting gave 0.20% (t = 2.6), nearer to the later
value: a hint of luck in the sample, but no proof. Trading costs are the least likely cause of a change, with eight trades a year.

## What Lean proves

A calendar can only win if risk and reward fall on different days. [`PreFomcDrift.lean`](PreFomcDrift.lean) proves this for any number of days and any
distribution with a variance.

**When the calendar wins.** If returns of different days are uncorrelated and the market earns something in total, holding only chosen days has the
better Sharpe ratio exactly when their share of the premium exceeds the square root of their share of the variance. With equal risk, a chosen day must
earn more than 1 + √(n/k) times as much as another: 6.6 times for eight days in 252.

<!-- table shares: Days, Meetings, Premium on meeting days %, Variance on them %, Share needed %, Capacity absent % -->
| Days | Meetings | Premium on meeting days % | Variance on them % | Share needed % | Capacity absent % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1980 to 1993 | 114 | 20.6 | 3.12 | 17.7 | 87.6 |
| The paper's sample | 132 | 41.0 | 2.62 | 16.2 | 96.1 |
| After the sample | 124 | 8.13 | 3.71 | 19.3 | 56.4 |
| After publication | 93 | 5.77 | 3.06 | 17.5 | 48.4 |
<!-- /table -->

In the sample the days had 41% of the premium (of simple returns, not logarithms) and needed 16%. Later they had 8% and needed 19%.

**When no calendar wins.** There is exactly one case in which no timetable fixed in advance beats holding always: the market earns no less than bills,
and every day pays in proportion to the risk that it adds. Here the returns of different days may be correlated. So if the premium were only a reward
for variance, this calendar could not win. A reward for another danger, such as a rare shock that never came, is not covered by the theorem.

**How many must step aside.** Suppose every investor weighs expected gain against variance, and the high premium comes only from those who leave. Then
96% of the capacity to bear risk was absent in the sample, which is hard to believe, and 56% later. The authors' objection is proved too: by the same
yardstick, whoever leaves does worse than by staying.

**What went wrong.** [`PreFomcDriftOutcome.lean`](PreFomcDriftOutcome.lean) treats two plans, for any number of days and any cost.

- *Replace*: hold only the chosen days. They must earn more than a bar that rises with what all other days pay.
- *Add*: hold always, and a little more on the chosen days. It is enough that their share of the premium after costs exceeds their share of the
  variance, not its square root: a much lower bar.

With our averages the bar for replacing was 0.10% per meeting in the sample and 0.35% later, before costs. The gain went the other way, from 0.36% to
0.13%. Each change alone would have left the calendar just ahead; together they put it far behind. An average day without a meeting paid 0.017% in the
sample and 0.048% later. Adding would have helped before costs (8.1% of the premium for 3.7% of the variance) but not after them.

**What the data do not show.** The theorems take averages as known. Ours are uncertain: 0.35% lies inside the interval of the later gain (up to
0.37%). We did not test whether different days are uncorrelated, and variance is not every danger. **For a trader:** before you follow a calendar, ask
how much the market earns on the days when you stay out.

## Deviations and limits

- **Another window.** A window from close to close also contains the reaction to the announcement and, later, most of the press conference. For
  meetings with a press conference, the row without the minutes around the announcement leaves out everything until one hour after its start.
- **Dates.** Meetings since 1994 come from the [San Francisco
  Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/), earlier ones from the [Federal
  Reserve](https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm). As in the paper, the meetings of 18 December 1990 and 26 March
  1996 are left out, because policy news came out at another hour on those days, and so are those from February to August 1994, when the hour still
  changed. From 1980 to 1993 we count 114 meetings, the paper 113 (Table 4). The cancelled meeting of 18 March 2020 does not count.
- **Few observations.** A gain as large as in the sample shows with a probability of 80% after 102 unrelated meetings (13 years), or after 214 (27
  years) with runs like those of the sample. Half of that gain needs 347 or 784 meetings. We have 124.
- **Errors.** When good and bad meetings come in runs, an error taken over all days gives too many false alarms in the comparison with other days.
  Meetings therefore have an error of their own; our [test](../../tests/papers/test_pre_fomc_drift.py) on made-up data accepts at most 10% false
  alarms.
- **Costs.** We charge 0.10% for a round trip, as for the [turn of the month](../turn-of-the-month) and [holidays](../preholiday-returns); an order of
  100 million dollars in the largest S&P 500 fund costs 0.065% ([CME Group, April 2015](https://thehedgefundjournal.com/the-big-picture-d1/)).
- **Known when the design was written.** We knew no later number, but we knew the literature above: the drift is said to have shrunk and moved to
  meetings with a press conference.
- **What could overturn the answer:** intraday prices and more meetings.
