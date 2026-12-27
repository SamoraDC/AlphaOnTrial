# Does the stock market rise before the Fed speaks?

Lucca and Moench (2015), [The Pre-FOMC Announcement Drift](https://doi.org/10.1111/jofi.12196), *Journal of Finance* 70(1), 329–371. We worked from
the open [staff report 512 of the New York Fed](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr512.pdf), public since
September 2011 and revised in August 2013, and did not read the journal version. Page and table numbers are those of the report. We found no code by
the authors.

> **Summary.** Eight days a year, all known long in advance, used to bring a large part of what US stocks earned: the days on which the Federal
> Reserve announces its interest rate. From 1994 to 2011 the market gained 0.36% on such a day, from close to close, and our data agree with the
> paper's. In the 124 meetings since then it has gained 0.13%, and we can't say whether that is what remains of the effect or only chance. After costs
> 0.03% is left, which may just as well be nothing. Fed days now pay less and all others almost three times as much as before, so an investor who held
> stocks only on Fed days earned less per unit of risk than one who never left the market, although this may be chance as well. The losers are
> investors who sold before the announcement, and not even the authors know who they were.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **36%** of the effect is left (95% interval −34% to 445%). The drop is 0.23 (t = 1.24, p = 0.12).
- If the effect decayed exponentially from the end of the sample, its half-life is 4.24 years (95% interval: 0 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 85%. Had half of it gone, that would have shown as a drop with probability 24%. The smallest effect found with a probability of 80% is 0.33.
- If there was one sudden break, its most likely date is 2012-10, from 0.39 to 0.074 (p = 0.43, searched from 1999-10 to 2022-01).

![Market above bills on the day of a Fed announcement over time](results/effect.svg)

Data: 18 public files, addresses and hashes in `results/results.json`. The design was public in commit [`7755d5f`](https://github.com/SamoraDC/AlphaOnTrial/blob/7755d5ff44/papers/pre-fomc-drift/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Between September 1994 and March 2011, eight windows of 24 hours a year brought 80% of the equity premium, which is what US stocks earn above Treasury
bills. Each window ends at 2 pm on a day when the FOMC, the committee that sets the Fed's interest rate, announces its decision. The dates are known
long in advance, and in those years the decision came out at about 2:15 pm. So the gain, 0.49% for the S&P 500 in an average window (Table 2), was
made before there was any news, and afterwards nothing was added.

These days weren't riskier, either. Their standard deviation was 1.2%, the same as on other days (Table 3). Bonds didn't move, and Lucca and Moench
found no such rise ahead of other news.

## Reproduction

We had to give up the 2 pm window, because free data come with one price a day. Instead we measure from close to close on the day of the announcement,
a version that the paper also has (Table B.3). Computed the authors' way, our numbers land very close to theirs:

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

*Log returns (simple ones for the VIX) and the paper's standard errors, which treat meetings as unrelated. The VIX row of the paper (Table 9) runs
from 2 pm to 2 pm.*

Our own standard errors are larger. Good and bad meetings tend to come in runs, which the authors noticed too (p. 19), and once you allow for that,
the t-value of the main effect drops from 3.6 to 2.4.

The news itself added nothing. Cut the minutes around the announcement out of the day, and it still made 0.42%, on 121 meetings since 1996. Our number
keeps the last hour and a half of trading, while the paper has intraday prices and can stop at 2 pm, with 0.34% since the previous close. Europe
points the same way. Its exchanges are already closed when the Fed speaks, and yet its stocks gained 0.47% on these days, in dollars. (For five
countries, each in its own currency, Table 6 of the paper has 0.29% to 0.52%.)

We're less sure about fear. In the paper the gain grows with the VIX, the volatility implied by option prices, and our slope matches the published
one: 0.32% more for one standard deviation. But its t-value is only 1.2, and a single meeting moves it. The authors leave out 29 October 2008, when
their window gained 9.5%. With that day included, our 0.32% becomes 0.23%.

## After the sample

Over the 124 meetings since April 2011 the average is 0.13%, with a t-value of 1.2, and that leaves a lot open. The part of the effect that survives
could be less than nothing or more than all of it. Had nothing changed, we'd have had an 85% chance of seeing the gain, which makes the full 0.36%
doubtful but doesn't rule it out. And if half of it had disappeared, these data would have shown the loss with a probability of only 24%.

More meetings could overturn our answer, and so could intraday prices. The meetings will take patience, though. To see a gain of the old size with a
probability of 80% you need 102 of them if they are unrelated, and 214 if good and bad ones come in runs as they did in the sample. That is 13 or 27
years. For half the size it's 347 or 784 meetings.

Cutting these years at publication doesn't help. The 31 meetings before it average 0.26%, the 93 after it 0.09%, and neither number is clearly above
zero.

The part of the day without the news shrank most, from 0.42% to 0.07%. Taken alone that would count as a clear fall (one-sided p = 0.03, so chance
alone would seldom produce it), but it's one of six that we tested. Europe held up better, with 0.25% on these days, and 0.28% since publication. The
t-values of 2.2 and 2.0 look good, yet both intervals include zero, and since these are dollar returns, part of it may be the exchange rate.

Has the drift moved to the meetings with a press conference, as the later literature says? From 2011 to 2018 it looks that way: the market gained
0.37% at the 32 meetings that had one, and lost 0.11% at the 30 that didn't (t = 1.8 and −0.7). But we made this split because we had read about it,
so it's no test. And since 2019, with a press conference at every meeting, the average has been 0.12% (t = 0.8), which is clearly different neither
from zero nor from the earlier 0.37%.

## Can it be traded?

Before costs the trade now makes 0.13% a meeting. A round trip costs 0.10%, and the 0.03% that remains has a t-value of 0.3 (since publication it's
−0.01%). With so small a gain on so few meetings we can't show a profit. The amount of money is no obstacle, since an S&P 500 fund or future could
take large orders. We use the same 0.10% for the [turn of the month](../turn-of-the-month) and [holidays](../preholiday-returns). For comparison, an
order of 100 million dollars in the largest S&P 500 fund costs 0.065% ([CME Group, April 2015](https://thehedgefundjournal.com/the-big-picture-d1/)).

A trader who follows the calendar also gives up what stocks earn on all the other days. In the sample that looked worth it, with a Sharpe ratio of
0.86 a year before costs against 0.35 for holding always. Later it was 0.31 against 0.73. Neither gap is clear, though (t = 1.7 and −1.4).

## Who pays

The drift was paid by investors who sold at the close before the announcement day and bought back later. It cost them 0.36% a meeting on average in
the sample and 0.13% since, which may be zero. The gain went to everyone who simply kept their shares. Prices don't show who the sellers were, and the
authors can't tell us either: to them the drift "is a puzzle" (p. 25).

They go through the usual explanations (pp. 19–23), and each has a problem. If this were a reward for risk, you'd expect wild hours before the news,
but prices move less then and people trade less. Good surprises would have had to come at every meeting, with an interest rate at least 0.12
percentage points below what investors expected, and futures show about 0.01. If decisions had leaked, the gain before the announcement should predict
the reaction to it, and it doesn't. The last candidate is a variant of a model by [Duffie (2010)](https://doi.org/10.1111/j.1540-6261.2010.01569.x),
in which some investors step aside before the date and the rest want to be paid for holding all the shares. There the authors miss a motive: "it is
not immediately clear why it would be optimal for the inattentive investors to sell out of their positions" (p. 20).

A dislike of surprises could be that motive: sell first, and pay for calm. This is a hypothesis, and the literature is split on it. Hu, Pan, Wang and
Zhu ([2022](https://doi.org/10.1016/j.jfineco.2021.09.015)) see the same rise ahead of other big news, where Lucca and Moench saw none, and link it to
uncertainty that builds up and then fades before the news. Guo, Hung and Kontonikas ([2020](https://repository.essex.ac.uk/26788/1/untitled.pdf))
point the other way, with a drift that appears only when investors are optimistic. Our own test, whether the gain is larger when the VIX is high,
gives t = 1.2 in the sample and 1.6 later, and neither is clear.

We also don't know why the gain fell. The fall from 0.36% to 0.13% may itself be luck (one-sided p = 0.12), and earlier years hint that the sample was
a lucky stretch. From 1980 to 1993, before the Fed began to announce its decisions, the last day of a meeting brought 0.20% (t = 2.6), closer to the
later number. That's a hint and no proof.

The authors had another suspicion. At meetings with a press conference they later saw the gain begin [some hours
earlier](https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence/), from the open of the day
before, and suspected that some traders buy ahead of the others. Their paper has been public since September 2011. We can't see this in daily prices
over all later meetings, where the day before brought 0.04% (t = 0.4) after 0.17% in the sample. Kurov, Wolfe and Gilbert
([2021](https://doi.org/10.1016/j.frl.2020.101781)) find hardly any drift in the calmer markets of 2016 to 2019, and put that down to lower
uncertainty rather than to readers of the paper.

The Fed changed its routine too. [Press conferences](https://www.federalreserve.gov/newsevents/pressreleases/monetary20110324a.htm) came to every
other meeting in April 2011 and to [every single one](https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20180613.pdf) in January 2019, and
since March 2013 the statement has always been published [at 2 pm](https://www.federalreserve.gov/newsevents/pressreleases/monetary20130313a.htm).
None of all this is shown to be the cause, and we have no way to tell these changes apart. The least likely cause is trading costs, with eight trades
a year.

## What Lean proves

A calendar can only win if risk and reward fall on different days. How far apart they must be is the first theorem in
[`PreFomcDrift.lean`](PreFomcDrift.lean), and it covers any number of days and any distribution with a variance. It assumes that the market earns
something in total and that returns of different days are uncorrelated, which we did not test. Holding only the chosen days then gives a better Sharpe
ratio than holding always if, and only if, these days have a larger share of the premium than the square root of their share of the variance. That is
a lot to ask. If all days are equally risky, each of eight days in 252 has to pay more than 6.6 times as much as another day (in general 1 + √(n/k)
times, for k days out of n).

<!-- table shares: Days, Meetings, Premium on meeting days %, Variance on them %, Share needed %, Capacity absent % -->
| Days | Meetings | Premium on meeting days % | Variance on them % | Share needed % | Capacity absent % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1980 to 1993 | 114 | 20.6 | 3.12 | 17.7 | 87.6 |
| The paper's sample | 132 | 41.0 | 2.62 | 16.2 | 96.1 |
| After the sample | 124 | 8.13 | 3.71 | 19.3 | 56.4 |
| After publication | 93 | 5.77 | 3.06 | 17.5 | 48.4 |
<!-- /table -->

In the sample the meeting days passed this test. They needed 16% of the premium and had 41%, counted in simple returns and not in logarithms. Since
then they have needed 19% and had 8%.

[`PreFomcDriftOutcome.lean`](PreFomcDriftOutcome.lean) turns the condition into a bar for a single meeting, for any cost. The bar rises with what all
other days pay, and those went from 0.017% on average in the sample to 0.048% later. With our averages the bar was 0.10% a meeting in the sample and
0.35% afterwards, before costs, while the gain went from 0.36% to 0.13%. One change alone would have left the calendar just ahead, but both together
put it far behind. So before you follow a calendar, look at what the market earns on the days when it keeps you out. This takes our averages as the
true ones, which they need not be: the interval of the later gain reaches 0.37% and still contains the bar of 0.35%.

There is a gentler way to use such days, which is to hold stocks always and a little more on the chosen ones. Then the days' share of the premium
after costs only has to exceed their share of the variance itself, without the square root, and that is a much lower bar. After the sample the
meetings would have passed it before costs (8.1% of the premium for 3.7% of the variance), but not after them.

The first file also asks what a pure reward for risk would look like. There is exactly one case in which no timetable fixed in advance beats holding
always: the market earns no less than bills, and each day pays in proportion to the risk that it adds. Correlated days are allowed here. So if the
premium only paid for variance, the Fed calendar could not win. A reward for some other danger, say a rare shock that never came, lies outside the
theorem.

Finally, how many investors would have to step aside? If everyone weighs expected gain against variance, and the high premium comes only from those
who leave, the answer is 96% of the market's capacity to bear risk in the sample, which is hard to believe, and 56% later. The authors' objection is
proved as well: by this yardstick an investor who leaves does worse than if they had stayed.

## Deviations and limits

- Known before the design: no later number, but we had read the literature above, which says that the drift has shrunk and moved to meetings with a
  press conference.
- Our window isn't the paper's. From close to close it takes in the reaction to the announcement and, in later years, most of the press conference.
  Where there is a press conference, the row without the minutes around the announcement leaves out everything until one hour after its start.
- Because good and bad meetings come in runs, a standard error taken over all days would give too many false alarms when we compare meetings with
  other days. So the meetings get an error of their own. Our [test](../../tests/papers/test_pre_fomc_drift.py) on simulated data accepts false alarms
  in at most 10% of the cases.
- Meeting dates come from the [San Francisco
  Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) since 1994 and from the [Federal
  Reserve](https://www.federalreserve.gov/monetarypolicy/fomc_historical_year.htm) before. Like the authors, we drop 18 December 1990 and 26 March
  1996, when policy news came out at another hour, and the meetings from February to August 1994, when the hour still changed. That gives 114 meetings
  from 1980 to 1993, where the paper has 113 (Table 4). The meeting of 18 March 2020 was cancelled and does not count.
