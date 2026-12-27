# All studies at a glance

A line goes from left to right: the number in the paper, our number for the same years, the later data, the share of the effect that is left, and the result of the tradable version after costs. The
t-value is in brackets, and a star means that the 95% interval excludes *no effect*. The units differ, so don’t compare the size of two lines.

{{scoreboard}}

† Part of the later result was known before the design, or the design was corrected after the opening. The tradable version is mostly another one than the main effect, for example value-weighted, and if it has another
unit, this unit is below the number. So the difference between the two columns is not the cost of trading; the chapter gives both numbers for the same version. For *spread, impact and volatility* no effect means 100%, the
spread at which a fast market maker breaks even, so its t-value measures the distance from there.

## How much of the effect is left

{{chart:left_after_sample|Laws hold, gains mostly look smaller|Later effect as a share of the effect in our own repetition of the paper’s sample, with its 95% interval. None of the five studies that hold measures the gain of a strategy. They measure a law, a cut in risk, an error of a backtest, a loss (*imbalance, taking or making*: what the taker loses after fees) and a fall (*decay of published stock signals*: 122% means that the return of the signals fell by more than in the paper’s sample, {{v:publication-decay decline_after_publication after_sample estimate}}% against {{v:publication-decay decline_after_publication in_sample estimate}}%). In two of them the later data come from another market, because the sample of market making is a simulation and that of *imbalance, taking or making* another exchange. A share below 100% is not always decay: results are published because their sample was good, so part of the fall is luck that ends. Four studies are left out because their effect was not clear in the sample or has too few later data.}}

## After trading costs

{{chart:after_costs|After costs {{n:costs:yes}} strategy clearly gains and {{n:costs:no}} clearly lose|t-value of the gain after costs on later data, for the tradable version of each strategy. Grey band: may be chance; with few observations the band is wider. An arrow means that the value lies beyond the edge. On the right the gain itself in the unit of the study. Blue: clearly above zero; orange: clearly below; grey: neither. Twelve of the {{n:costs:no}} losses come from the same days, exchange and fees, so they are not twelve independent results.}}

## The years that were tested

{{chart:windows|The paper’s years and ours|Grey: the paper’s sample, repeated. White: the paper’s sample, whose data are not public. Blue: the later data. Years before 1960 are cut off. Four rows show no sample because the design gives no dates for it, and market making has none because the paper is a simulation. The public archive of order books that we use begins in 2023; for negative drift our days begin five months before the paper’s week.}}
