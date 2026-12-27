# Does publication destroy a signal?

McLean and Pontiff (2016), [Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365), *Journal of Finance*
71(1), 5–32. The portfolios are built by Chen and Zimmermann, who publish their [code](https://github.com/OpenSourceAP/CrossSection) (GPL-2.0) and
[data](https://www.openassetpricing.com/) (CC BY 4.0).

> **Summary.** After its paper appears, the average stock signal earns less than half of what it earned in the original sample, but it doesn't go to
> zero. McLean and Pontiff found a fall of 58%, and with 212 signals from 141 papers we get 49% for their years and 59% for the twelve years after
> them (2014–2025). Readers of the papers may matter less than the authors conclude, because in our data most of the loss comes before publication.
> The average signal still makes 0.31% a month before costs, down from 0.69% in the sample. Two thirds of what is left comes from the stocks sold
> short, so the losers are mostly people who hold overpriced shares that are hard to sell short. Much of it can't be traded: weighting stocks by size
> cuts the later return of 151 reproduced signals from 0.39% to 0.19%, and where costs can be estimated almost nothing remains. One by one, about two
> thirds of the 152 reproduced signals can't be judged yet.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **holds** | **not a strategy** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1926-01 to 2013-12 | 1926-01 to 2013-12 | 2014-01 to 2025-12 | 2014-01 to 2016-02 | 2016-03 to 2025-12 |
| **Fall of the average signal after publication**, % of its in-sample return | 57.9 (3.7)\* | 48.5 (4.6)\* | 59.2 (4.0)\* | 42.2 (1.9) | 62.6 (3.7)\* |
| Fall between the end of the sample and publication, % of its in-sample return | 25.8 (1.9) | 33.6 (3.1)\* | 51.7 (1.0) | 31.4 (0.5) |  |
| Extra fall that comes with publication, % of its in-sample return | 32.1 (2.3)\* | 14.9 (1.4) | 7.56 (0.2) | 10.8 (0.2) |  |
| Fall after publication, against signals not yet published in the same month, % of its in-sample return (data 1926-01 to 2013-12) | 53.3 (2.5)\* | 38.3 (2.5)\* |  |  |  |
| Average return after publication, % per month | 0.26 | 0.33 (7.1)\* | 0.28 (3.2)\* | 0.40 (2.8) | 0.25 (2.5)\* |
| Part earned on the short side after publication, % per month |  | 0.18 (2.4)\* | 0.22 (2.2) | 0.46 (2.4) | 0.17 (1.3) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **122%** of the effect is left (95% interval 56% to 245%). The drop is −10.7 (t = −0.59, p = 0.72).
- The estimate did not fall, so there is no half-life (95% interval: 6.38 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 87%. Had half of it gone, that would have shown as a drop with probability 37%. The smallest effect found with a probability of 80% is 44.0.

![Fall of the average signal after publication over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. The design was public in commit [`1c58de8`](https://github.com/SamoraDC/AlphaOnTrial/blob/1c58de8d1a/papers/publication-decay/study.toml) before the later data were opened on 2026-12-24. It was corrected after that, so it is no longer blind; the design used here is that of commit [`eed3cb9`](https://github.com/SamoraDC/AlphaOnTrial/blob/eed3cb971a/papers/publication-decay/study.toml) (opening 3, 2026-12-24). The deviations below say what changed. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

The effect here is itself a fall, so the 122% above means that the fall became larger. All 212 signals, one by one: [SIGNALS.md](SIGNALS.md).

## The claim

A stock signal is a rule that sorts stocks, buys one end of the ranking and sells the other. McLean and Pontiff ask what happens to such a rule once
its paper is out. They follow 97 of them through three stages: the years used by the original paper, the years between that sample and the
publication, and the years after publication. On average the return is 26% lower in the second stage and 58% lower in the third. The authors read the
first fall as the most that luck can explain, and the extra 32 points as the effect of investors who read the paper.

## Reproduction

The pattern is there with more than twice as many signals. In the same years, up to 2013, the average return falls by 34% before publication and by
49% after it. One conclusion comes out weaker, though. The extra fall that comes with publication itself is 15 points instead of 32, which isn't
clearly different from zero (t = 1.4). In our set most of the loss happens before the paper is in print.

The signals themselves are close to the originals. For the 73 signals whose paper prints a plain long-short return, our median is 93% of it. By the
textbook t-value, 186 of the 212 reach 1.96 in their own sample. We use a stricter standard error, which allows for months that depend on each other
and for short samples, and by that measure 152 are clearly above zero. The averages below use all signals. The count of signals that are still clear
and the section on trading use only these 152.

## After the sample

The new years give almost exactly the paper's number: from 2014 to 2025 the average published signal earned 59% less than in its own sample. But it
did not go to zero. Over all years after publication it still earns 0.31% a month (t = 5.2).

<!-- table groups: Signals, Number, In sample %, Until publication %, After publication %, After publication t, Left % -->
| Signals | Number | In sample % | Until publication % | After publication % | After publication t | Left % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 209 | 0.69 | 0.43 | 0.31 | 5.15 | 44.8 |
| Data: 13F | 6 | 1.00 | 0.22 | 1.21 | 3.58 | 121 |
| Data: Accounting | 99 | 0.58 | 0.46 | 0.28 | 4.11 | 47.6 |
| Data: Analyst | 18 | 0.70 | 0.58 | 0.26 | 1.99 | 37.6 |
| Data: Event | 8 | 0.67 | 0.28 | 0.50 | 5.79 | 74.5 |
| Data: Options | 9 | 0.94 | 0.43 | 0.33 | 6.04 | 35.8 |
| Data: Other | 11 | 0.38 | −0.039 | −0.027 | −0.42 | −7.08 |
| Data: Price | 45 | 0.91 | 0.51 | 0.34 | 3.75 | 37.5 |
| Data: Trading | 13 | 0.70 | 0.31 | 0.24 | 1.27 | 34.3 |
| Weights: equal | 184 | 0.70 | 0.42 | 0.32 | 4.79 | 46.1 |
| Weights: value | 25 | 0.64 | 0.49 | 0.22 | 2.54 | 34.3 |
| In-sample t below 2 | 27 | 0.30 | 0.13 | 0.12 | 2.33 | 40.7 |
| In-sample t 2 to 4 | 105 | 0.60 | 0.34 | 0.30 | 5.24 | 49.6 |
| In-sample t 4 or more | 77 | 0.96 | 0.65 | 0.39 | 4.33 | 41.1 |
| Published to 1999 | 48 | 0.67 | 0.34 | 0.38 | 4.89 | 56.5 |
| Published 2000 to 2005 | 52 | 0.67 | 0.62 | 0.30 | 4.61 | 45.1 |
| Published from 2006 | 109 | 0.71 | 0.38 | 0.28 | 4.27 | 39.8 |
<!-- /table -->

*Percent per month before costs; "Left" compares the years after publication with the sample.*

As groups, signals built on past prices, on option prices or on analysts' numbers kept a little more than a third of their return. One signal at a
time, the rule that we use in every study can say much less:

<!-- table verdicts -->
| Verdict | Signals |
| --- | ---: |
| inconclusive | 98 |
| nothing to follow | 60 |
| still positive | 20 |
| decayed | 17 |
| mostly gone | 10 |
| holds | 6 |
| too few data | 1 |
<!-- /table -->

*"Nothing to follow": not clearly above zero in the paper's own years.*

So 43 signals are still clearly above zero, and 17 of them are clearly smaller than before. Another 10 have clearly lost more than half and may be
gone. For 98, about two in three, the later years can't tell a living signal from a dead one. With so many tests about 4 of the 43 would be there by
luck alone, and 24 pass at a false discovery rate of 5%, which is a stricter test. Among the survivors are share issuance, external financing, short
interest and the reaction to earnings.

The first two versions of this page were too optimistic here. Reviews by other AI agents showed that the first standard error was too small in short
periods, and that the regressions gave a short period the certainty of the long one before it. Both were corrected in the shared code when we already
knew the results, and the new code was run on the later data. The estimates themselves did not move, but the number of signals clearly above zero fell
from 64 to 43.

Publication is not all that matters. In the same calendar years, signals that were still waiting for it also lost part of their return:

<!-- table calendar: Years, Signals until publication, Left until publication %, Signals after publication, Left after publication % -->
| Years | Signals until publication | Left until publication % | Signals after publication | Left after publication % |
| --- | ---: | ---: | ---: | ---: |
| 1976–1980 | 4 |  | 4 |  |
| 1981–1985 | 8 |  | 9 |  |
| 1986–1990 | 14 | 61.4 | 13 | −26.0 |
| 1991–1995 | 35 | 33.8 | 24 | 113 |
| 1996–2000 | 54 | 107 | 48 | 71.9 |
| 2001–2005 | 111 | 69.4 | 84 | 83.7 |
| 2006–2010 | 90 | 44.1 | 165 | 26.9 |
| 2011–2015 | 40 | 54.6 | 202 | 47.2 |
| 2016–2020 | 4 |  | 207 | 13.3 |
| 2021–2025 | 0 |  | 207 | 64.6 |
<!-- /table -->

*Return as a percentage of the same signals' in-sample average. Blank when fewer than 10 signals were at that stage.*

So the calendar counts too, that is, whatever changed for all signals at the same time. Prices in cents (2001), automatic quotes and cheaper trading
made these strategies easier to run whether published or not, as Chordia, Subrahmanyam and Tong
([2014](https://doi.org/10.1016/j.jacceco.2014.06.001)) document. Compare signals only inside the same month and a fall of 38% is left (t = 2.5). The
bad years 2016 to 2020 and the recovery after 2021 also show that decay is not a smooth line towards zero.

## Can it be traded?

Much of it can't. Most papers weight all stocks equally, so tiny companies count as much as large ones. Weighted by company size, the average of these
signals earns 0.19% a month after its sample instead of 0.39%, and 21 of 151 are clearly above zero instead of 43. For 85 signals there is an estimate
of the cost of trading. Their average falls from 0.37% to 0.06% a month, and 7 stay clearly above zero. The cost estimates stop in 2017, so we use the
average of their last five years for all later months, and fees for borrowing the shares sold short are not included.

## Who pays

Two thirds of what is left comes from the short side of the trade. We see this if we split each long-short return at the average stock of the same
sort:

<!-- table sides -->
| Months | Long minus short % | t | Long side % | Long side t | Short side % | Short side t | Share of the short side % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| In sample | 0.69 | 13.7 | 0.30 | 11.5 | 0.39 | 9.63 | 56.3 |
| Until publication | 0.43 | 6.60 | 0.18 | 4.56 | 0.25 | 4.61 | 58.9 |
| After publication | 0.31 | 5.18 | 0.10 | 2.05 | 0.21 | 3.23 | 67.4 |
<!-- /table -->

Investors who held the stocks on the short side of an average signal lost 0.39% a month against comparable stocks in the original samples and 0.21%
after publication. Those who did not own the stocks on the long side missed 0.30%, later 0.10%. The long side was corrected more than the short side,
though not by a clear margin. So today's losers are mostly people who hold stocks that are too expensive.

Such stocks tend to be small, volatile and popular with individual investors. Their owners do not usually compare them with a factor model, and a
pessimist has to borrow the share before selling it. Miller ([1977](https://doi.org/10.1111/j.1540-6261.1977.tb03317.x)) showed that prices then
reflect the optimists. Our split agrees with this explanation but does not prove it.

McLean and Pontiff tell a similar story: some investors misprice stocks, and others can't fully correct them. Publication brings in traders who can,
since "investors learn about mispricing from academic publications" (abstract). They find more trading and more short selling in the stocks of a
signal after it is published, and less decay where trading is expensive (Tables V and VI).

## What Lean proves

A signal can fade after its sample without a single trader touching it. Suppose that its measured return is a true effect plus luck, that the two are
independent, and that it is published when the sum exceeds a bar. Later data then show less on average if, and only if, luck decides for some of the
signals. [`PublicationDecay.lean`](PublicationDecay.lean) proves this. The fall before publication is at least as large as the luck, unless something
else raised the return. The extra fall is the work of readers only if the calendar had taken just as much before publication, which the table of
calendar years makes doubtful. Comparing with signals still in their samples, inside the same month, removes what the calendar did to both groups
alike, but the fall of 38% still contains the luck.

The fall may also stop above zero, because traders have costs. Equal traders who compete for a return that was worth its cost push it down to this
cost and never below it ([`PublicationDecayOutcome.lean`](PublicationDecayOutcome.lean)). If the 0.31% a month is what such a competition has left,
which we can't test, then trading costs these traders no more than that. The short side keeps 54% of its in-sample return and the long side 33%
([table](results/sides.csv)). In this model it means that trading takes a larger part of the return on the short side, or that fewer traders compete
there. But the gap between the two is within its error and may be chance.

## Deviations and limits

- Known before the design: the paper's own results, which end in 2013, and which signals looked strong later. On the same day an AI agent surveying
  data sources had computed later averages for these signals, and its summary, which the author of this design read, named seven that looked strong
  since 2015 (SmileSlope, EarningsStreak, XFIN, ShareIss1Y, ShareIss5Y, roaq and GP). The design makes no choice that depends on a signal.
- The signals themselves are a selection. Papers that found nothing were not published and are not here.
- Our standard errors cluster by month and allow for autocorrelation. The paper uses feasible GLS, another method for the same problem. Ours were
  corrected after the results were known (see *After the sample*).
- We use 212 signals instead of 97, each built as in its own paper and not always in quintiles. Dates are by calendar year, so the months between
  publication and the end of that year count as "until publication".
- Some signals stop early: seven built on option prices in January 2023, five others (Activism1, Activism2, Governance, PatentsRD,
  ProbInformedTrading) between 2007 and 2013.
