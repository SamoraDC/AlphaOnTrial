# Does publication destroy a signal?

McLean and Pontiff (2016), [Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365),
*Journal of Finance* 71(1), 5–32. Portfolios built by Chen and Zimmermann, who publish
[code and data](https://github.com/OpenSourceAP/CrossSection) (CC BY 4.0).

> **Resumo.** O artigo mostra que um sinal de ações rende, em média, 58% menos depois de publicado. Refizemos a conta
> com 212 sinais de 141 artigos: a queda é de 49% no período dos autores e de 59% nos doze anos seguintes (2014–2025).
> O sinal médio não morreu: ainda rende 0,31% ao mês antes de custos, contra 0,69% na amostra original. Mas pesando
> as ações pelo tamanho sobra 0,19%, e com custos estimados quase nada. Olhando um sinal de cada vez, para dois terços
> deles os dados ainda não permitem dizer se o efeito acabou. Dois terços do que resta em média vêm das ações vendidas:
> quem paga é quem segura ações caras que são difíceis de vender a descoberto.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
| | 1926-01 to 2013-12 | 1926-01 to 2013-12 |
| **Fall of the average signal after publication**, % of its in-sample return | 57.9 (3.7)\* | 48.5 (4.6)\* |
| Fall between the end of the sample and publication, % of its in-sample return | 25.8 (1.9) | 33.6 (3.1)\* |
| Extra fall that comes with publication, % of its in-sample return | 32.1 (2.3)\* | 14.9 (1.4) |
| Fall after publication, against signals not yet published in the same month, % of its in-sample return | 53.3 (2.5)\* | 38.3 (2.5)\* |
| Average return after publication, % per month | 0.26 | 0.33 (7.1)\* |
| Part earned on the short side after publication, % per month |  | 0.18 (2.4)\* |

\* the 95% interval excludes “no effect”.

![Fall of the average signal after publication over time](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. An earlier form of the design was opened on 2026-12-24. This form waits until it is public.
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
told apart from zero (t = 1.4). In our set most of the loss happens before the paper is in print.

The signals themselves are close to the originals. Where the paper prints a plain long-short return, for 73 signals, our
median is 93% of it. With the textbook t-statistic 186 of the 212 reach 1.96 in their own sample. We use a stricter error, which
allows for months that depend on each other and for short samples; by that measure 152 are clearly above zero, and only these are
followed below.

## After the sample

From 2014 to 2025 the average published signal earned 59% less than in its own sample, almost exactly the number of the
paper. It did not go to zero: over all years after publication it still earns 0.31% per month (t = 5.2).

<!-- table groups: Signals, Number, In sample %, Until publication %, After publication %, After publication t, Left % -->
*This table needs the later data, which are sealed.*
<!-- /table -->

*Percent per month before costs; "Left" compares the years after publication with the sample.*

That is the average of many signals. One at a time, the rule used in every study can say much less:

<!-- table verdicts -->
*This table needs the later data, which are sealed.*
<!-- /table -->

*"Nothing to follow": not clearly above zero in the paper's own years.*

So 43 signals are still clearly above zero, 17 of them clearly smaller than before. 10 have clearly lost more than half and may
be gone. For 98, about two in three, the later years cannot tell a living signal from a dead one. With so many tests about 4 of the 43
would be there by luck alone; 24 pass at a false discovery rate of 5%. Among the survivors are share issuance, external
financing, short interest and the reaction to earnings. As groups, signals built on past prices, on option prices or on
analysts' numbers kept a little more than a third of their return.

## Can it be traded?

Much of it cannot. Most papers weight all stocks equally, so tiny companies count as much as large ones. With weights
by company size, the average of these signals earns 0.19% per month after its sample instead of 0.39%, and 21 of 151 are clearly
above zero instead of 43. For 85 signals there is an estimate of the cost of trading: the average falls from 0.37% to 0.06% per
month, and 7 stay clearly above zero. Those costs stop in 2017 and we carry the last five years forward; fees for borrowing the
shares sold short are not included.

## Who pays

**In the authors' view** a signal exists because some investors misprice stocks and others cannot fully correct them.
Publication brings in traders who can: "investors learn about mispricing from academic publications" (abstract). They find
more trading and more short selling in the stocks of a signal after it is published, and less decay where trading is
expensive (Tables V and VI).

**In the data** we split each spread at the average stock of the same sort:

<!-- table sides -->
*This table needs the later data, which are sealed.*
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
*This table needs the later data, which are sealed.*
<!-- /table -->

*Return as a percentage of the same signals' in-sample average. Blank when fewer than 10 signals were at that stage.*

So the calendar matters as well as the paper. Prices in cents (2001), automatic quotes and cheaper trading made these
strategies easier to run whether published or not; Chordia, Subrahmanyam and Tong
([2014](https://doi.org/10.1016/j.jacceco.2014.06.001)) document it. Comparing signals inside the same month leaves a fall of 38% (t = 2.5). The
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
- **The first two versions of this page were too optimistic.** Reviews by other AI agents showed that the first standard error was too
  small in short windows, and that the regressions gave a short window the certainty of the long one before it. Both were
  corrected in the shared code, after the results were known and tried on the later data: signals clearly above zero fell from
  64 to 43. The estimates themselves did not move.
- **What was known when the design was written.** The paper's own results end in 2013. On the same day an AI agent
  surveying data sources had computed later averages for these signals; its summary, which the author of this design
  read, named six that looked strong since 2015 (SmileSlope, EarningsStreak, XFIN, ShareIss1Y, ShareIss5Y, roaq and GP).
  The design makes no choice that depends on a signal.
- **The signals themselves are a selection.** Papers that found nothing were not published and are not here.
- Some signals stop early: seven built on option prices in January 2023, five others (Activism1, Activism2, Governance,
  PatentsRD, ProbInformedTrading) between 2007 and 2013.
