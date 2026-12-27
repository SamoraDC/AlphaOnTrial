# Do equal weights beat optimised portfolios?

DeMiguel, Garlappi and Uppal (2009), [Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio
Strategy?](https://doi.org/10.1093/rfs/hhm075), *Review of Financial Studies* 22(5), 1915–1953. The journal version, its appendix and the authors'
code and data are on the [page of Lorenzo Garlappi](https://sites.google.com/site/lorenzogarlappi/). We run that code.

> **Summary.** In May 1976 one of the optimised portfolios in this paper lost 3019%. Its weights are divided by their sum, and when that sum comes
> close to zero the positions explode, so a few single months weigh heavily in the result. The paper compares optimised portfolios with plain equal
> parts and concludes that none of them beats equal parts consistently. The authors' program gave us the same numbers. But the average lead of equal
> parts over classic optimisation, 0.053 in the monthly Sharpe ratio, could not be told from luck even in the authors' sample, so there is no proven
> effect to follow. From December 2004 to October 2026 it was 0.026, also within chance and measured on another edition of the data. In the simplest
> version to trade, equal parts of ten industries have shown no gain over the market since 2004. The losers are investors who trust their own
> estimates: when nothing limits the optimiser, trading costs take the whole gain.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **nothing to follow** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1973-07 to 2004-11 | 1973-07 to 2004-11 | 1937-01 to 1973-06 | 2004-12 to 2026-10 | 2004-12 to 2009-05 | 2009-06 to 2026-10 |
| **Equal weights minus mean-variance weights**, monthly Sharpe ratio | 0.053 | 0.053 (0.9) | 0.14 (0.6) | 0.026 (0.4) | −0.074 (−0.4) | 0.051 (0.7) |
| Equal weights minus the average of the 12 models, monthly Sharpe ratio | 0.032 | 0.032 (1.0) | 0.037 (0.4) | 0.021 (0.6) | −0.0066 (−0.1) | 0.029 (0.8) |
| Mean-variance free to hold cash or borrow, minus equal weights, monthly Sharpe ratio | 0.075 | 0.075 (1.4) | 0.056 (0.9) | −0.0049 (−0.1) | 0.19 (1.2) | −0.059 (−0.8) |
| Long-only portfolios: past averages ignored minus used, monthly Sharpe ratio | 0.082 | 0.082 (2.1)\* | 0.00012 (0.0) | −0.060 (−1.4) | −0.0055 (−0.1) | −0.065 (−1.2) |
| Least risk without short sales minus equal weights, monthly Sharpe ratio | 0.052 | 0.052 (1.9) | 0.014 (0.6) | −0.044 (−2.1) | −0.0046 (−0.1) | −0.053 (−2.0) |
| Ten industries and the market in equal parts, minus the market alone, monthly Sharpe ratio | 0.021 | 0.022 (1.9) | 0.016 (2.1)\* | 0.0011 (0.1) | 0.024 (1.2) | −0.0047 (−0.2) |
| … the same after trading costs |  | 0.019 (1.7) | 0.014 (1.9) | −0.0017 (−0.1) | 0.022 (1.1) | −0.0076 (−0.4) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **49%** of the effect is left (no interval, the effect in the sample is not clearly above zero). The drop is 0.027 (t = 0.30, p = 0.38).
- If the effect decayed exponentially from the end of the sample, its half-life is 9.25 years.
- Had nothing changed, the effect would have come out above zero with probability 11%. Had half of it gone, that would have shown as a drop with probability 9%. The smallest effect found with a probability of 80% is 0.21.

![Equal weights minus mean-variance weights over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, for one of its four data sets, the ten industries, in a quick calculation of the search that proposed the paper: *Equal weights minus mean-variance weights; Equal weights minus the average of the 12 models*. Later data seen before this design existed, on 2026-12-24, only the side of equal weights, not that of the market, in the same calculation: *Ten industries and the market in equal parts, minus the market alone*. The design was public in commit [`d4e5d92`](https://github.com/SamoraDC/AlphaOnTrial/blob/d4e5d92c23/papers/naive-diversification/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Put the same amount into each of N assets and you have a portfolio that needs no estimate at all (1/N). Mean-variance optimisation estimates the
average return of each asset and how the assets move together, and computes the best mix from that. The authors compare 14 ways of doing so with 1/N,
and in seven data sets none of the 14 is consistently better. They blame estimation error: optimising needs about 3000 months of data to beat 1/N with
25 assets, and 6000 with 50 (abstract).

The yardstick is the monthly Sharpe ratio. Multiply the gap between two of them by the monthly standard deviation, and you get the extra return per
month at equal risk.

## Reproduction

The rules look at the past 120 months and invest for the next one. The authors' program and data give all 84 Sharpe ratios and 72 p-values of Table 3
to the last printed digit. Our effects are averages over the four data sets that Kenneth French's
[library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) still updates. The main difference equals the published one, but
it isn't clearly above zero, so the verdict is only *partly*. The paper agrees: only one of its four p-values is below 0.05. Single months weigh
heavily in this difference:

<!-- table by_data_set: Data set, Ours, Today's library, After the sample, Heaviest month, Return of mv in it %, Share of its variance % -->
| Data set | Ours | Today's library | After the sample | Heaviest month | Return of mv in it % | Share of its variance % |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Industry | 0.067 | 0.16 | 0.14 | 1975-04 | 1,661 | 41.7 |
| MKT/SMB/HML | 0.0054 | 0.021 | −0.040 | 1974-10 | −12.9 | 10.3 |
| FF-1-factor | 0.15 | 0.16 | −0.033 | 1976-05 | −3,019 | 44.3 |
| FF-4-factor | −0.0088 | 0.089 | 0.034 | 1995-10 | 838 | 45.6 |
| Average | 0.053 | 0.11 | 0.026 |  |  |  |
<!-- /table -->

*Monthly Sharpe ratio of equal weights minus that of mean-variance (mv): in the sample with the authors' files (ours) and with today's library, then
after the sample. The last three columns show the month of the sample that adds most to the variance of mv. The sets: ten industries; the size and
value factors; 20 portfolios of stocks sorted by size and value; the same 20 with the size, value and momentum factors. Each includes the market.*

The reason is a division. The paper divides the mean-variance weights by their sum, and when the sum is near zero the positions explode. That is how a
portfolio can lose 3019% in one month. Small corrections of the data matter too. In the same months today's library gives twice the difference, 0.107
instead of 0.053. An investor who may hold cash or borrow need not divide, and optimisation is then ahead of 1/N by 0.075 (appendix, Table 17), though
not clearly (t = 1.4). But this portfolio trades 244 times its wealth a month (Table 19), and at a cost of 0.5% of each trade (p. 1929) nothing of the
gain is left.

We also found two errors in the authors' data and code, and we kept both. In February 2000 the size and value factors have the wrong sign, compared
with five editions of the library from 2005 to 2020. With this corrected, the main difference is 0.064. The program also counts trades with the
returns of the wrong month, which matters little for industries.

## After the sample

Equal weights led by 0.026 after the sample, with an interval from −0.12 to 0.17, so the lead may be gone, unchanged or larger. Since it wasn't clear
even in the sample, there is no proven effect whose loss we could measure (*nothing to follow*). The test is weak as well. It would show an unchanged
effect with a probability of only 11%, and the loss of half of it with 9%. In the figure all blue intervals include zero.

Don't read the 49% in the results as a speed of decay. After the sample the source changes from the authors' files to today's library, and with
today's library the sample itself gives 0.107 and not 0.053. The later 0.026 is a quarter of that. The factors differ with the date of download (Akey,
Robertson and Simutin, [2026](https://doi.org/10.1093/rof/rfag002)), and next to the single months this is what could overturn our result. We knew the
difference when we chose our sources. With today's edition in both periods the verdicts are the same (our own check, not in a table).

Between the end of the sample and the publication the difference was −0.074, afterwards 0.051. Both are within chance, so nothing here is clear enough
to look for a cause. Only the industries still favour equal weights (0.14). In the other sets the gap is at most 0.04 either way.

Two of the five side results fell by more than chance usually explains. The first compares two rules without short sales. In the sample the rule that
looks only at risk beat the one that also uses past average returns by 0.082, the only effect that is clear there, and only just (t = 2.1). Later it
is −0.060 and *mostly gone*, with at most 46% left (p = 0.011 for the fall). From 1937 to 1973 it was zero, so luck may explain it. The second is
least risk against equal weights. It went from 0.052, not clear, to −0.044 (p = 0.004 for the fall, verdict *nothing to follow*). We picked these two
after seeing all six effects, so their p-values look better than they should.

Both falls come from the two sets with the size and value factors. The least-risk rule holds much of these factors, which earned about nothing after
2004 (our own check, not in a table). It may be, then, that small and cheap companies have lost their lead, and three of the four sets lean towards
them. The Sharpe ratio of equal weights went from 0.174 in the sample to 0.147, and that of the market from 0.114 to 0.188 (our data, not tested).
Fama and French ([2021](https://doi.org/10.1093/rapstu/raaa021)) find much lower value premiums in the second half of 1963 to 2019, but cannot exclude
chance. That this moved our side results is a hypothesis. Trading also became cheaper (Jones, [2002](https://doi.org/10.2139/ssrn.313681)), but the
falls that we measured are before costs. And readers of the paper left no trace that these data could show, perhaps because an estimation error is not
a wrong price that others could trade away.

## Can it be traded?

We test the simplest case, ten industries and the market in equal parts against the market alone. After the sample the gain in the monthly Sharpe
ratio is 0.0011 before costs and −0.0017 after them (interval −0.034 to 0.031), so we can't show a profit. Costs aren't to blame, since they take only
0.003 at 0.5% per trade (p. 1929). The effect itself is small, and the data are short: an effect had to reach 0.046, twice that of the sample, to be
found with 80% probability. Nothing is sold short, and large companies dominate each industry, so the amount that a private investor can put in should
not be a problem. Fund fees are not counted.

## Who pays

The losers are investors who trust their own estimates, although the paper names nobody on the other side of the trade. It says that "the gain from
optimal diversification is more than offset by estimation error" (p. 1915), above all in the average returns (p. 1939). The authors offer 1/N as a
benchmark and not as advice (p. 1917).

Our numbers show what that costs. Plain mean-variance trades thousands of times its wealth a month on average, and costs erase its whole Sharpe ratio.
The version without short sales trades 20% of its wealth a month and had a Sharpe ratio of 0.122 after costs in the sample, against 0.171 for equal
weights. Later this gap is gone: 0.148 against 0.145 ([table](results/rules.csv); these gaps are not tested). The costs go to brokers and dealers.

The holder of the largest industries is another possible loser. Before costs all investors together earn the return of the market (Sharpe,
[1991](https://web.stanford.edu/~wfsharpe/art/active/active.htm)). If equal parts earn more, those who own more of the large industries earn less.
Until 2004 equal parts were ahead by a little (0.022 per unit of risk, not clear), and since then no lead is visible (0.001).

Why do investors go on optimising? The loss is hard to see, since even 377 months are not enough to tell the main difference from luck. Optimising is
also the standard tool: Modern Portfolio Theory is the main framework among 219 automatic advisers (Beketov, Lehmann and Wittke,
[2018](https://doi.org/10.1057/s41260-018-0092-9)). That this keeps investors with optimised portfolios is our hypothesis. Part of the loss may be
avoidable. Kirby and Ostdiek ([2012](https://doi.org/10.1017/S0022109012000117)) blame a test design with extreme turnover, and Kritzman, Page and
Turkington ([2010](https://doi.org/10.2469/faj.v66.n2.6)) blame forecasts from short samples.

## What Lean proves

An investor who has to estimate will miss the best portfolio. On average this costs the squared distance between their portfolio and the best one,
measured in risk, times half of their risk aversion. [`NaiveDiversification.lean`](NaiveDiversification.lean) proves this and the core of section 4,
Proposition 1: optimising loses less than 1/N if, and only if, `k S*² > S_ew² + h`. Here `S*` and `S_ew` are the Sharpe ratios of the best portfolio
and of 1/N, while `k` and `h` measure estimation error. With 0.15 and 0.12, the US values of Figure 1, that takes more than 3000 months for 25 assets
and more than 6000 for 50. Months are assumed to be uncorrelated and alike, and estimated covariances to behave as for normal returns, without
shrinking the weights towards zero. That markets are like this is not proved.

The exploding months have a theorem of their own ([`NaiveDiversificationOutcome.lean`](NaiveDiversificationOutcome.lean)). Suppose that long and short
weights can almost cancel. More exactly, the chance that their net sum falls into any range just above zero is at least proportional to the length of
that range, while the raw position and its gain or loss do not vanish too. Then weights divided by that sum have no finite average position and no
finite average return. There is no true Sharpe ratio to estimate, and with more months the average position grows without bound. That the weights
behave like this is an assumption. The growth needs a second one, that months 120 apart are independent and alike, which markets meet only roughly.
The data fit: in the three extreme months of the table the net sum was 0.03 to 0.27, against medians of 3.6 to 21 (our own check, not in a table).
Dividing by the sum of absolute values avoids the problem, and so does a ban on short sales.

Even without explosions the wait would be long. Suppose that the variation were constant and finite after all, and that the error fell with the square
root of time. A true lead as large as the one in the sample (t = 0.9) would still need more than 1700 months, 141 years, before a t-value of two could
be expected. The true lead may be larger or zero.

## Deviations and limits

- Known before the design: the search that proposed the paper had tried the ten industries up to 2026-10 and found monthly Sharpe ratios of 0.190 for
  1/N, 0.168 for least variance and 0.046 for mean-variance, so the 0.14 of the industries was known. The article was online 17 months before the
  issue and was presented from 2004 (p. 1915).
- We kept the two errors of the authors (see *Reproduction*). With the signs of February 2000 corrected the main difference would be larger, 0.064.
- Our test is stricter than the usual one. In simulated markets our 95% intervals miss the right answer in 1% to 6% of the cases, the usual ones in up
  to 15%. In samples drawn at random from the real months it is 7% and 13% ([table](results/false_alarms.csv)).
- We left out S&P sectors and country indices after the sample (no free update) and the paper's second yardstick, the certainty equivalent (the safe
  return that an investor would accept instead of the portfolio).
