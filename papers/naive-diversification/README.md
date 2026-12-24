# Do equal weights beat optimised portfolios?

DeMiguel, Garlappi and Uppal (2009), [Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio
Strategy?](https://doi.org/10.1093/rfs/hhm075), *Review of Financial Studies* 22(5), 1915–1953. The journal version, its appendix and the
authors' code and data are on the [page of Lorenzo Garlappi](https://sites.google.com/site/lorenzogarlappi/). We run that code.

> **Resumo.** TODO after opening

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

Data: 5 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, for one of its four data sets, the ten industries, in a quick calculation of the search that proposed the paper: *Equal weights minus mean-variance weights; Equal weights minus the average of the 12 models*. Later data seen before this design existed, on 2026-12-24, only the side of equal weights, not that of the market, in the same calculation: *Ten industries and the market in equal parts, minus the market alone*. The design was public in commit `d4e5d92` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

In theory one divides money by estimating the average return of each asset and how they move together, and then computing the best mix:
mean-variance optimisation. The authors compare 14 ways of doing so with the rule that needs no estimate, the same amount in each of N
assets (1/N). In seven data sets none is consistently better than 1/N. The yardstick is the Sharpe ratio: the average return above Treasury
bills divided by its standard deviation, here per month. The authors blame estimation error: by their formula, beating 1/N takes about
3000 months of data with 25 assets and 6000 with 50 (abstract).

## Reproduction

Every month the rules look at the past 120 months and invest for the next one. With the authors' data, their program gives all 84 Sharpe
ratios of Table 3 to the last printed digit, and all 72 p-values. Our effects average the four data sets that Kenneth French's
[library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) still updates; the paper prints no average.

The verdict is *partly* because the main difference equals the published one but cannot be told apart from zero. The paper agrees: one of
its four p-values is below 0.05. The famous number also hangs on single months:

<!-- table by_data_set: Data set, Published, Ours, Today's library, Heaviest month, Return of mv in it %, Share of its variance % -->
| Data set | Published | Ours | Today's library | Heaviest month | Return of mv in it % | Share of its variance % |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Industry | 0.067 | 0.067 | 0.16 | 1975-04 | 1,661 | 41.7 |
| MKT/SMB/HML | 0.0054 | 0.0054 | 0.021 | 1974-10 | −12.9 | 10.3 |
| FF-1-factor | 0.15 | 0.15 | 0.16 | 1976-05 | −3,019 | 44.3 |
| FF-4-factor | −0.0088 | −0.0088 | 0.089 | 1995-10 | 838 | 45.6 |
| Average | 0.053 | 0.053 | 0.11 |  |  |  |
<!-- /table -->

*Equal weights minus mean-variance (mv), and the month that adds most to the variance of mv. The sets: ten industries; the size and value
factors; 20 portfolios of stocks sorted by size and value; the same 20 with the size, value and momentum factors. Each includes the market.*

The paper divides the mean-variance weights by their sum. When the sum is close to zero the positions become enormous: one month lost 3019%,
thirty times the wealth. Such months decide the Sharpe ratio of 31 years. So today's edition of the same library, with slightly revised
returns, gives twice the difference (0.107 against 0.053).

An investor who may hold cash or borrow does not need that division. In this case (appendix, Table 17) optimisation *beats* 1/N by 0.075 on
average, thanks to the last two sets. But it trades 244 times the wealth every month (Table 19): at 0.5% (p. 1929) nothing would be left.

## After the sample

TODO after opening

## Can it be traded?

We test the simplest case, industries and market in equal parts against the market alone. Fund fees are not counted. The other sets hold
factors or portfolios of small companies, whose own trading costs are not in the data. TODO after opening, with the table `rules`

## Who pays

**In the authors' view** nobody is on the other side; the paper names no counterparty. The loser is the investor who trusts his own
estimates: "the gain from optimal diversification is more than offset by estimation error" (p. 1915). A large part of it comes from the
average returns (p. 1939). The authors do not recommend 1/N either; for them it is a benchmark (p. 1917).

**In the data.** TODO after opening
**Why they accept it.** TODO after opening
**What changed.** TODO after opening

## What Lean proves

[`NaiveDiversification.lean`](NaiveDiversification.lean) proves section 4 of the paper. First, the expected loss of any rule is the average
squared distance, measured in risk, between its portfolio and the best one. Second, Proposition 1: optimising loses less than 1/N if and
only if `k S*² − S_ew² − h > 0`, where `S*` and `S_ew` are the Sharpe ratios of the best portfolio and of 1/N, and `k` and `h` measure the
estimation error. Third, the number of the abstract: with 0.15 and 0.12, the values for the US market in Figure 1, optimising needs more
than 3000 months for 25 assets and 6000 for 50. An example with normal returns and known covariances satisfies every assumption.
When the covariances are estimated too, two facts about normal returns are assumed: averages and covariances are estimated independently,
and the first two moments of the inverse covariances. The formula is for the version with cash. Not proved: Table 3 and the other 13 models.

## Deviations and limits

- **Which data.** The months of the paper come from the authors' files, all others from today's library. We knew the difference when we decided this.
- **Two errors of the authors,** which we keep. In February 2000 the size and value factors have the wrong sign, compared with five editions
  of the library from 2005 to 2020; with the right signs the main difference is 0.064. And their program counts trades as if the old weights
  had moved with the returns of the new month. For the industries in equal parts this does not change the third digit.
- **A stricter test.** When one month carries a Sharpe ratio, the usual error is too small. In made-up markets our 95% intervals miss the right
  answer in 1% to 6% of the cases, the usual ones in up to 15% ([table](results/false_alarms.csv)). But the main difference has only t = 0.9
  in the sample. So the verdict on the later data can only be *nothing to follow*, or *reversed*.
- **Already known.** The search that proposed this paper had tried the ten industries on 2004-12 to 2026-10: monthly Sharpe ratios of 0.190
  for 1/N, 0.168 for least variance, 0.046 for mean-variance (weights scaled in another way). They enter the first two effects; the first is
  also one side of industries minus market. The article was online 17 months before the issue.
- **Left out:** S&P sectors and country indices after the sample (no free update), certainty equivalents and turnover.
