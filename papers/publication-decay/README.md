# Does publication destroy a signal?

McLean and Pontiff (2016), [Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365),
*Journal of Finance* 71(1), 5–32. Portfolios built by Chen and Zimmermann, who publish
[code and data](https://github.com/OpenSourceAP/CrossSection) (CC BY 4.0).

> **Resumo.** O artigo mostra que um sinal de ações rende, em média, 58% menos depois de publicado. Refizemos a conta
> com 212 sinais de 141 artigos: a queda é de 49% no período dos autores e de 59% nos doze anos seguintes (2014–2025).
> O sinal médio não morreu: ainda rende 0,31% ao mês antes de custos, contra 0,69% na amostra original. Mas pesando
> as ações pelo tamanho sobra 0,19%, e com custos estimados quase nada. Dois terços do que resta vêm das ações
> vendidas: quem paga é quem segura ações caras que são difíceis de vender a descoberto.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **holds** | **not a strategy** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
| | 1926-01 to 2013-12 | 1926-01 to 2013-12 | 2014-01 to 2025-12 | 2014-01 to 2016-02 | 2016-03 to 2025-12 |
| **Fall of the average signal after publication**, % of its in-sample return | 57.9 (3.7) | 48.5 (4.2) | 59.2 (5.0) | 42.2 (2.3) | 62.6 (4.6) |
| Fall between the end of the sample and publication, % of its in-sample return | 25.8 (1.9) | 33.6 (3.6) | 51.7 (1.2) | 31.5 (0.6) |  |
| Extra fall that comes with publication, % of its in-sample return | 32.1 (2.3) | 14.9 (1.3) | 7.56 (0.2) | 10.7 (0.3) |  |
| Fall after publication, against signals not yet published in the same month, % of its in-sample return | 53.3 (2.5) | 38.1 (2.6) |  |  |  |
| Average return after publication, % per month | 0.26 | 0.33 (4.6) | 0.28 (4.2) | 0.40 (3.3) | 0.25 (3.3) |
| Part earned on the short side after publication, % per month |  | 0.18 (2.3) | 0.22 (2.7) | 0.46 (3.0) | 0.17 (1.8) |

- Left after the sample: **122%** of the earlier size (95% interval 65% to 245%); the drop is −10.7, t = −0.65, p = 0.742.
- Half-life, if the decay was exponential from the end of the sample: none, the estimate did not fall (95% interval 9.02 to never).
- An unchanged effect would have been found with probability 98%; the smallest effect found with 80% is 33.3.

![Fall of the average signal after publication in blocks of years](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. The design was public in commit `1c58de8` before the later data were opened on 2026-12-24.
<!-- /results -->

The effect here is itself a fall, so "left: 122%" means that the fall became larger. All 212 signals, one by one:
[SIGNALS.md](SIGNALS.md).

## The claim

A signal is a rule that sorts stocks, buys one end and sells the other. The authors follow 97 published signals through
three stages: the years used by the original paper, the years between that sample and the publication, and the years after
publication. The average return falls by 26% in the second stage and by 58% in the third. They read the first number as the
most that luck can explain, and the extra 32 points as the effect of investors who read the paper.

## Reproduction

The pattern is there with more than twice as many signals: 34% before publication and 49% after it, in the same years up to
2013. One conclusion is weaker here. The extra fall that comes with publication itself is 15 points, not 32, and cannot be
told apart from zero (t = 1.3). In our set most of the loss happens before the paper is in print.

Of the 212 signals, 176 are significant again in their own samples (t of at least 1.96). Where the paper prints a plain
long-short return, our median is 95% of it.

## After the sample

From 2014 to 2025 the average published signal earned 59% less than in its own sample, almost exactly the number of the
paper. It did not go to zero: over all years after publication it still earns 0.31% per month (t = 6.1).

<!-- table groups: Signals, Number, In sample %, Until publication %, After publication %, After publication t, Left % -->
| Signals | Number | In sample % | Until publication % | After publication % | After publication t | Left % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 209 | 0.69 | 0.43 | 0.31 | 6.12 | 44.8 |
| Data: 13F | 6 | 1.00 | 0.22 | 1.21 | 3.52 | 121 |
| Data: Accounting | 99 | 0.58 | 0.46 | 0.28 | 5.48 | 47.6 |
| Data: Analyst | 18 | 0.70 | 0.58 | 0.26 | 2.28 | 37.6 |
| Data: Event | 8 | 0.67 | 0.28 | 0.50 | 6.33 | 74.5 |
| Data: Options | 9 | 0.94 | 0.43 | 0.33 | 5.65 | 35.8 |
| Data: Other | 11 | 0.38 | −0.039 | −0.027 | −0.41 | −7.08 |
| Data: Price | 45 | 0.91 | 0.51 | 0.34 | 4.36 | 37.5 |
| Data: Trading | 13 | 0.70 | 0.31 | 0.24 | 1.16 | 34.3 |
| Weights: equal | 184 | 0.70 | 0.42 | 0.32 | 6.05 | 46.1 |
| Weights: value | 25 | 0.64 | 0.49 | 0.22 | 2.25 | 34.3 |
| In-sample t below 2 | 36 | 0.32 | 0.14 | 0.066 | 1.47 | 20.3 |
| In-sample t 2 to 4 | 105 | 0.62 | 0.36 | 0.35 | 5.45 | 56.2 |
| In-sample t 4 or more | 68 | 1.00 | 0.69 | 0.38 | 5.70 | 38.1 |
| Published to 1999 | 48 | 0.67 | 0.34 | 0.38 | 6.00 | 56.5 |
| Published 2000 to 2005 | 52 | 0.67 | 0.62 | 0.30 | 4.29 | 45.1 |
| Published from 2006 | 109 | 0.71 | 0.38 | 0.28 | 5.18 | 39.8 |
<!-- /table -->

*Percent per month before costs; "Left" compares the years after publication with the sample.*

What the rule used in every study says about the 176 signals that could be reproduced:

<!-- table verdicts -->
| Verdict | Signals |
| --- | ---: |
| inconclusive | 65 |
| vanished | 46 |
| holds | 43 |
| not reproduced | 36 |
| decayed | 21 |
| too few months | 1 |
<!-- /table -->

So 64 signals are still clearly above zero, 46 are clearly gone, and for 65 the later years are too noisy to say. With
212 tests some of the 64 are luck; 52 signals pass at a false discovery rate of 5%. Among the survivors are share issuance,
external financing, short interest and dividend timing. Signals built on past prices, on option prices or on analysts'
numbers kept a little more than a third of their return.

## Can it be traded?

Much of it cannot. Most papers weight all stocks equally, so tiny companies count as much as large ones. With weights
by company size, the average reproduced signal earns 0.19% per month after its sample instead of 0.39%, and 27 of 175 are above
zero instead of 64. For 97 signals there is an estimate of the cost of trading: the average falls from 0.37% to 0.08% per month,
and 13 stay above zero. Those costs stop in 2017 and we carry the last five years forward; fees for borrowing the shares
sold short are not included.

## Who pays

**In the authors' view** a signal exists because some investors misprice stocks and others cannot fully correct them.
Publication brings in traders who can: "investors learn about mispricing from academic publications" (abstract). They find
more trading and more short selling in the stocks of a signal after it is published, and less decay where trading is
expensive (Tables V and VI).

**In the data** we split each spread at the average stock of the same sort:

<!-- table sides -->
| Months | Long minus short % | t | Long side % | Long side t | Short side % | Short side t | Share of the short side % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| In sample | 0.69 | 17.4 | 0.30 | 13.5 | 0.39 | 10.3 | 56.3 |
| Until publication | 0.43 | 7.02 | 0.18 | 4.50 | 0.25 | 4.65 | 58.9 |
| After publication | 0.31 | 6.13 | 0.10 | 2.53 | 0.21 | 3.38 | 67.4 |
<!-- /table -->

Someone who holds the short side of an average signal loses 0.39% per month against comparable stocks in the original samples
and 0.21% after publication. Someone who does not own the long side misses 0.30%, later 0.10%. The buying side was corrected more
than the selling side: two thirds of what is left comes from stocks that are too expensive.

**Why they accept it.** Overpriced stocks tend to be small, volatile and popular with individual investors. Whoever owns
them is usually not comparing them with a factor model, and a pessimist has to borrow the share before he can sell it.
Miller ([1977](https://doi.org/10.1111/j.1540-6261.1977.tb03317.x)) showed that prices then reflect the optimists. Our split agrees
with this explanation but does not prove it.

**What changed.** In the same calendar years, signals still waiting for publication also lost part of their return:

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

So the calendar matters as well as the paper. Prices in cents (2001), automatic quotes and cheaper trading made these
strategies easier to run whether published or not; Chordia, Subrahmanyam and Tong
([2014](https://doi.org/10.1016/j.jacceco.2014.06.001)) document it. Comparing signals inside the same month leaves a fall of 38% (t = 2.6). The
bad years 2016 to 2020 and the recovery after 2021 show that decay is not a smooth line towards zero.

## What Lean proves

[`PublicationDecay.lean`](PublicationDecay.lean) proves that selection alone produces a fall. True effects and errors are
independent, and a study is published when effect plus error exceeds a bar. Then the average published estimate is at least
the average true effect behind it, so later data look worse even if no trader ever reads the paper. A second, elementary
theorem writes down the authors' accounting: the fall before publication is at least the selection part, and the extra fall
after publication contains none of it.

It does not prove that markets work this way. The independence of effects and errors is an assumption.

## Deviations and limits

- **212 signals instead of 97**, each built as in its own paper instead of always in quintiles. Dates are by calendar year, so the months
  between publication and the end of that year count as "until publication".
- **Standard errors** cluster by month and allow for autocorrelation; the paper uses feasible GLS.
- **What was known when the design was written.** The paper's own results end in 2013. On the same day an AI agent
  surveying data sources had computed later averages for these signals; its summary, which the author of this design
  read, named six that looked strong since 2015 (SmileSlope, EarningsStreak, XFIN, ShareIss1Y, ShareIss5Y, roaq and GP).
  The design makes no choice that depends on a signal.
- **The signals themselves are a selection.** Papers that found nothing were not published and are not here.
- Some signals stop early: seven built on option prices in January 2023, five others (Activism1, Activism2, Governance,
  PatentsRD, ProbInformedTrading) between 2007 and 2013.
