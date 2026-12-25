# Do equal weights beat optimised portfolios?

DeMiguel, Garlappi and Uppal (2009), [Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio
Strategy?](https://doi.org/10.1093/rfs/hhm075), *Review of Financial Studies* 22(5), 1915–1953. The journal version, its appendix and the authors' code
and data are on the [page of Lorenzo Garlappi](https://sites.google.com/site/lorenzogarlappi/). We run that code.

> **Summary.** The paper compares splitting the money into equal parts with "optimal" portfolios and concludes that none of them is always better.
> The authors' program gave us the same numbers, but the average lead of equal parts over classic optimisation (0.053 in the monthly Sharpe ratio,
> gain divided by swings) could not be told from luck even in the sample itself: there is no effect to follow. From December 2004 to October 2026 it
> was 0.026, also within chance and measured on another edition of the data. Since 2004 equal parts of ten industries showed no gain over the
> market. The loser is whoever trusts their own estimates: in optimisation without limits, costs take the whole gain.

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **49%** of the effect in the sample (no interval, the effect in the sample is not clearly above zero). The drop is 0.027 (t = 0.30, p = 0.38).
- Half-life, if it decayed exponentially from the end of the sample: 9.25 years.
- What these data can show: an unchanged effect would come out above zero with probability 11%; the smallest effect found with 80% is 0.21. The loss of half of it would show as a drop with probability 9%, and as *decayed* less often, since it must also stay above zero.

![Equal weights minus mean-variance weights over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, for one of its four data sets, the ten industries, in a quick calculation of the search that proposed the paper: *Equal weights minus mean-variance weights; Equal weights minus the average of the 12 models*. Later data seen before this design existed, on 2026-12-24, only the side of equal weights, not that of the market, in the same calculation: *Ten industries and the market in equal parts, minus the market alone*. The design was public in commit `d4e5d92` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Mean-variance optimisation estimates the average return of each asset and how they move together, and computes the best mix. The authors compare 14 ways
of doing so with the rule that needs no estimate, the same amount in each of N assets (1/N). In seven data sets none is consistently better. The
yardstick is the monthly Sharpe ratio: the average return above Treasury bills divided by its standard deviation, the usual monthly swing. A gap times
that swing is the extra return per month at equal risk. The authors blame estimation error: beating 1/N takes about 3000 months of data with 25 assets
and 6000 with 50 (abstract).

## Reproduction

The rules look at the past 120 months and invest for the next one. The authors' program and data give all 84 Sharpe ratios and 72 p-values of Table 3 to
the last printed digit. Our effects average the four data sets that Kenneth French's
[library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) still updates. The verdict is *partly*: the main difference equals
the published one but cannot be told apart from zero. The paper agrees: one of its four p-values is below 0.05. Single months carry it:

<!-- table by_data_set: Data set, Ours, Today's library, After the sample, Heaviest month, Return of mv in it %, Share of its variance % -->
| Data set | Ours | Today's library | After the sample | Heaviest month | Return of mv in it % | Share of its variance % |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Industry | 0.067 | 0.16 | 0.14 | 1975-04 | 1,661 | 41.7 |
| MKT/SMB/HML | 0.0054 | 0.021 | −0.040 | 1974-10 | −12.9 | 10.3 |
| FF-1-factor | 0.15 | 0.16 | −0.033 | 1976-05 | −3,019 | 44.3 |
| FF-4-factor | −0.0088 | 0.089 | 0.034 | 1995-10 | 838 | 45.6 |
| Average | 0.053 | 0.11 | 0.026 |  |  |  |
<!-- /table -->

*Equal weights minus mean-variance (mv): in the sample with the authors' files (ours) and with today's library, then after it. Then the month of the
sample that adds most to its variance. The sets: ten industries; the size and value factors; 20 portfolios of stocks sorted by size and value; the same
20 with the size, value and momentum factors. Each includes the market.*

The paper divides the mean-variance weights by their sum. When the sum is near zero the positions explode: one month lost 3019%. Small corrections of
the data matter: in the same months today's library gives twice the difference (0.107 against 0.053). An investor who may hold cash or borrow need not
divide, and optimisation is then ahead of 1/N by 0.075 (appendix, Table 17), not clearly (t = 1.4). But trading 244 times the wealth a month (Table
19) at 0.5% (p. 1929) leaves nothing.

## After the sample

*Nothing to follow*: the main difference was not clearly above zero in the paper's own years, so there is no proven effect whose loss could be measured.
Later it is 0.026 (interval −0.12 to 0.17): it may be gone, unchanged or larger. The test is weak: it shows an unchanged effect with 11% probability,
the loss of half with 9%. All blue intervals of the figure include zero.

Do not read "49% left" as a speed of decay. The source changes after the sample, from the authors' files to today's library. In the sample today's
library gives 0.107, not 0.053, and the later 0.026 is a quarter of that. Before publication it was −0.074, afterwards 0.051, both within chance. Only
the industries still favour equal weights (0.14); in the other sets the gap is at most 0.04 either way. Two of the five side results fell by more than
chance usually explains:

- **Ignoring past averages.** Without short sales, looking only at risk beat using past average returns too by 0.082, the only effect clear in the
  sample, and only just (t = 2.1). Later it is −0.060, *mostly gone*: at most 46% is left (p = 0.011 for the fall). From 1937 to 1973 it was zero.
- **Least risk against equal weights** went from 0.052, not clear, to −0.044 (p = 0.004 for the fall; verdict *nothing to follow*).

We name these two after seeing all six, so their p-values flatter them. Both falls come from the two sets with the size and value factors. In a side
calculation, not stored, the least-risk rule holds much of these factors, which earned about nothing after 2004.

## Can it be traded?

We test the simplest case: ten industries and the market in equal parts, against the market alone. No profit is shown. After the sample the gain is
0.0011 before costs and −0.0017 after them (interval −0.034 to 0.031). The reason is the size of the effect, not the cost, which takes only 0.003 at
0.5% per trade (p. 1929). The data are also short: an effect had to reach 0.046, twice that of the sample, to be found with 80% probability. Nothing is
sold short, and large companies dominate each industry, so capacity should not bind a private investor. Fund fees are not counted.

## Who pays

**In the authors' view** the paper names no counterparty. The loser trusts their own estimates: "the gain from optimal diversification is more than offset
by estimation error" (p. 1915), above all in the average returns (p. 1939). 1/N is a benchmark, not advice (p. 1917).

**In the data** there are two possible losers.
- *The optimiser.* Plain mean-variance trades thousands of times its wealth a month on average, and costs erase its whole Sharpe ratio. The one without
  short sales trades 20% a month and had 0.122 after costs in the sample, against 0.171 for equal weights. Later this gap is gone: 0.148 against 0.145
  ([table](results/rules.csv); these gaps are not tested). The costs go to brokers and dealers.
- *The holder of the largest industries.* Before costs all investors together earn the market (Sharpe,
  [1991](https://web.stanford.edu/~wfsharpe/art/active/active.htm)). If equal parts earn more, those who own more of the large industries earn less.
  Until 2004 equal parts were ahead by a little (0.022 per unit of risk, not clear); since then no lead is visible (0.001).

**Why they accept it.** *Our data:* the loss is hard to see; 377 months do not tell the main difference from luck. *Other papers:* optimising is the
standard tool; Modern Portfolio Theory is the main framework among 219 automatic advisers (Beketov, Lehmann and Wittke,
[2018](https://doi.org/10.1057/s41260-018-0092-9)). That this keeps investors with it is a hypothesis. Part of the loss may be avoidable: Kirby and Ostdiek
([2012](https://doi.org/10.1017/S0022109012000117)) blame a design with extreme turnover, Kritzman, Page and Turkington
([2010](https://doi.org/10.2469/faj.v66.n2.6)) forecasts from short samples.

**What changed.** Four things can shrink an effect: luck in the sample, readers who learned of it, new costs or rules, a risk or a loser that went away.
In the main difference nothing is clear enough to separate them.
- *Luck* may explain the past averages: only just clear in the sample, missing before 1973.
- *Readers* leave no trace that these data could show. *Hypothesis:* an estimation error is no wrong price that others could trade away.
- *Trading became cheaper:* one way at least 1% from 1953 to 1975, below 0.5% from 1991 to 2000 (Jones, [2002](https://doi.org/10.2139/ssrn.313681)).
  Our falls are before costs.
- *Small and cheap companies* may have lost their lead. Three of the four sets lean towards them. The Sharpe ratio of equal weights went from 0.174 in
  the sample to 0.147, that of the market from 0.114 to 0.188 (our data, not tested). Fama and French ([2021](https://doi.org/10.1093/rapstu/raaa021))
  find much lower value premiums in the second half of 1963 to 2019, but cannot exclude chance. That this moved our side results is a hypothesis.

## What Lean proves

[`NaiveDiversification.lean`](NaiveDiversification.lean) proves the core of section 4. A rule's expected loss is its average squared distance, in
risk, from the best portfolio. Proposition 1: optimising loses less than 1/N if and only if `k S*² > S_ew² + h`, with `S*` and `S_ew` the Sharpe
ratios of the best portfolio and of 1/N; `k` and `h` measure estimation error. With 0.15 and 0.12, the US values of Figure 1, that takes more than
3000 months for 25 assets, 6000 for 50. Estimated covariances are assumed to behave as for normal returns. Not proved: that markets are like this.

**What went wrong.** [`NaiveDiversificationOutcome.lean`](NaiveDiversificationOutcome.lean): suppose long and short weights cancel to a net sum in
any range just above zero with a chance at least proportional to its length, while the raw position and its gain or loss do not vanish too. Then
weights divided by that sum have no finite average position or return, so no true Sharpe ratio, and with more months the average position grows without
bound. This is assumed, as is, for the growth, that months 120 apart are independent and alike, which markets meet only roughly. The data fit: in the
three extreme months of the table the net sum was 0.03 to 0.27, against medians of 3.6 to 21 (side calculation, not stored). Dividing by the sum of
absolute values, or no short sales, avoids it. Even with constant, finite variation, a lead expected to show the sample's t-value of 0.9 needs more
than 1700 months, 141 years, to reach two, if its error falls with the root of time. The true lead may be larger or zero.

## Deviations and limits

- **What could overturn this.** Single months, and the edition of the library: the months of the paper come from the authors' files, all others from
  today's library. We knew the difference when we chose this. The factors differ with the date of download (Akey, Robertson and Simutin,
  [2026](https://doi.org/10.1093/rof/rfag002)). A side calculation, not stored, gives the same verdicts with today's edition in both periods.
- **Two errors of the authors,** kept. In February 2000 the size and value factors have the wrong sign against five editions from 2005 to 2020;
  corrected, the main difference is 0.064. They also count trades with the returns of the wrong month, which matters little for industries.
- **A stricter test.** In made-up markets our 95% intervals miss the right answer in 1% to 6% of the cases, the usual ones in up to 15%; with real
  months drawn anew, 7% and 13% ([table](results/false_alarms.csv)).
- **Already known.** The search that proposed the paper had tried the industries to 2026-10: 0.190 for 1/N, 0.168 for least variance, 0.046 for
  mean-variance. So the 0.14 of the industries was known. The article was online 17 months before the issue and was presented from 2004 (p. 1915).
- **Left out:** S&P sectors and country indices after the sample (no free update), and the paper's second yardstick, the certainty equivalent.
