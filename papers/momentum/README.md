# Do past winners keep winning?

Jegadeesh and Titman (1993), [Returns to Buying Winners and Selling Losers](https://doi.org/10.1111/j.1540-6261.1993.tb04702.x),
*Journal of Finance* 48(1), 65–91. The authors published no code; the portfolios come from the
[data library of Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

> **Resumo.** Comprar as ações que mais subiram em um ano e vender as que mais caíram rendia 1,31% ao mês no artigo e
> 1,33% na nossa reprodução. Depois da amostra (1990–2026) sobrou metade, 0,70% ao mês, mas com tantas quedas bruscas que
> não dá para afirmar que o efeito continua vivo nem que morreu. Com custos restam 0,19%, sem significância: não é
> operável. O prejuízo de quem segue a regra vem em poucos meses de recuperação do mercado, quando as ações perdedoras
> disparam (45% de perda em abril de 2009).

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **no** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| | 1965-01 to 1989-12 | 1965-01 to 1989-12 | 1927-01 to 1964-12 | 1990-01 to 2026-10 | 1990-01 to 1993-03 | 1993-04 to 2026-10 |
| **Winners minus losers**, % per month | 1.31 (3.7) | 1.33 (5.5) | 0.68 (1.7) | 0.70 (1.9) | 0.35 (0.4) | 0.73 (1.9) |
| … after trading costs | | 0.99 (3.2) | 0.43 (1.2) | 0.19 (0.5) | 1.65 (1.7) | 0.054 (0.1) |
| Winners minus losers, February to December, % per month | 1.66 (6.7) | 1.93 (8.3) | 1.18 (2.6) | 1.34 (3.5) | 1.54 (2.3) | 1.32 (3.2) |
| Loss in January, % per January | 6.86 (3.5) | 5.27 (3.9) | 4.79 (2.9) | 6.30 (3.3) | 10.0 (3.5) | 5.85 (2.8) |
| Winners minus the average decile, % per month |  | 0.63 (4.3) | 0.46 (2.5) | 0.29 (1.8) | 0.74 (2.0) | 0.25 (1.5) |
| Average decile minus losers, % per month |  | 0.69 (3.9) | 0.22 (0.9) | 0.41 (1.3) | −0.39 (−0.4) | 0.48 (1.5) |
| Winners minus losers, stocks weighted by size, % per month |  | 1.64 (5.3) | 1.08 (2.9) | 0.84 (2.1) | 2.30 (2.4) | 0.70 (1.6) |

- Left after the sample: **53%** of the earlier size (95% interval 0% to 121%); the drop is 0.63, t = 1.45, p = 0.073.
- Half-life, if the decay was exponential from the end of the sample: 17.5 years (95% interval 0 to never).
- Most likely single break since the start of the sample: 2002-10, from 1.36 to 0.33, p = 0.312.
- An unchanged effect would have been found with probability 96%; the smallest effect found with 80% is 1.01.

![Winners minus losers in blocks of years](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. The design was public in commit `875fbf2` before the later data were opened on 2026-12-23. It changed 1 time(s) after that; see the deviations below.
<!-- /results -->

## The claim

Rank stocks by their return over the past 3 to 12 months, buy the best tenth and sell the worst tenth. Between 1965 and
1989 this earned about 1% per month, and 1.31% with a year of past returns. Part of the gain reverses in the two years
that follow, and in January the strategy loses.

## Reproduction

We use the ten portfolios of Kenneth French, ranked on the returns of months 12 to 2 before the holding month. The paper
holds for three months and does not skip a month; ours holds for one and skips one. The result is the same size, with
the same January pattern: a loss of 5.3% on average against 6.9% in the paper.

## After the sample

About half is left, but the answer is *inconclusive* rather than *decayed*: the interval for what is left runs from nothing
to more than the original effect. The reason is not a lack of data, since an unchanged effect would almost surely have
been found. It is that the average hides two opposite things.

Outside January the strategy still works: 1.34% per month, clearly above zero. The damage is done in January and in a few
violent months:

<!-- table worst_months -->
| Month | Winners % | Losers % | Winners minus losers % | Market, 24 months before % |
| --- | ---: | ---: | ---: | ---: |
| 1932-08 | 16.2 | 93.8 | −77.7 | −67.6 |
| 1932-07 | 12.6 | 74.9 | −62.4 | −74.7 |
| 2009-04 | −0.12 | 45.1 | −45.2 | −40.5 |
| 1939-09 | 7.92 | 52.3 | −44.4 | −21.9 |
| 2001-01 | −5.81 | 36.0 | −41.8 | 10.7 |
| 2009-03 | 5.47 | 44.7 | −39.2 | −44.8 |
| 1938-06 | 10.2 | 43.6 | −33.4 | −28.2 |
| 2020-04 | 14.7 | 46.8 | −32.2 | −0.69 |
<!-- /table -->

*Stocks weighted by size, 1927 to 2026. The two worst months ever were in 1932.*

Six of the eight came after a market that had fallen for two years. The losers are then the shares of companies close to
failure, and they multiply when the market turns. Daniel and Moskowitz
([2016](https://doi.org/10.1016/j.jfineco.2015.12.002)) study these crashes.

## Can it be traded?

Not in this form. About a third of each side is replaced every month. Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063)) put the cost at 0.65% per month; what remains cannot be told apart from zero.
Their number is an average over 1963 to 2013, so today's cost is probably lower. The fee for borrowing the losers is not
included and works the other way.

## Who pays

**In the authors' view** there are two candidates, and they say plainly that the paper "does not allow us to distinguish"
between them (p. 90). Either traders who chase past returns push prices too far, and lose when prices come back; or
investors react too slowly to news about the next few quarters, and those who sell a winner early or keep a loser pay.

**In the data** both sides contribute. Against the average decile, holders of losers gave up 0.69% per month in the sample and 0.41%
since; people who did not own the winners missed 0.63% and 0.29%. Since 1990 neither side alone is clearly above zero.

**Why they accept it.** Many investors sell winners to lock in a gain and hold losers to avoid admitting a loss. Grinblatt
and Han ([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) show that such holders slow down the price, and that a
measure of their unrealised gains explains momentum in US stocks. Hong, Lim and Stein
([2000](https://doi.org/10.1111/0022-1082.00206)) add that bad news travels slowly: momentum is stronger in stocks that few
analysts follow, above all among losers. These sellers and holders do not compare themselves with a strategy; they see
only their own gain or loss. *This is evidence from other papers, not from our data.*

**What changed.** The most likely single break is in October 2002, close to decimal prices and to the growth of funds that
trade such signals, but the test cannot confirm that there was a break at all (p = 0.31). A handful of months weighs as much
as any slow decline:

<!-- table without_crashes -->
| Months | Number | Winners minus losers % | t |
| --- | ---: | ---: | ---: |
| All months after the sample | 442 | 0.70 | 1.95 |
| Without January 2001 and March to May 2009 | 438 | 1.04 | 3.57 |
<!-- /table -->

About half of the fall comes from those four months, which we picked after seeing them. *Whether arbitrage or bad luck did the
rest remains open.*

## What Lean proves

[`Momentum.lean`](Momentum.lean) proves equation (3) of the paper, in its exact form for any number of stocks. In a
one-factor market the expected profit of a strategy that weights stocks by past returns has exactly three sources: stocks
that always earn more than others, a factor that repeats itself, and company news that prices absorb slowly. The paper drops a term
that vanishes as the number of stocks grows; the theorem keeps it. The second theorem is the step the authors argue from: without the
first two sources, a positive expected profit requires slow absorption of news.

It does not prove that stocks follow the model, nor which source is at work. That is what the tables are for.

## Deviations and limits

- **The strategy is similar, not identical** (see the reproduction). Table IV of the paper, used for January, holds for six months.
- **The later data were opened before.** The main effect and its cost were tested on 2026-12-23 in the old project, under
  the protocol of commit [`875fbf2`](../../legacy/config/research/protocol.toml). The January, side and size
  effects were added after that and are descriptions, not tests made in advance.
- **The portfolio is a paper portfolio.** Returns assume that every loser can be sold short at the closing price.
