# How much of stock momentum is really industry momentum?

Moskowitz and Grinblatt (1999), [Do Industries Explain Momentum?](https://doi.org/10.1111/0022-1082.00146), *Journal of Finance* 54(4), 1249–1290. We
found no legal open copy, only [a summary by AQR](https://www.aqr.com/Insights/Research/Journal-Article/Do-Industries-Explain-Momentum), and no code
by the authors. We use portfolios of Chen and Zimmermann, who publish [their own version](https://github.com/OpenSourceAP/CrossSection) of the signal.

> **Summary.** Buy the three industries that rose most over six months, short the three that fell most, and you get about the same small gain in all
> three periods since 1927: 0.30% a month before the paper's sample, 0.30% in it and 0.37% after it. The paper reports 0.43% and concludes that stock
> momentum is largely momentum of industries. We could not reproduce that, because our 0.30% in the paper's own years may be chance, and the
> conclusion fits the later years better than the sample, though with little certainty. After costs 0.17% a month is left since 1995, and luck alone
> could do that. The fast version, which ranks on one month and changes almost all its positions every month, went from 1.09% to 0.37%, and after
> costs it now loses 0.73%. The gain may come from investors who are slow to take in news about an industry, but that is a guess, since our numbers
> show no clear loser.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not reproduced** | **nothing to follow** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1963-07 to 1995-07 | 1963-07 to 1995-07 | 1927-06 to 1963-06 | 1995-08 to 2026-10 | 1995-08 to 1999-08 | 1999-09 to 2026-10 |
| **Best three minus worst three industries**, % per month | 0.43 (4.2)\* | 0.30 (1.7) | 0.30 (1.5) | 0.37 (2.3)\* | 0.58 (1.1) | 0.33 (1.8) |
| … the same after trading costs |  | 0.11 (0.6) | 0.11 (0.6) | 0.17 (1.1) | 0.39 (0.8) | 0.14 (0.8) |
| Best three minus middle three industries, % per month | 0.36 (4.4)\* | 0.23 (2.0) | 0.12 (1.0) | 0.27 (2.0) | 0.24 (0.9) | 0.27 (1.7) |
| Middle three minus worst three industries, % per month | 0.070 (1.0) | 0.067 (0.6) | 0.18 (1.5) | 0.099 (0.7) | 0.34 (0.8) | 0.062 (0.4) |
| Best minus worst industries of last month, held for a month, % per month | 1.05 (5.6)\* | 1.09 (5.7)\* | 0.77 (2.7)\* | 0.37 (2.0) | 0.52 (1.1) | 0.34 (1.8) |
| … the same after trading costs |  | 0.051 (0.3) | −0.29 (−0.9) | −0.73 (−3.8)\* | −0.58 (−1.1) | −0.75 (−3.8)\* |
| Part of stock momentum explained by industry momentum, % per month | 0.30 | 0.29 (1.7) | 0.40 (1.7) | 0.39 (2.3)\* | 0.41 (1.1) | 0.38 (1.8) |
| Industry momentum not explained by size, value and stock momentum, % per month | 0.20 (2.3)\* | −0.39 (−3.2)\* | −0.15 (−1.1) | 0.021 (0.1) | −0.20 (−0.4) | 0.039 (0.2) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **121%** of the effect is left (no interval, the effect in the sample is not clearly above zero). The drop is −0.064 (t = −0.27, p = 0.61).
- The estimate did not fall, so there is no half-life.
- Had nothing changed, the effect would have come out above zero with probability 44%. Had half of it gone, that would have shown as a drop with probability 15%. The smallest effect found with a probability of 80% is 0.46.
- If there was one sudden break, its most likely date is 2008-07, from 0.44 to 0.075 (p = 0.97, searched from 1966-09 to 2023-09).

![Best three minus worst three industries over time](results/effect.svg)

Data: 10 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Best three minus worst three industries*. The design was public in commit [`0c856f4`](https://github.com/SamoraDC/AlphaOnTrial/blob/0c856f44a9/papers/industry-momentum/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Stocks that rose over the past six months tend to do better in the next six. Moskowitz and Grinblatt ask whether that is about the companies or about
their industries. They buy the three best of 20 industries, short the three worst, and make 0.43% a month from July 1963 to July 1995, as much as with
single stocks (Table II). When they subtract from each stock the return of its industry, only 0.13% of stock momentum is left. If they are right, a
momentum portfolio is really a few bets on industries.

## Reproduction

We don't reach the paper's number. With Kenneth French's 17 industries the rule makes 0.30% a month in the sample, which is not clearly above zero. As
in the paper, though, most of the gain comes from the winners, and the version that ranks on one month and holds for one earns much more.

A lot depends on the list of industries ([table](results/divisions.csv)). The paper's 20 are not public, so we kept the 17 that had been fixed in the
old project. With about 15% of the industries on each side, as in the paper, the rule earns between 0.20% (10 industries) and 0.65% (49 industries).
With 30 or 49 the sample would have been clearly above zero (t = 3.2 and 3.4), and the list of 30 (0.53%) comes closer to the paper than our 17. But
anyone who picks them now has seen that, and before 1963 finer lists were not better.

The paper may also overstate its precision. Its t-value implies that monthly results swung by 1.98% (standard deviation). Ours swing by 3.10%, because
six overlapping rankings are nearly the same portfolio. Averaging each ranking over its own six months would give 1.72%, but it makes t-values too
large. That this happened in the paper is only a guess, since the authors write that they avoided it (p. 1258).

Of the split between stocks and industries we can confirm one half. Returns of single stocks are not public, so where the paper subtracts the return
of the industry, we use regressions. Take all stocks, sorted into fifths by past return. Our industry strategy explains 0.29% a month of their profit,
against 0.30% in the paper. But these fifths earn 0.80% and not 0.43%, which leaves 0.51% and not 0.13%. The other half doesn't come out. Beyond
French's factors for the market, size, value and momentum, the industry strategy loses 0.39% a month (t = −3.2), while the paper, which compares each
stock with similar ones, has a gain of 0.20% (1973 to 1995).

We changed this split in review, before the later data were opened but after we had seen the sample. At first it used the public sort by industry,
weighted by size, in which industries explain only 7.85% of stock momentum. But that sort skips a month and is held for one, and there the paper too
finds only 0.08% (t = 0.41) for industries (Table III, Panel B). Now we hold for six months without a gap, as the paper does. In sorts that weight
every stock equally, industries explain 39% to 60% (table below), against 70% in the paper.

## After the sample

The six-month rule went on as before. It made 0.30% a month from 1927 to 1963, 0.30% in the sample and 0.37% since August 1995 (t = 2.3). That they
agree so well is partly chance, because each of these averages may be off by 0.3 to 0.4 points either way. The verdict *nothing to follow* does not
mean that the gain has disappeared. It means that the 0.30% of the sample could be luck.

The later months alone are just above zero (interval 0.036% to 0.69%), and even that depends on how the error is computed. With another common formula
the [old project](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/data/research/results/papers.json) found t = 1.8 for the same gain. The
monthly swings hide a gain this small: a true 0.30% would have shown in these 31 years with a probability of only 44%. With 30 or 49 industries the
rule has made 0.54% and 0.51% since 1995. The article itself left no visible mark (0.58% before it, 0.33% since, neither clear).

The one-month rule did change. It lost two thirds of its gain, from 1.09% to 0.37%, and that is hardly due to chance (t = 2.8). But anything from
nothing to 78% may be left, so the verdict is *inconclusive*, and we can't say when it happened either. If the gain faded evenly from the end of the
sample, it halved about every 8 years, with anything from an immediate fall to 41 years possible. The likeliest single break is October 1986 (p =
0.06), inside the sample and long before the article.

The paper's answer to its own question fits the later months better than the sample, but it remains uncertain:

<!-- table split: Portfolios, Months, Stock momentum %, Explained %, Share explained, Left %, t of what is left, Not explained by stocks %, t of that -->
| Portfolios | Months | Stock momentum % | Explained % | Share explained | Left % | t of what is left | Not explained by stocks % | t of that |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| our strategy, held six months | In the sample | 0.80 | 0.29 | 36.3 | 0.51 | 2.44 | −0.071 | −0.59 |
| our strategy, held six months | After the sample | 0.50 | 0.39 | 77.9 | 0.11 | 0.37 | 0.17 | 0.96 |
| fifths by size, monthly | In the sample | 0.80 | 0.063 | 7.85 | 0.74 | 3.56 | −0.33 | −2.07 |
| fifths by size, monthly | After the sample | 0.50 | 0.40 | 79.5 | 0.10 | 0.35 | 0.18 | 0.92 |
| fifths, equal weights, monthly | In the sample | 0.64 | 0.25 | 39.1 | 0.39 | 1.90 | 0.12 | 0.87 |
| fifths, equal weights, monthly | After the sample | 0.86 | 0.54 | 63.0 | 0.32 | 0.91 | 0.24 | 1.24 |
| held six months, equal weights | In the sample | 0.54 | 0.32 | 59.9 | 0.22 | 0.96 | 0.11 | 0.95 |
| held six months, equal weights | After the sample | 0.92 | 0.56 | 60.9 | 0.36 | 0.83 | 0.23 | 1.07 |
<!-- /table -->

*Below our strategy: public sorts by a stock's own past return and by that of its industry. Last columns: compared with stocks alone. To December
2025.*

Weighted by size, industries explain 36% of stock momentum in the sample and 78% later. The part that they do not explain fell from 0.51% to 0.11% a
month, but its error is about 0.3, so the old value may still be true. The share also grew because the whole shrank, from 0.80% to 0.50%. With equal
weights stock momentum rose instead, and in the last sort industries explain 60% in both periods. So the 78% rests on sorts by size.

From the other side, the industry rule adds nothing that we can see. Beyond market, size, value and stock momentum it earned −0.39% in the sample and
0.021% since (interval −0.34% to 0.38%). An investor who holds a fund of stock momentum probably owns this bet already.

## Can it be traded?

Since 1995 the slow rule and the fast one have made the same before costs, 0.37% a month. The difference is how much they trade for each dollar on a
side: 0.56 dollars a month for the six-month rule, 3.2 for the one-month rule. The slow one keeps 0.17% after costs (interval −0.16% to 0.51%), and
with that we can't show a profit. Its gain is only just clear before costs, and they take half of it. The fast one clearly loses, 0.73% a month (t =
−3.8).

We charge 0.34% for every dollar bought or sold. This comes from the 1.22% a month that Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063), Table 3) find for a strategy that replaces 90.1% of both sides every month. It is an average of 1963 to
2013 and probably too high for today, but it leaves out fees for borrowing shares and the price impact of large orders. The authors put the break-even
cost at about 0.75% (p. 1272). Most of the money is in large companies. How much money the rule can hold, and how it does with sector funds, we did
not measure.

## Who pays

Our numbers don't show a clear loser. If anyone pays for the six-month rule, it is mostly investors who don't own the strong industries, which beat
the middle ones by 0.23% a month in the sample and 0.27% since (t = 2.0, just short of clear). Owners of weak industries gave up 0.067% and 0.099%,
which may be luck. With the one-month rule it is the follower who pays: 1.09% a month in assumed costs.

The authors name nobody either. One of their conjectures is fashion: "investors may simply herd toward (away from) these hot (cold) industries and
sectors, causing price pressure that could create return persistence" (p. 1287). They also mention investors who are slow to change their mind, news
that travels from leading to smaller companies, and a reward for real risk, in which case nobody is fooled.

Our hypothesis is that the investors who pay are simply slow, and that 0.37% a month is too little to notice. Two papers fit this (we read only the
abstracts). Hou ([2007](https://doi.org/10.1093/revfin/hhm003)) finds that small companies follow the large ones of their industry, mostly because bad
news is taken in slowly. Hoberg and Phillips ([2018](https://doi.org/10.1017/S0022109018000479)) find "only small, short-lived momentum profits" with
the industry codes everybody can see, and larger ones with links hidden in company reports. A rival view needs no slow investor: Arnott and others
([draft of 2018](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2018/03/Juhani.pdf)) trace industry momentum to factors such as size
and value that keep going. Rivals could trade the gain away, but according to the authors they bet less than they could, because the bet is badly
spread and "far from an arbitrage" (p. 1251).

For the six-month rule there is no loss to explain. For the one-month rule, part of the old gain was probably luck, since the best rule of a large
table (the paper's Table III) tends to look too good. But it earned 0.77% before 1963 as well. Readers of this article can't be the cause if the break
was in 1986, though that date is uncertain. Our own hypothesis is that industry news is absorbed faster now. Arnott and others also see almost no gain
beyond common factors from 2000 to 2016 (p. 14).

Two events fall into the later years, and neither is shown to be a cause. Since 22 December 1998 [exchange-traded sector
funds](https://www.ssga.com/us/en/intermediary/etfs/state-street-technology-select-sector-spdr-etf-xlk) let a trader buy a whole industry in one
trade. And until June 2002 Morningstar's ratings sent savers' money into whatever style had just done well. Ben-David and others
([2024](https://doi.org/10.1017/S0022109023000959), pp. 3063–3064) find that momentum in US stocks fell sharply once this ended, and industry momentum
is on their list. That fits the fall of stock momentum weighted by size, but neither our steady six-month rule nor a break in 1986. Prices alone can't
tell us which of these explanations is right.

## What Lean proves

Stock momentum splits into two parts without a remainder. Take a strategy that holds each stock in proportion to its past return minus the average. In
every month its profit is exactly the sum of industry momentum and of a strategy that compares stocks only inside their industry.
[`IndustryMomentum.lean`](IndustryMomentum.lean) proves this along equations (4) to (6) of the paper, with one factor. Whatever happens to a whole
industry cancels in the second part. That part earns from three sources: expected returns that differ inside industries, sensitivities to the market
that differ inside industries (if the market repeats itself), and company news that prices absorb slowly. Without the first two, all of momentum is
momentum of industries if, and only if, prices on average neither lag behind company news nor overdo it. The proof assumes that news of one company
says nothing about the later return of another in its industry. Hou's finding contradicts that, so the second part is not a clean measure of slow
news.

After costs, slowness decides. A rule that holds every ranking for h months trades at most 4/h dollars a month for each dollar on a side, plus what
prices moved, whatever it ranks ([`IndustryMomentumOutcome.lean`](IndustryMomentumOutcome.lean)). It pays exactly when these trades cost less than it
gains, so a longer holding helps if the gain lasts that long. That it lasts is measured and not proved. After the sample both rules gained 0.37%, and
the trades of the fast one cost almost three times that, those of the slow one half. So with a weak signal, first ask how long it can be held. Even
the slow rule needs over a hundred years at this pace to show that what is left after costs is not luck. The proof takes a fixed cost per dollar,
which large orders break.

The last theorem says where a fall must be. If industry momentum did not fall, at least all that stock momentum lost was lost inside industries, and
the same holds for a split by regression like ours. In our split by size the industry part grew and the rest shrank. But these are averages of the
months we saw, and they don't show that the rest truly shrank.

## Deviations and limits

- Known before the design: the main result. The old project had tested it with the same cost on 2026-12-23
  ([protocol](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml)). The other effects were chosen after that.
  [Publication decay](../publication-decay/README.md) had opened both public sorts, and [Momentum](../momentum/README.md) had opened similar
  portfolios. Novy-Marx and Velikov report the one-month rule until 2013: 0.93% before and −0.29% after costs.
- We use 17 industries instead of 20. With a finer list the sample would have been clearly above zero (see the reproduction).
- The split rests on regressions, where the paper subtracts the return of the industry from that of each stock, and we changed it after seeing the
  sample.
- Two studies here are close to this one. In [short-term reversal](../short-term-reversal/README.md) single stocks turned back after one month, while
  industries went on, and [triple momentum](../triple-momentum/README.md) joins the momentum of prices with that of sales and earnings.
