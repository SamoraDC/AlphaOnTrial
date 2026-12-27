# Do stocks earn a whole month's return in four days?

Lakonishok and Smidt (1988), [Are Seasonal Anomalies Real? A Ninety-Year Perspective](https://doi.org/10.1093/rfs/1.4.403), *The Review of Financial
Studies* 1(4), 403–425. **We could read only the abstract**, because no legal open copy exists. The article's numbers come from two theses that quote
its table, [Pham (2005)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/10272/etd2038.pdf) and [Ramsundhar
(2008)](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/655/GAWM%202008%2C%20Ramsundhar%2C%20S..pdf). We found no code.

> **Summary.** For ninety years the Dow earned hardly anything outside four days a month, the last trading day and the first three of the next. Since
> 1986 the rest of the month has earned 0.47%, and the four days have lost ground. They used to be 0.41% a month ahead of four average days, the same
> in our data as in the paper, and now they are 0.19% ahead. Counted from publication it's 0.14%, which may already be luck. An investor who owns
> stocks only on these four days gives up half of what stocks pay, and after costs we can't show a profit. On the losing side are probably funds that
> have to sell before the month ends because they need cash. We take that from another study, since our prices don't show who trades.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **46%** of the effect is left (95% interval 3% to 96%). The drop is 0.22 (t = 2.18, p = 0.017).
- If the effect decayed exponentially from the end of the sample, its half-life is 15.6 years (95% interval 0.88 to 367 years).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 64%. The smallest effect found with a probability of 80% is 0.25.
- If there was one sudden break, its most likely date is 1991-06, from 0.44 to 0.090 (p = 0.012, searched from 1903-07 to 2020-06).

![The four days minus four average days, Dow over time](results/effect.svg)

Data: 3 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`, for the whole market from 1987 on: the four days against all other days, and the averages of the four days and of the month; also the rule with the fund SPY from 1993 on: *The four days minus four average days, Dow; Loss on all other days of the month, Dow; The four days minus four average days, whole market with dividends*. The design was public in commit [`c1fb0bf`](https://github.com/SamoraDC/AlphaOnTrial/blob/c1fb0bf30b/papers/turn-of-the-month/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Try enough calendar rules and one of them will have worked in the past. That is the worry behind the title of this paper, which asks whether seasonal
anomalies are real. [Ariel (1987)](https://doi.org/10.1016/0304-405X(87)90066-3) had used nineteen years of prices. Lakonishok and Smidt answered with
ninety, and found "persistently anomalous returns" ([abstract](https://academicnewsletter.sufe.edu.cn/info/355994), p. 403). Ariel's years are among
the ninety, though, so only part of the evidence is new.

The anomaly that we repeat is the turn of the month. From 1897 to June 1986 the Dow Jones index rose 0.473% on average over the last trading day of a
month and the first three of the next (pp. 418–419). The whole month brought only 0.349%, which means that the other days lost money. An average
period of four days made 0.061%.

## Reproduction

The four days come out as in the paper. In our data they earned 0.50% a month, 0.41% more than four average days of the same month. The loss on the
other days does not come out, and whether there was one depends on how you count. In plain percentages the other days gained 0.022% a month. In
logarithms, whose sum becomes smaller when prices swing, they lost 0.088% ([sums](results/sums.csv)). The paper may have used logarithms, but the
theses do not say. What a holder earns is the plain percentage. We also have 1,070 months where the paper has 1,052.

The weak days before the turn are there too. From the ninth to the fifth day before the end of a month the Dow lost 0.14% (t = 2.0), against 0.16% in
the paper. And the lead of the four days doesn't hang on one month or one index. Without the turn of the year it is still 0.39%, and for all US stocks
with dividends, from August 1926, it is 0.49%.

Was this simply the best window of many? Of 16 windows of four days in a row it was indeed the best in the sample ([windows](results/windows.csv)),
and choosing the best makes a result look better than it is. But that can't explain a t-value of 7.9.

## After the sample

More than half of the Dow's gain now comes from the rest of the month. The other days have earned 0.47% a month (t = 2.8), after 0.022% in the sample,
although the difference between the two is less certain (t = 1.9). So the answer to our title is now no: the four days bring 0.34 of the 0.81% that
the Dow gains in a month.

This also moves our main measure, the lead of the four days over four average days of the same month. It has gone from 0.41% to 0.19% (t = 2.2),
partly because the four days earn less and partly because the average day earns more. Neither change is certain by itself. The fall as a whole is hard
to put down to luck alone (p = 0.017), but its size is not known well. By the best estimate a little less than half of the lead is left, and it may be
anything from 3% to 96%.

The years around publication say little. The lead of 1.06% between the end of the sample and publication comes from only 28 months. In the 457 months
since then it has been 0.14%, which may be chance (t = 1.6), or 0.18% for the whole market with dividends (t = 2.1). The figure shows an effect that
was already weak in the last ten years of the sample, strong again in the next ten, and near zero from about 2006 on. If there was one break, its most
likely date is 1991 for the Dow and 2002 for the whole market.

Within the month the gain now begins earlier. We saw this only after the later data had been opened, so it's a description and not a test.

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

The last trading day, once one of the best, now loses 0.04%, which is not clearly different from zero. (With all US stocks and dividends it still
gained a little, by our own check, not in a table.) The three days before it gain 0.30% together, more than half of what all other days bring. Taken
together, the seven days from −4 to 3 rose 0.57% a month in the sample and 0.64% since. A test of these seven days on unseen data could still overturn
our answer.

Companies of every size kept a part of the lead, from 0.33% a month in the smallest tenth to 0.19% in the largest ([sizes](results/sizes.csv), t from
2.1 to 3.1).

## Can it be traded?

In the whole market with dividends the four days have been 0.24% a month ahead of four average days since the sample ended. The one round trip costs
0.10%, which leaves 0.14% (t = 1.5). That is not clearly above zero, so we have no profit to show, and an investor who left the market for the rest of
the month gave up half of what it paid:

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

In the sample the four days earned almost as much as the whole month with about a third of the swings. Since then they have earned 4.56 of the 9.14% a
year that stocks made above bills, with about half of the swings. Before costs their Sharpe ratio is about that of the whole month. After costs it's
0.46 against 0.60, a difference that may be chance (t = −0.6).

A cheaper round trip could change our answer. Before costs the interval for the lead starts at 0.05%, so the trade would have to cost less than that
to give a *yes*. The CME Group, a seller of index futures, counted [0.029% for them and 0.065% or more for
funds](https://thehedgefundjournal.com/the-big-picture-d1/) in 2015. But trading was not that cheap in all forty years, and in the data since
publication the interval starts just above zero even before costs. It would also be a gain over four average days, not over staying invested. For most
of the sample even our 0.10% is far too low. The rule needs no borrowing and no short selling. Its problem is that the effect is too small.

## Who pays

Our prices show when somebody pays, but not who, so the best evidence comes from another study. Etula, Rinne, Suominen and Vaittinen
([2020](https://doi.org/10.1093/rfs/hhz054), [open copy](https://acris.aalto.fi/ws/portalfiles/portal/40965155/hhz054.pdf)) looked at the trades of
hundreds of institutions from 1999 to 2013. Pensions and dividends are due at the turn of the month, so funds sell before it and buy after it. The
authors put the cost at 30.6 billion dollars a year, scaled up from a tenth of the trades, "eventually borne by the clients of the institutions" (p.
81). A manager who sold a week earlier would do better on average, but would look bad whenever the market then rose.

This is disputed. McConnell and Xu ([2008](https://doi.org/10.2469/faj.v64.n2.11),
[abstract](https://ideas.repec.org/a/taf/ufajxx/v64y2008i2p49-64.html)) found that buying at the end of the month, measured by trading volume or by
the money flowing into stock funds, does not cause the pattern. Our prices would fit people who need cash at the end of the month, since the days up
to the fifth from the end are weak and prices mostly rise after them. But the loss on the weak days is not clear by itself (0.12% a month, t = 1.1).
Data on the daily trades of funds could settle it. We could not read what Lakonishok and Smidt themselves thought. A [third
thesis](https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/8197/etd3080.pdf) (Choi and Kong, 2007) reports that they suspected buying by pension
funds at the end of the month, which is weak evidence.

Why did the four days lose ground? Costs are not the reason, because the lead is smaller even before them. Luck in the sample may be a part of it but
hardly all, with t = 7.9 there. We do not see that the risk became smaller either, since the four days swing as much as before (7.33% a year after
7.01%). Traders who learned of the pattern and payers who changed their days are both possible, and our numbers can't tell them apart.

For the gain on the earlier days we have two hypotheses. Others may now buy earlier: investors who will receive money on the last day can buy three
days before, and some futures funds hold more stocks from then on (the 2020 study, pp. 83 and 93). They take part of the rise before the other buyers
arrive. Or it's faster settlement. A sale used to bring cash after five business days, then after [three from June
1995](https://www.govinfo.gov/content/pkg/FR-1995-05-17/html/95-12007.htm), [two from September
2017](https://www.govinfo.gov/content/pkg/FR-2017-03-29/html/2017-06037.htm) and [one from May
2024](https://www.govinfo.gov/content/pkg/FR-2023-03-06/html/2023-03566.htm). When it takes three days, an investor who needs cash on the morning of
the last day must sell by the fifth day from the end, and the three days after that are the ones that gain now. In Europe the recovery of prices
changed when settlement changed, in 2014 (pp. 89–90). But each step should push the gain *towards* the end of the month, and our table mixes years
under all these rules, so it tests nothing.

Neither of them explains all of what the rest of the month gained. It earns 0.45% more than in the sample, and the four days 0.15% less. The
difference comes from a market that rose more over the whole month, and this does not depend on who trades when.

## What Lean proves

The best rule of a search tends to disappoint, even if nothing changes in the market. [`TurnOfTheMonth.lean`](TurnOfTheMonth.lean) proves this for any
number of calendar rules: the one that was best in old data earns on average no more in new data than it showed in the old, and less if no rule was
sure to win (`chosen_rule_disappoints`). It assumes that the true averages stay the same and that the new data do not depend on the old. So a weaker
result later does not prove that others trade the rule away.

The same file looks at the payers. People who must sell before a date and buy back after it push the price up on some days and down on others. The
others lose exactly when this pressure is larger than the rise of value on them (`rest_loses_iff`). Such people never gain from their timing, and lose
as soon as they move the price (`payers_lose`). The proof assumes that they hold the same amount again after each month, which is doubtful, because
savings grow.

The outcome is in [`TurnOfTheMonthOutcome.lean`](TurnOfTheMonthOutcome.lean). If the market earns more than bills on average, a rule that holds only
some days beats holding always if, and only if, it keeps a larger share of the premium than of the swings (`rule_wins_iff`). This is true for any
choice of days and any distribution of returns. If all days are alike and unrelated, 4 of 21 days carry 44% of the swings (`days_alike`). Since the
end of the sample the rule has kept 48% of the swings and, after costs, 37% of the premium.

There is a second condition for the other days. If the rule earns something before costs, holding some stocks on these days too improves its Sharpe
ratio exactly when they earn more than a hurdle, and the hurdle rises with their covariance with the four days (`other_days_worth_holding_iff`). In
the sample they did not earn that much, and now they do. So leaving the market completely is no longer best.

The other days also get back exactly the price pressure that leaves the four days, whether it moved to them or only became smaller (`what_moved`). If
value rises evenly over the month, which is an assumption, our main measure is this pressure (`excess_is_pressure`). It fell by 0.22%, about half of
the 0.45% that the other days gained. The rest is a market that rose more.

All these comparisons take our numbers as the true averages, and the data do not show that they are. The gap between the Sharpe ratios may be chance,
and how much more the other days earn is uncertain. Nor does Lean show that payers move the market.

## Deviations and limits

- Known before the design: our own earlier test and part of the literature. The [old
  project](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml) (commit `875fbf2`) tested the four days against
  the others for the US market from 1987 on, and the rule with the fund SPY from 1993 on, and it did not approve this rule. McConnell and Xu, a thesis
  and an [earlier version](https://orbilu.uni.lu/bitstream/10993/21145/1/Dash4Cash.pdf) of the 2020 study report the pattern in later years. A study
  of the Dow finds that [all calendar effects have disappeared since the 1980s](https://ideas.repec.org/p/pre/wpaper/201902.html).
- The article's numbers are second-hand, since we did not read it, and they have no t-statistics. "Four days minus four average days" and the loss of
  the other days are differences that we computed from them.
- Our index from [MeasuringWorth](https://www.measuringworth.com/datasets/DJA/) links two averages in December 1914. The closures of 1914 and 1933
  count as one day each.
