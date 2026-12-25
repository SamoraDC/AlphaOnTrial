# Do stocks earn their month in four days?

Lakonishok and Smidt (1988), [Are Seasonal Anomalies Real? A Ninety-Year Perspective](https://doi.org/10.1093/rfs/1.4.403), *The Review of Financial
Studies* 1(4), 403–425. **We could read only the abstract**: no legal open copy exists. The numbers come from two theses that quote the article's table,
[Pham (2005)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10272/etd2038.pdf) and
[Ramsundhar (2008)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/655/GAWM%202008%2C%20Ramsundhar%2C%20S..pdf);
they agree wherever both quote a number. We found no code of the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1897-01 to 1986-06 | 1897-01 to 1986-06 |
| **The four days minus four average days, Dow**, % per month | 0.41 | 0.41 (7.9)\* |
| Loss on all other days of the month, Dow, % per month | 0.12 | −0.022 (−0.1) |
| Loss on the ninth to the fifth trading day before the end of the month, Dow, % per month | 0.16 | 0.14 (2.0) |
| The four days minus four average days, without the turn of the year, Dow, % per month |  | 0.39 (6.7)\* |
| The four days minus four average days, whole market with dividends, % per month (data 1926-08 to 1986-06) |  | 0.49 (8.8)\* |
| … the same after trading costs |  | 0.39 (7.0)\* |
| The four days minus four average days, smallest tenth of companies, % per month (data 1926-08 to 1986-06) |  | 0.75 (5.7)\* |

\* the 95% interval excludes “no effect”.

![The four days minus four average days, Dow over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`, for the whole market from 1987 on: the four days against all other days, and the averages of the four days and of the month; also the rule with the fund SPY from 1993 on: *The four days minus four average days, Dow; Loss on all other days of the month, Dow; The four days minus four average days, whole market with dividends*. The later data are still sealed.
<!-- /results -->

## The claim

Almost all of the gain of stocks came around the turn of the month. From 1897 to June 1986 the Dow Jones Industrial Average rose 0.473% on average
over the last trading day of a month and the first three of the next (pp. 418–419). An average period of four days brought 0.061%, and the whole month
0.349%. So the other days lost money.

The title asks a second question. Whoever tries enough calendars finds one that worked. The authors answered with ninety years of prices, where
[Ariel (1987)](https://doi.org/10.1016/0304-405X(87)90066-3) had used nineteen. Their [abstract](https://academicnewsletter.sufe.edu.cn/info/355994)
says yes: "evidence of persistently anomalous returns around the turn of the week, around the turn of the month, around the turn of the year" (p. 403).
But the ninety years contain Ariel's nineteen, so only part of them is new.

## Reproduction

The four days are reproduced; the loss on the other days is not. The four days earned 0.41% more than four average days of the same month, as in the
paper, and 0.50% in all.

<!-- table sums -->
| Measure | Window | Months | Four days % | Other days % | Whole month % | Four average days % |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Paper | Sample | 1052 | 0.47 | −0.12 | 0.35 | 0.061 |
| Plain changes | Sample | 1070 | 0.50 | 0.022 | 0.52 | 0.088 |
| Changes of the logarithm | Sample | 1070 | 0.48 | −0.088 | 0.39 | 0.066 |
<!-- /table -->

*The Dow without dividends, January 1897 to June 1986.*

**Whether the rest of the month lost money depends on how one counts.** In plain percentages the other days brought 0.022% a month: nothing, but not a
loss. In logarithms, which count swings as losses, they lost 0.088%. The paper's numbers lie closer to these, here and in most places of its table
([days](results/days.csv)); the theses do not say what it used. We keep plain percentages because they are what a holder earns. The paper has 1,052
months where we have 1,070; we do not know which are missing.

The ninth to the fifth day before the end of a month lost 0.14% together, against 0.16% in the paper (t = 2.0). Without the turn of the year 0.39% is
left. For all US stocks with dividends, from August 1926, the four days are 0.49% ahead: 0.75% for the smallest tenth of companies and 0.47% for the
largest ([sizes](results/sizes.csv)).

Among 16 windows of four days in a row, the paper's is the best, with 0.41%; the next best start one and two days later and share days with it
([windows](results/windows.csv)). A window picked by looking would also be the best.

## After the sample

TODO after opening

## Can it be traded?

In the sample it looked strong. The US market on the four days, with bills otherwise, earned almost as much as the whole month, with about a third of the
swings:

<!-- table strategies: Window, Strategy, Above bills % per year, Volatility % per year, Sharpe ratio, Worst month % -->
| Window | Strategy | Above bills % per year | Volatility % per year | Sharpe ratio | Worst month % |
| --- | --- | ---: | ---: | ---: | ---: |
| Sample | Always in the market | 7.47 | 19.7 | 0.38 | −31.7 |
| Sample | Four days, bills otherwise | 7.17 | 7.01 | 1.02 | −8.13 |
| Sample | The same after costs | 5.97 | 7.01 | 0.85 | −8.23 |
| Sample | Other days, bills otherwise | 0.30 | 17.8 | 0.017 | −26.9 |
<!-- /table -->

*August 1926 to June 1986, with dividends. Months added up, not compounded.*

The rule needs one round trip a month. We charge 0.10%, as in our old project. That is more than a large index fund cost [in
2015](https://thehedgefundjournal.com/the-big-picture-d1/), and far too low for most of the sample.

TODO after opening

## Who pays

**In the authors' view.** We could not read them. A [third thesis](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/8197/etd3080.pdf) (Choi and
Kong, 2007) reports that they suspected more buying by the managers of pension funds at the end of the month. This is weak evidence: the same
thesis misquotes the 0.349%.

**In the data.** TODO after opening

**Why they accept it.** TODO after opening

**What changed.** TODO after opening

## What Lean proves

[`TurnOfTheMonth.lean`](TurnOfTheMonth.lean) answers the title and explains the finding.

**A rule that was searched for disappoints.** Take any number of calendar rules, related to each other in any way, and pick the one that was best in
the old data. On average it earns no more in new data than it showed in the old, and strictly less if no rule was sure to win
(`chosen_rule_disappoints`). If no rule is worth anything but two of them differ, the winner still shows a gain where it was found, and on average
nothing in new data (`useless_rules`). This assumes that the true averages stay the same and that the new years do not depend on the old. Markets
break the first when they change. *For a trader:* a weaker result later does not prove that others trade the rule away.

**Why the rest of the month can lose.** Suppose that some people must sell before the end of the month and buy back after it, and that the price is
higher the more they hold. What this pressure adds on some days it takes from the others, and these lose exactly when that is more than value rises
on them (`rest_loses_iff`), for any path of value and any choice of days.

**Who pays then.** Those people never gain from their timing, and lose as soon as they trade at all and each trade moves the price (`payers_lose`).
The other side receives that loss. *For a trader:* the gain is a fee for selling when they buy, and needs somebody who cannot choose the
day.

Lean does not show that such people move the market. Two hypotheses are doubtful: that they return to the same holdings each month, though savings
grow, and that the price without them already contains all who trade ahead. Examples in the file show that the hypotheses can hold together.

## Deviations and limits

- **The article was not read.** Its numbers are second-hand and have no t-statistics. "Four days minus four average days" and the loss of the other
  days are our subtractions.
- **Later results were known before this design.** The [old project](../../legacy/config/research/protocol.toml) (commit `875fbf2`) tested the four days
  against the others for the US market from 1987 on. It also tested the rule with the fund SPY from 1993 on, and did not approve it. All effects here
  were chosen after that: they describe and do not test in advance.
- **So was the literature.** Ramsundhar reports that [McConnell and Xu (2008)](https://doi.org/10.2469/faj.v64.n2.11) found the pattern after 1986. Pham
  finds it for 1982 to 2003, and [Rinne, Suominen and Vaittinen (2015)](https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf) in recent years, starting
  three days before the month ends. The summary of a web search said the same of 2001 to 2011. We did not move the window.
- **The index is spliced.** [MeasuringWorth](https://www.measuringworth.com/datasets/DJA/) links two averages in December 1914. Before October 1896 it uses
  older ones, in part of railroads. The returns over the closures of 1914 and of March 1933 count as one day each.
- **Prices.** The Dow leaves out dividends. Trades are made at the close, on a calendar known in advance.
- **Related study.** [Moving-average timing](../moving-average-timing), another rule that leaves the market for a part of the time.
