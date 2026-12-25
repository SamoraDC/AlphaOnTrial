# How much of the momentum of stocks is momentum of their industries?

Moskowitz and Grinblatt (1999), [Do Industries Explain Momentum?](https://doi.org/10.1111/0022-1082.00146), *Journal of Finance* 54(4), 1249–1290. We
found no legal open copy, only [a summary by AQR](https://www.aqr.com/Insights/Research/Journal-Article/Do-Industries-Explain-Momentum), and no code
of the authors. We use portfolios of Chen and Zimmermann, who publish [their own version](https://github.com/OpenSourceAP/CrossSection) of the signal.

> **Summary.** The paper buys the three industries that rose most in six months, sells the three that fell most, and gains 0.43% a month. It concludes
> that the momentum of stocks (past winners go on winning) is largely momentum of their industries. With public data we find 0.30% a month in the
> period of the paper, a gain that cannot be told from chance, so the result is not reproduced. The gain is almost the same in all three periods since
> 1927 and was 0.37% after the sample (1995–2026). After costs 0.17% is left: a profit is not shown. The gain of the fast version, which changes
> almost all its positions each month, fell from 1.09% to 0.37%, and after costs it loses 0.73% a month. The payers may be people who react slowly to
> the news of an industry, but this is a hypothesis: our numbers show no clear loser.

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **121%** of the effect in the sample (no interval, the effect in the sample is not clearly above zero). The drop is −0.064 (t = −0.27, p = 0.61).
- Half-life, if it decayed exponentially from the end of the sample: none, the estimate did not fall.
- What these data can show: an unchanged effect would come out above zero with probability 44%; the smallest effect that would be found with a probability of 80% is 0.46. If half of the effect were lost, this would show as a drop with probability 15%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2008-07, from 0.44 to 0.075, p = 0.97 (searched from 1966-09 to 2023-09).

![Best three minus worst three industries over time](results/effect.svg)

Data: 10 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Best three minus worst three industries*. The design was public in commit `0c856f4` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Stocks that rose in the past six months tend to do better in the next six. Is it the company or its industry? The authors buy the three best and sell
the three worst of 20 industries and earn 0.43% per month from July 1963 to July 1995, as much as with single stocks (Table II). Once the return of
its industry is subtracted from that of each stock, 0.13% is left. If they are right, momentum is a few bets on industries.

## Reproduction

**The strategy: weaker here.** With the 17 industries of Kenneth French we find 0.30% per month, not clearly above zero. As in the paper, most of it
comes from the winners, and the version that ranks on one month and holds for one month earns much more. The list of industries matters a lot: with
about 15% of the industries on each side, as in the paper, the rule earns between 0.20% (10 industries) and 0.65% (49 industries, t = 3.4). The
paper's 20 are not public. We keep the 17 that were fixed in the old project, although the list of 30 (0.53%) comes closer to the paper's result.

**The precision: perhaps overstated in the paper.** Its t-value, the average divided by its error, implies that monthly results swung by 1.98%
(standard deviation). Ours swing by 3.10%, because six overlapping rankings are nearly the same portfolio. Averaging each ranking over its own six
months gives 1.72%, but makes t-values too large. *This is a guess*: the authors write that they avoided it (p. 1258).

**The split: one half confirmed, the other not.** Returns of single stocks are not public, so we use regressions, which estimate how much of one
return goes together with another. First we take all stocks, sorted into fifths by past return: our industry strategy explains 0.29% a month of their
profit, against 0.30% in the paper. But these fifths earn 0.80%, not 0.43%, and 0.51% is left, not 0.13%. Second, we compare the industry strategy
with French's factors for the market, size, value and momentum. What these leave unexplained is not a gain but a loss of 0.39% (t = −3.2). The paper
has a gain of 0.20% (1973 to 1995) after comparing each stock with similar ones.

In sorts that weight every stock equally, industries explain 39% to 60% (table below), against 70% in the paper. In the public sort weighted by size
they explain 7.85%, but this sort skips a month and is held for one, and there the paper too finds only 0.08% (t = 0.41) for industries (Table III,
Panel B).

## After the sample

**The six-month rule earned about the same small gain in all three periods:** 0.30% a month from 1927 to 1963, 0.30% in the sample and 0.37% since
August 1995 (t = 2.3). Each average may be off by 0.3 to 0.4 points either way, so it is partly chance that they agree so well. *Nothing to follow*
does not mean that the gain has disappeared. It means that the 0.30% of the sample could be luck.

The later months alone are just above zero (interval 0.036% to 0.69%), but that depends on how the error is computed: with another common formula the
[old project](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/data/research/results/papers.json) found t = 1.8 for the same gain. Monthly
swings hide a gain this small: a true 0.30% would have shown in these 31 years with a probability of only 44%, the loss of half of it with 15%.
Publication left no visible mark (0.58% before it, 0.33% since, neither clear).

**The one-month rule lost two thirds**, from 1.09% to 0.37% (t = 2.0). The drop is hardly due to chance (t = 2.8), but anything from nothing to 78%
may be left, so it is *inconclusive*. How fast it went is unclear too. If it faded evenly from the end of the sample, it halved about every 8 years,
but anything from an immediate fall to 41 years is possible. The likeliest single break, however, is October 1986 (p = 0.06), inside the sample and
long before the article.

**The paper's answer to its title question fits the later months better than the sample, but it is uncertain:**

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
month, but with an error of about 0.3 the old value may still be true. The share also grew because the whole shrank, from 0.80% to 0.50%. With equal
weights stock momentum rose, and in the last sort industries explain 60% in both periods. The other way round, no separate gain is seen: beyond
market, size, value and stock momentum the industry rule earned −0.39% in the sample and 0.021% since (t = 0.1, interval −0.34% to 0.38%). Whoever
holds a fund of stock momentum probably owns this bet already.

## Can it be traded?

**A profit is not shown.** After costs the six-month rule leaves 0.17% a month (t = 1.1, interval −0.16% to 0.51%). The effect is small: even before
costs it is only just clear, and costs take half of it. The one-month rule loses 0.73% (t = −3.8): it gains as much, but trades 3.2 dollars a month
for each dollar on a side instead of 0.56.

We take 0.34% for every dollar bought or sold, from the 1.22% per month that Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063), Table
3) find for a strategy that replaces 90.1% of both sides every month. This average of 1963 to 2013 is probably too high for today, but leaves out fees
for borrowing shares and the price impact of large orders. The authors put the break-even cost at about 0.75% (p. 1272). Most of the money is in large
companies; we measured neither how much money the rule can hold nor how it does with sector funds.

## Who pays

**In the authors' view** nobody is named. One conjecture is fashion: "investors may simply herd toward (away from) these hot (cold) industries and
sectors, causing price pressure that could create return persistence" (p. 1287). Others: investors slow to change their mind, news that travels from
leading to smaller companies, or a reward for real risk, and then nobody is fooled.

**In the data** no loser is clearly seen. If somebody pays, it is mostly those who do not own the strong industries: these industries beat the middle
ones by 0.23% a month in the sample and 0.27% since (t = 2.0, just short of clear). Owners of weak industries gave up 0.067% and 0.099%, which may be
luck. With the one-month rule it is the follower who pays: 1.09% a month in assumed costs.

**Why they accept it.** *Hypothesis:* they are slow, and 0.37% a month is too little to notice. Evidence: Hou
([2007](https://doi.org/10.1093/revfin/hhm003), abstract) finds that small companies follow the large ones of their industry, mostly because bad news
is taken in slowly. Hoberg and Phillips ([2018](https://doi.org/10.1017/S0022109018000479), abstract) find "only small, short-lived momentum profits"
with the industry codes everybody can see, and larger ones with links hidden in company reports. A rival view needs no slow investor: Arnott and
others ([draft of 2018](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2018/03/Juhani.pdf)) trace industry momentum to factors such as
size and value that keep going. Rivals bet less than they could, say the authors, because the bet is badly spread and "far from an arbitrage"
(p. 1251).

**What changed.** The six-month rule shows no loss to explain. For the one-month rule there are four possible sources:

- *Luck of the sample:* probably partly: the best rule of a large table (the paper's Table III) tends to look too good. But it earned 0.77% before
  1963, too.
- *Investors who learned of it:* not from this article, if the break was in 1986; that date is uncertain. That industry news is absorbed faster now is
  *our hypothesis*. Arnott and others also see almost no gain beyond common factors from 2000 to 2016 (p. 14).
- *Products and costs:* since 22 December 1998 [exchange-traded sector
  funds](https://www.ssga.com/us/en/intermediary/etfs/state-street-technology-select-sector-spdr-etf-xlk) buy a whole industry in one trade. *A
  coincidence in time, not a shown cause.*
- *A payer who went away:* until June 2002 Morningstar's ratings sent savers' money into whatever style had just done well. Ben-David and others
  ([2024](https://doi.org/10.1017/S0022109023000959), pp. 3063–3064) find that momentum in US stocks fell sharply once this ended; industry momentum
  is on their list. This fits the fall of stock momentum weighted by size, but neither our steady six-month rule nor a break in 1986.

Our prices say something about luck and about readers of the article. They cannot tell the other sources apart.

## What Lean proves

[`IndustryMomentum.lean`](IndustryMomentum.lean) follows equations (4) to (6) with one factor, for a strategy that holds each stock in proportion to
its past return minus the average. First, its profit is in every month exactly the sum of two parts: industry momentum, and a strategy that compares
stocks only inside an industry. Second, whatever happens to a whole industry cancels in that second part. That part earns from expected returns that
differ inside industries, from sensitivities to the market that differ inside industries (if the market repeats itself), and from company news that
prices absorb slowly. Third, without the first two sources, all of momentum is momentum of industries exactly when prices neither lag behind company
news nor overdo it, on average. It assumes that news of one company says nothing about the later return of another in its industry. Hou's finding
contradicts that, so the second part is not a clean measure of slow news.

**What went wrong.** [`IndustryMomentumOutcome.lean`](IndustryMomentumOutcome.lean): slowness decides. A rule that holds every ranking for h months
trades at most 4/h dollars a month for each dollar on a side, plus what prices moved, whatever it ranks. It pays exactly when these trades cost less
than it gains, so a longer holding helps if the gain lasts that long. That it lasts is measured, not proved: after the sample both rules gained 0.37%;
the trades of the fast one cost almost three times that, those of the slow one half. For a trader: with a weak signal, first ask how long it can be
held. At this pace the slow rule needs over a hundred years to show that what is left after costs is not luck. The proof takes a fixed cost per
dollar, which large orders break.

The last theorem says where a fall must be: if industry momentum did not fall, all that stock momentum lost was lost inside industries. The file
proves the same for a split by regression, which is what we measured. By size the industry part went from 0.29% to 0.39%, the rest from 0.51% to
0.11%. These are averages of the months we saw; that the rest truly shrank is not shown.

## Deviations and limits

- **What could overturn this page.** The list of industries ([table](results/divisions.csv)): with 30 or 49 the sample would have been clearly above
  zero (t = 3.2 and 3.4), and since 1995 they earned 0.54% and 0.51%. But whoever picks them now has seen that, and before 1963 finer lists were not
  better. The share of 78% rests on sorts by size.
- **Similar, not the same.** 17 industries instead of 20, and regressions where the paper subtracts the return of the industry from that of each
  stock.
- **The split was changed by the second reader** before the opening but after seeing the sample, from the public sort by size to six months of holding
  without a gap, as in the paper.
- **Later data were known.** The old project tested the main effect with the same cost on 2026-12-23
  ([protocol](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml)). The other effects were chosen after that.
  [Publication decay](../publication-decay/README.md) had opened both public sorts, and [Momentum](../momentum/README.md) had opened similar
  portfolios. Novy-Marx and Velikov report the one-month rule until 2013: 0.93% before and −0.29% after costs.
- **Neighbours.** [Short-term reversal](../short-term-reversal/README.md): after one month single stocks turned back, while industries went on.
  [Triple momentum](../triple-momentum/README.md) joins the momentum of prices with that of sales and earnings.
