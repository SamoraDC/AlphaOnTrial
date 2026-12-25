# Do stocks earn their month in four days?

Lakonishok and Smidt (1988), [Are Seasonal Anomalies Real? A Ninety-Year Perspective](https://doi.org/10.1093/rfs/1.4.403), *The Review of Financial
Studies* 1(4), 403–425. **We could read only the abstract**: no legal open copy exists. The numbers come from two theses that quote the article's table,
[Pham (2005)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10272/etd2038.pdf) and
[Ramsundhar (2008)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/655/GAWM%202008%2C%20Ramsundhar%2C%20S..pdf). No code was found.

> **Summary.** From 1897 to 1986 almost all of the gain of the Dow Jones index came in four days a month: the last trading day and the first three
> of the next month. We confirm it: these days earned 0.41% a month more than four ordinary days. After the sample 0.19% was left, less than half by
> the best estimate, and since publication 0.14%, which may already be luck. The rest of the month, which hardly earned anything before, now earns
> 0.47%: whoever holds stocks only on these four days gives up half of what stocks pay, and a profit after costs is not shown. The payers are
> probably funds that have to sell before the month ends to have cash; this comes from another study, not from our data.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **decayed** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1897-01 to 1986-06 | 1897-01 to 1986-06 | 1885-03 to 1896-12 | 1986-07 to 2026-11 | 1986-07 to 1988-10 | 1988-11 to 2026-11 |
| **The four days minus four average days, Dow**, % per month | 0.41 | 0.41 (7.9)\* | 0.10 (0.9) | 0.19 (2.2)\* | 1.06 (5.3)\* | 0.14 (1.6) |
| Loss on all other days of the month, Dow, % per month | 0.12 | −0.022 (−0.1) | 0.055 (0.2) | −0.47 (−2.8)\* | 0.44 (0.6) | −0.52 (−3.0)\* |
| Loss on the ninth to the fifth trading day before the end of the month, Dow, % per month | 0.16 | 0.14 (2.0) | 0.036 (0.2) | 0.12 (1.1) | −0.60 (−1.8) | 0.16 (1.6) |
| The four days minus four average days, without the turn of the year, Dow, % per month |  | 0.39 (6.7)\* | 0.11 (0.9) | 0.16 (1.8) | 0.92 (2.9) | 0.12 (1.3) |
| The four days minus four average days, whole market with dividends, % per month (data 1926-08 to 2026-10) |  | 0.49 (8.8)\* |  | 0.24 (2.6)\* | 1.11 (7.6)\* | 0.18 (2.1)\* |
| … the same after trading costs |  | 0.39 (7.0)\* |  | 0.14 (1.5) | 1.01 (6.9)\* | 0.082 (0.9) |
| The four days minus four average days, smallest tenth of companies, % per month (data 1926-08 to 2026-10) |  | 0.75 (5.7)\* |  | 0.33 (2.9)\* | 1.14 (5.1)\* | 0.28 (2.4)\* |

\* the 95% interval excludes “no effect”.

- Left after the sample: **46%** of the effect in the sample (95% interval 3% to 96%). The drop is 0.22 (t = 2.18, p = 0.017).
- Half-life, if it decayed exponentially from the end of the sample: 15.6 years (95% interval 0.88 to 367).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect found with 80% is 0.25. The loss of half of it would show as a drop with probability 64%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 1991-06, from 0.44 to 0.090, p = 0.012 (searched from 1903-07 to 2020-06).

![The four days minus four average days, Dow over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`, for the whole market from 1987 on: the four days against all other days, and the averages of the four days and of the month; also the rule with the fund SPY from 1993 on: *The four days minus four average days, Dow; Loss on all other days of the month, Dow; The four days minus four average days, whole market with dividends*. The design was public in commit `c1fb0bf` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Almost all of the gain of stocks came around the turn of the month. From 1897 to June 1986 the Dow Jones index rose 0.473% on average over the last
trading day of a month and the first three of the next (pp. 418–419). An average period of four days brought 0.061%, and the whole month 0.349%. So
the other days lost money.

The title asks a second question, for whoever tries enough calendars finds one that worked. The authors answered with ninety years of prices, where
[Ariel (1987)](https://doi.org/10.1016/0304-405X(87)90066-3) had used nineteen, and found "persistently anomalous returns"
([abstract](https://academicnewsletter.sufe.edu.cn/info/355994), p. 403). Ariel's years are among the ninety, so only part of them is new.

## Reproduction

The four days are reproduced; the loss on the other days is not. In the sample the four days earned 0.41% more than four average days of the same
month, as in the paper, and 0.50% in all.

**Whether the rest of the month lost money depends on how one counts.** In plain percentages the other days gained 0.022% a month; in logarithms,
which count swings as losses, they lost 0.088% ([sums](results/sums.csv)). The paper may have used logarithms; the theses do not say. A holder earns
plain percentages. The paper has 1,052 months, we have 1,070.

The ninth to the fifth day before the end of a month lost 0.14% together, against 0.16% in the paper (t = 2.0). Without the turn of the year 0.39% is
left. For all US stocks with dividends, from August 1926, the four days were 0.49% ahead.

Among 16 windows of four days in a row, the paper's was the best in the sample ([windows](results/windows.csv)). Such a choice flatters, but not up to
t = 7.9.

## After the sample

**The best estimate is that a little less than half is left, and the four days no longer carry the month.** They earned 0.19% more than four average
days (t = 2.2), less than before (p = 0.017). *Decayed* says no more than this: above zero, and smaller than in the sample. What is left may be
anything from 3% to 96%.

**The split at publication says little.** The 1.06% before it comes from only 28 months. The 457 months since show 0.14%, which may be chance (t =
1.6); the whole market with dividends shows 0.18% (t = 2.1). In the figure the effect was already weak in the last ten years of the sample, strong
again in the next ten, and near zero from about 2006 on. The most likely break is in 1991 for the Dow, in 2002 for the whole market.

**The rest of the month now pays.** The other days earned 0.47% a month (t = 2.8), after 0.022% in the sample; the difference is less certain (t =
1.9). The answer to our title is now no: the four days bring 0.34 of the 0.81% that the Dow gains in a month. So the main measure fell for two
reasons: the four days earn less, and the average day earns more. Neither change is certain by itself.

**Inside the month the gain now begins earlier.** We saw this after the opening: a description, not a test.

<!-- table days: Trading day, Paper %, Ours %, After the sample % -->
| Trading day | Paper % | Ours % | After the sample % |
| --- | ---: | ---: | ---: |
| -9 to -5 | −0.032 | −0.028 | −0.024 |
| -4 | 0.0020 | 0.026 | 0.13 |
| -3 | −0.023 | −0.020 | 0.058 |
| -2 | 0.061 | 0.068 | 0.12 |
| -1 | 0.12 | 0.12 | −0.044 |
| 1 | 0.084 | 0.089 | 0.20 |
| 2 | 0.13 | 0.14 | 0.10 |
| 3 | 0.14 | 0.14 | 0.079 |
| 4 | 0.016 | 0.040 | −0.013 |
| 5 to 9 | −0.0010 | 0.0036 | 0.014 |
<!-- /table -->

*Average change of the Dow per day, without dividends. −1 is the last trading day of a month, 1 the first of the next. "Ours" is the sample, 1897 to
June 1986.*

The last day, once one of the best, now loses 0.04%, which cannot be told from zero. (With all US stocks and dividends it still gained a little, in a
check that is not among the saved results.) The three days before it gain 0.30% together, more than half of what all other days bring. The seven days
from −4 to 3 rose 0.57% a month in the sample and 0.64% since. Every size of company kept something: 0.33% for the smallest tenth, 0.19% for the
largest ([sizes](results/sizes.csv), t from 2.1 to 3.1).

## Can it be traded?

**A profit is not shown, and whoever left the market for the rest of the month gave up half of what it paid.**

<!-- table strategies: Window, Strategy, Above bills % per year, Volatility % per year, Sharpe ratio, Worst month % -->
| Window | Strategy | Above bills % per year | Volatility % per year | Sharpe ratio | Worst month % |
| --- | --- | ---: | ---: | ---: | ---: |
| Sample | Always in the market | 7.47 | 19.7 | 0.38 | −31.7 |
| Sample | Four days, bills otherwise | 7.17 | 7.01 | 1.02 | −8.13 |
| Sample | The same after costs | 5.97 | 7.01 | 0.85 | −8.23 |
| Sample | Other days, bills otherwise | 0.30 | 17.8 | 0.017 | −26.9 |
| After the sample | Always in the market | 9.14 | 15.3 | 0.60 | −26.7 |
| After the sample | Four days, bills otherwise | 4.56 | 7.33 | 0.62 | −7.73 |
| After the sample | The same after costs | 3.36 | 7.33 | 0.46 | −7.83 |
| After the sample | Other days, bills otherwise | 4.58 | 14.4 | 0.32 | −28.7 |
<!-- /table -->

*The whole US market with dividends. Sample: August 1926 to June 1986; after it: to October 2026. Months added up, not compounded.*

In the sample the four days earned almost as much as the whole month with about a third of the swings. Since then they earned 4.56 of 9.14% a year
above bills with about half of the swings. Per unit of risk (Sharpe ratio) that is a tie before costs, and 0.46 against 0.60 after them, which may be
chance (t = −0.6).

**The verdict depends on the cost.** We charge 0.10% for the one round trip a month. Against four average days 0.14% a month is then left (t = 1.5).
Before costs the interval starts at 0.05%, so only a round trip below that would turn the answer into *yes*. The CME Group, which sells the futures,
counted [0.029% for them and 0.065% or more for funds](https://thehedgefundjournal.com/the-big-picture-d1/) in 2015, not for all forty years. And
since the publication the interval starts just above zero before any cost. It is also a gain over four average days, not over staying invested. For
most of the sample 0.10% is far too low. Nothing is borrowed or sold short: what is missing is the size of the effect.

## Who pays

**In the authors' view.** Not read. A [third thesis](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/8197/etd3080.pdf) (Choi and Kong, 2007)
reports that they suspected buying by pension funds at the end of the month: weak evidence.

**In the data.** Prices show when somebody pays, not who. They would fit people who need cash at the end of the month: weak days until the fifth from
the end, then mostly a rise. The weak days alone are not clear (0.12% a month, t = 1.1).

**Why they accept it.** Etula, Rinne, Suominen and Vaittinen ([2020](https://doi.org/10.1093/rfs/hhz054), [open
copy](https://acris.aalto.fi/ws/portalfiles/portal/40965155/hhz054.pdf)) looked at the trades of hundreds of institutions from 1999 to 2013. Pensions
and dividends are due at the turn of the month, so funds sell before and buy after it. The authors put the cost at 30.6 billion dollars a year, scaled
up from a tenth of the trades, "eventually borne by the clients of the institutions" (p. 81). A manager who sold a week earlier would do better on
average, but look bad whenever the market then rose. *This is evidence from another study,* and disputed: McConnell and Xu
([2008](https://doi.org/10.2469/faj.v64.n2.11), [abstract](https://ideas.repec.org/a/taf/ufajxx/v64y2008i2p49-64.html)) found that buying at the end
of the month, measured by trading volume or by the money flowing into stock funds, does not cause the pattern.

**What changed.** Our costs are not the reason, for the fall is there before them. Luck in the sample may be a part, but hardly all of it (t = 7.9
there, p = 0.017 for the fall). Less risk is not visible: the four days swing as much as before (7.33 after 7.01% a year). Traders who learned of the
pattern and payers who changed their days are both possible; our numbers cannot tell them apart. Two hypotheses for the gain on earlier days:

- **Others come first.** Who gets money on the last day can buy three days earlier, and some futures funds hold more stock from then on (the 2020
  study, pp. 83 and 93). They take part of the rise first.
- **Settlement became faster.** A sale used to bring cash after five business days, then after [three from June
  1995](https://www.govinfo.gov/content/pkg/FR-1995-05-17/html/95-12007.htm), [two from September
  2017](https://www.govinfo.gov/content/pkg/FR-2017-03-29/html/2017-06037.htm) and [one from May
  2024](https://www.govinfo.gov/content/pkg/FR-2023-03-06/html/2023-03566.htm). With three days, whoever needs cash on the morning of the last day
  must sell by the fifth last. The three days after that are those that gain now. In Europe the recovery changed when settlement did, in 2014 (pp.
  89–90). But each step should push the gain *towards* the end of the month. Our table mixes all these rules and tests nothing.

Neither explains all of what the rest of the month gained. That is 0.45%, and the four days lost 0.15%. The difference is a month that rose more,
whoever trades when.

## What Lean proves

[`TurnOfTheMonth.lean`](TurnOfTheMonth.lean): **a rule that was searched for disappoints.** Take any number of calendar rules and pick the one that
was best in old data. On average it earns no more in new data than it showed in the old, and less if no rule was sure to win
(`chosen_rule_disappoints`). This assumes that the true averages stay the same and that the new data do not depend on the old. *For a trader:* a
weaker result later does not prove that others trade the rule away.

**Who pays.** People who must sell before a date and buy back after it push the price up on some days and down on others. The others lose exactly when
this pressure is larger than the rise of value on them (`rest_loses_iff`). Such people never gain from their timing, and lose as soon as they move the
price (`payers_lose`). Doubtful is that they hold the same again after each month: savings grow.

**What went wrong.** [`TurnOfTheMonthOutcome.lean`](TurnOfTheMonthOutcome.lean) has these laws, the first two for any distribution of returns, all for
any choice of days:

- A rule that holds only some days beats holding always exactly when it keeps **a larger share of the premium than of the swings** (`rule_wins_iff`).
  If all days are alike and unrelated, 4 of 21 days carry 44% of the swings (`days_alike`). Since the sample the rule keeps 48% of the swings and,
  after costs, 37% of the premium.
- Before costs, some money on the other days helps exactly when they earn more than their covariance with the four days (how far the two move
  together) is worth (`other_days_worth_holding_iff`). In the sample they did not; now they do. So leaving the market completely is no longer best.
- The other days get back exactly the pressure that leaves the four days, whether it moved or became smaller (`what_moved`). If value rises evenly
  over the month, our main measure is this pressure (`excess_is_pressure`). It fell by 0.22%, about half of the 0.45% that the other days gained. The
  rest is a market that rose more. That value rises evenly is an assumption.

The last theorem puts our numbers on the two sides as if they were the true averages. The data do not show that: the gap of the Sharpe ratios may be
chance, and how much more the other days earn is uncertain. Nor does Lean show that payers move the market.

## Deviations and limits

- **The article was not read.** Its numbers are second-hand and have no t-statistics. "Four days minus four average days" and the loss of the other
  days are our subtractions.
- **Later results were known before this design.** The [old project](https://github.com/SamoraDC/RustAlgorithmTrading/blob/42706b2/legacy/config/research/protocol.toml) (commit `875fbf2`) tested the four
  days against the others for the US market from 1987 on, and the rule with the fund SPY from 1993 on, which it did not approve.
- **So was the literature.** McConnell and Xu, a thesis and an [earlier version](https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf) of the
  2020 study report the pattern in later years. A study of the Dow finds that [all calendar effects disappeared since the
  1980s](https://ideas.repec.org/p/pre/wpaper/201902.html).
- **What could overturn the result:** a cheaper round trip; the seven days on unseen data; daily trades of funds.
- **The index.** [MeasuringWorth](https://www.measuringworth.com/datasets/DJA/) links two averages in December 1914. The closures of 1914 and 1933
  count as one day each.
