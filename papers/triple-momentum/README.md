# Do three kinds of momentum together earn more than the sum of their parts?

Chen, Chen, Hsin and Lee (2014), [Does revenue momentum drive or ride earnings or price momentum?](https://doi.org/10.1016/j.jbankfin.2013.09.021),
*Journal of Banking & Finance* 38, 166–185. We read the journal version ([open copy](https://ir.lib.nycu.edu.tw/handle/11536/23670) at the university
of one of the authors). We found no code by the authors.

> **Summary.** The paper combines three signals about a stock: sales above expectations, earnings above expectations and a price that has risen over
> the last six months. It says that none of them makes another one unnecessary. We reproduced the average of the three strategies (0.58% a month;
> 0.59% in the paper), but we could not test stocks that pass all three signals at once, because the data for this are not free. From 2010 to 2025 the
> average still earned 0.52% a month before costs, although the earnings signal lost about two thirds of its gain; when only stocks above 5 dollars
> are held, as in the paper, the average fell by about half. We cannot show a profit for a trader: with stocks weighted by company size, the gain is
> 0.17% a month before costs and −0.35% after historical costs, which are probably too high for today. The payer may be the private investor who sells
> on good news and buys on bad news; this is a hypothesis taken from other studies.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **still positive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1974-01 to 2009-12 | 1974-01 to 2009-12 | 2010-01 to 2025-12 | 2010-01 to 2014-01 | 2014-02 to 2025-12 |
| **The three strategies in equal parts**, % per month | 0.59 | 0.58 (4.4)\* | 0.52 (3.4)\* | 0.42 (4.6)\* | 0.55 (2.7)\* |
| Best minus worst fifth by revenue surprise, % per month | 0.47 (4.4)\* | 0.61 (6.1)\* | 0.43 (2.4)\* | 0.67 (4.3)\* | 0.35 (1.5) |
| Best minus worst fifth by earnings surprise, % per month | 0.58 (8.2)\* | 0.62 (6.1)\* | 0.22 (2.5)\* | 0.35 (4.0)\* | 0.17 (1.5) |
| Best minus worst fifth by return of the last six months, % per month | 0.72 (3.4)\* | 0.51 (1.8) | 0.91 (3.2)\* | 0.24 (0.8) | 1.13 (3.3)\* |
| What revenue earns beyond the other two, % per month |  | 0.20 (2.4)\* | 0.19 (1.3) | 0.38 (2.6)\* | 0.13 (0.7) |
| The three in equal parts, stocks weighted by size, % per month |  | 0.22 (1.6) | 0.17 (0.9) | 0.092 (0.5) | 0.20 (0.7) |
| … the same after trading costs |  | −0.31 (−2.3)\* | −0.35 (−1.8) | −0.43 (−2.4) | −0.32 (−1.2) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **90%** of the effect in the sample (95% interval 33% to 195%). The drop is 0.058 (t = 0.29, p = 0.39).
- Half-life, if it decayed exponentially from the end of the sample: 51.3 years (95% interval: 3.95 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 94%; the smallest effect that would be found with a probability of 80% is 0.46. If half of the effect were lost, this would show as a drop with probability 41%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2008-07, from 0.68 to 0.33, p = 0.64 (searched from 1979-04 to 2020-10).

![The three strategies in equal parts over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. The design was public in commit `bbc0532` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

When a company sells more or earns more than expected, or when its stock has risen for half a year, the stock earns more than usual afterwards. From
1974 to 2009 the fifth of US stocks with the best news beat the fifth with the worst by 0.47% a month for sales (*revenue*), 0.58% for *earnings* and
0.72% for *price* (Table 8). None of the three makes another one unnecessary. The stocks that are best in all three beat those that are worst in all
three by 1.44% a month. The authors conclude that "the market does not only underestimate the individual information but also the joint implications
of multiple information on firm performance" (p. 168).

## Reproduction

The data on prices and accounts that the paper uses are not free. But Chen and Zimmermann publish the returns of portfolios for the same three signals
([Open Source Asset Pricing](https://www.openassetpricing.com/)). They sort by one signal at a time, so we cannot get the returns of the few stocks
that pass all three sorts at once. We hold the three strategies side by side, a third of the capital in each. In the paper their average is 0.59% a
month, here it is 0.58% (t = 4.4): *reproduced*. (The t-value is an average divided by its uncertainty; above about two, luck alone is an unlikely
explanation.) The parts match less well: revenue earns 0.61% instead of 0.47%, and price, with 0.51% instead of 0.72%, is *not reproduced* on its own
(t = 1.8). Two differences pull in opposite directions. Most of our portfolios are renewed every month, while those of the paper are held for six
months. If ours are renewed twice a year, they earn 0.43%, and once a year 0.34% ([table](results/holding.csv), where earnings and price are sorted
into tenths, not fifths). And our price strategy also holds the cheapest stocks, which matters: sorted into tenths, it earns 1.43% with a lower limit
of 5 dollars for the price and 0.54% without.

**Is there a joint mistake?** That would mean that investors misjudge the signals together, and not only each one by itself. *The size of the gain
from crossing all three signals cannot show it; at most, a gap between this gain and the sum of the averaged parts can.* When the other two signals
stay the same, revenue earns 0.28%, earnings 0.43% and price 0.66% (Table 6). If every signal simply adds its part, the stocks that are best in all
three beat the worst by the sum, 1.37%. The paper found 1.44%, hardly more. (Table 6 is the only one of these tables that also holds size and last
month's return the same.) The three single strategies add up to more, 1.77%, since good news in one signal often comes with good news in the others.
*Table 7 does show something:* price momentum is larger when the company news agrees. It earns 1.08% a month among stocks with the best revenue news
and 0.34% among those with the worst, which the authors call significant (p. 175). Among stocks with the best and the worst earnings news it earns
0.92% and 0.45%, but the paper gives no test of this difference. The table also prints the single cells, and from them we compute 0.22% instead of
0.45%; momentum is still larger after the better news. Revenue and earnings do not clearly strengthen each other ([table](results/together.csv)).

**Which companies is it about?** In the paper's own years, two of the three gains came mostly from small companies. Weighted by size, revenue earns
−0.056%, earnings 0.13% and price 0.57%. In tenths of stocks above 5 dollars, the paper has 0.61%, 0.71% and 0.93% (Table 4); we have 0.39% (fifths),
0.70% and 1.43%.

## After the sample

**The three together are still alive before costs, when every stock counts the same.** From 2010 to 2025 they earned 0.52% a month (t = 3.4), nine
tenths of what they earned before. The verdict is *still positive* and not *holds*: the interval for what is left runs from 33% to 195%, so a loss of
half is not excluded, and these years would have shown it with a probability of only 41%. No fall at publication is visible: the three earned 0.42% a
month from 2010 until publication and 0.55% since. Each signal had already had a paper of its own (1984, 1993 and 2006 in our list of [212
signals](../publication-decay/SIGNALS.md)).

**Inside the mix the parts moved apart** ([five-year blocks](results/periods.csv)).

- *Earnings* fell from 0.62% to 0.22% (*decayed*), the only change that is hard to explain by chance (t = 3.0). A steady decline of this size would
  halve the gain every 4.2 years, but the decline was not steady. The most likely break is in July 2008: 0.71% before it, 0.083% after it (p = 0.001).
  In the last five years of the paper the gain was already only 0.049%. Then came 0.32% in 2010 to 2014, −0.094% in 2015 to 2019 and 0.39% in 2020 to
  2025.
- *Revenue* fell from 0.61% to 0.43%, which may be chance. Since publication it has earned 0.35% (t = 1.5).
- *Price* rose from 0.51% to 0.91%. It was not clearly above zero in the sample, so its verdict is *nothing to follow*, and the rise may be chance.
  Much of it comes from 2020 to 2025, when price earned 1.63%. The three together earned 0.26% in 2015 to 2019 and 0.79% since; neither number is
  clearly above zero by itself.

**Does each signal still add something?** In the paper each of them does. For earnings this is no longer shown: what it earns beyond the other two
fell from 0.33% to −0.020% ([table](results/apart.csv)). Revenue still adds 0.19%, about as much as before, but no longer clearly above zero (t =
1.3): *inconclusive*, which is not *gone*.

**The answer depends on which stocks are held.** The "nine tenths" above belong to the first row of this table. With a lower limit of 5 dollars for
the price, as in the paper, the gain fell by about half. We did not test this fall separately:

<!-- table versions: Stocks, Three %, t, Later: Revenue %, Later: Earnings %, Later: Price %, Later: Three %, Later: t -->
| Stocks | Three % | t | Later: Revenue % | Later: Earnings % | Later: Price % | Later: Three % | Later: t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| fifths, every stock counts the same, as in the paper | 0.58 | 4.44 | 0.43 | 0.22 | 0.91 | 0.52 | 3.40 |
| fifths, weighted by size | 0.22 | 1.62 | 0.14 | 0.085 | 0.29 | 0.17 | 0.92 |
| tenths, only stocks above 5 dollars | 0.84 | 5.84 | 0.29 | 0.20 | 0.69 | 0.39 | 2.73 |
| tenths, without the smallest fifth of the NYSE | 0.50 | 3.00 | 0.26 | 0.040 | 0.74 | 0.35 | 2.34 |
| tenths, only the NYSE | 0.42 | 2.20 | 0.27 | 0.084 | 1.12 | 0.49 | 2.93 |
<!-- /table -->
*Percent a month before costs; "Later" is 2010 to 2025. In the last three rows earnings and price are in tenths. In all rows but the second every
stock counts the same.*

Without companies as small as the smallest fifth of those on the New York Stock Exchange (NYSE), the three still earn 0.35%, so not all of the gain
comes from the tiniest companies. The gain of earnings seems to come from them: without them 0.040% is left. If the portfolios are renewed only once a
year, the three earn 0.31%, about as much as in the sample, but this is no longer clearly above zero (t = 1.4).

## Can it be traded?

A profit is not shown. The version that can be traded weights stocks by size. It earns 0.17% a month before costs (t = 0.9), and the three strategies
cost 0.52% on average. What is left is −0.35% (t = −1.8), much as in the paper's own years (−0.31%); the interval ends at 0.063%. The first reason is
that the gain is small, and not clearly above zero even before costs. The second is the amount of trading: every month about a third of the stocks
bought and about a third of those sold short are replaced ([Novy-Marx and Velikov](https://doi.org/10.1093/rfs/hhv063), Table 3; [copy of
2015](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf)).

These costs are probably too high for today. They are averages of the years up to 2013 for strategies that sort into tenths, and the same authors show
that costs fell strongly after US exchanges began to quote prices in cents in 2001. But their more patient way of trading still costs 0.32% for
earnings and 0.35% for price (Table 6 of the copy). With equal weights the gain is 0.52%, no more than the trading costs of the version weighted by
size, and stocks of small companies cost more to trade. The fee for borrowing the stocks sold short comes on top. We did not measure how much money
the strategy could hold.

## Who pays

**In the authors' view** a "conservatism bias" may be at work: "investors underweight new information in updating their prior beliefs" (p. 176), most
of all when price or company news is good (p. 178). They do not say which investors. We add that slow investors sell too early after good news and too
late after bad.

**In the data** we see where, not who: the gain looks weaker when large companies have more weight. Our tables do not split the two sides of the
spread. In the file of the [212 signals](../publication-decay/results/signals.csv), with other years for each signal (1987 to 2003, 1974 to 1981, 1964
to 1989), the stocks sold short brought 55% of the gain for revenue, 47% for earnings and 68% for price. So roughly half or more was paid by those who
held stocks with bad news.

**Why they accept it.** The best candidate is the private investor. Luo, Ravina, Sammon and Viceira ([version of
2022](https://conference.nber.org/conf_papers/f171631/f171631.pdf)) follow almost 3 million US brokerage accounts from 2010 to 2014. Many owners sell
after very good earnings and others buy after very bad ones, perhaps believing that the market exaggerates. Momentum appears only in the two fifths of
stocks where private trading is strongest, and more in small companies. Each person holds only a few companies and sees few such surprises, and so
hardly learns what the habit costs. Professionals may pay too: with data on funds, Frazzini ([2006](https://doi.org/10.1111/j.1540-6261.2006.00896.x))
finds that a price drifts further in the direction of the news when the news is good and the holders have a gain, or when it is bad and they have a
loss. *This is evidence from other papers; that these people pay for our spread is a hypothesis.* Part of the gain of price momentum may be a reward
for the risk of its [crashes](../momentum).

**What changed**

- *Earnings news is absorbed faster.* Martineau ([2022](https://doi.org/10.1561/104.00000122),
  [draft](https://cfr.ivo-welch.info/published/papers/martineau2021rest.pdf)) first measures news against analysts' forecasts. By this measure prices
  no longer drift, that is, move further in the direction of the news, in the 60 days after it: since 2006 in all but the smallest companies, and
  since 2016 in those too. One reason that Martineau names is fast traders who change their quotes at once. Our signal instead compares earnings with
  the year before. By that measure Martineau finds a drift outside the smallest companies only before 1990, and for the smallest a drift of a few
  days. Our 0.040% without the smallest fifth agrees with this. Our break in 2008 fits the results of the first measure better than those of the
  second. Our 0.39% since 2020, after the end of Martineau's data, fits neither. The question is open: two papers of 2025 still see the drift, and
  Subrahmanyam answers that this comes mostly from the tiniest companies
  ([summary](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again)).
- *Trading became cheap.* After US exchanges began to quote prices in cents in 2001, well-known strategies lost about half of their gain. Chordia,
  Subrahmanyam and Tong ([2014](https://doi.org/10.1016/j.jacceco.2014.06.001)) link this to hedge funds, short selling and turnover. *That this also
  explains our three strategies is a hypothesis.*
- *Private investors* were moving away from single stocks until 2014, and Luo and co-authors expected weaker momentum unless the private investors who
  arrived during the pandemic stayed. Price momentum was strong after 2020. *A coincidence in time, not a shown cause.*

**What our numbers can separate.** *Luck* alone hardly explains why the gain of earnings fell, though it may be part of the reason. *Readers of this
paper* hardly explain it either: the most likely break came before it. We cannot tell *investors who knew older papers* from *cheaper trading*, a
*loser who left* or a *risk* that pays less. For revenue and price, luck alone would be enough.

## What Lean proves

[`TripleMomentum.lean`](TripleMomentum.lean) asks which numbers can show that signals act jointly. Points 1 and 3 hold for any returns.

1. The size of the crossed return cannot. The crossed return is what the stocks best in all three signals earn beyond those worst in all three. It is
   always the sum of three parts, one for each signal, measured among the best and the worst of the other two.
2. Returns that rise with each signal do not show it either. The paper takes this pattern as evidence (p. 168); it also appears if each signal adds
   its own part and each part rises with its signal.
3. The signals act jointly exactly when the gain of one depends on the level of another. A gap between the crossed return and the sum of the averaged
   parts shows it too, but the absence of a gap excludes nothing. In the paper the gain of price depends much on the company news (1.08% against 0.34%
   by revenue news, 0.92% against 0.45% by earnings news, or 0.22% from the single cells), while the gap is small.

This leaves open whether this dependence is chance (the authors call only the one on revenue news significant), whether the third signal produces it
(Table 7 does not hold that signal the same), and whether a joint effect is a *mistake*, a reward for risk, or a sign that stocks best in both signals
belong to smaller companies.

**What went wrong.** [`TripleMomentumOutcome.lean`](TripleMomentumOutcome.lean) looks at strategies side by side. Mixing itself makes no profit; it
can only save the cost of trades that cancel between the strategies. Some division of the capital pays exactly when one strategy alone would, with the
same share of its costs saved. With stocks weighted by size, none does: they earn 0.14%, 0.085% and 0.29% against costs of 0.46%, 0.46% and 0.65%. Any
mix would have needed more than 54.7% of the costs to fall away, equal parts about two thirds. One more signal lowers the average exactly when it
earns less than the average of those already there, as earnings now does. The numbers are averages with large errors and the costs are historical:
nothing is proved about the true return, today's cost or stocks that pass all three sorts, because holding those is not a mix of the three strategies.

## Deviations and limits

- **Side by side, not crossed.** Our later data can say whether the three signals still work, not whether they still strengthen each other, as Table 7
  found.
- **Other portfolios.** Revenue and earnings are sorted anew each month and price every three months. Only our earnings strategy leaves out stocks
  below 5 dollars, while the paper always does. The paper also leaves out transport, utilities and finance, and it keeps only stocks with twelve more
  months of returns (p. 168), which nobody could know in advance. No public file follows all these rules; we took the one with the same fifths and
  equal weights. In the paper's data and in ours, the accounts contain later corrections.
- **Costs** are averages for tenths weighted by size, from 1963 or 1973 to 2013: 0.65% a month for price (measured on a sort by the return of the last
  year) and 0.46% for earnings, which we also use for revenue. Trades that would cancel between the three strategies are charged all the same.
- **"What revenue earns beyond the other two"** is the intercept of a regression over months, not the 0.28% of the paper, which compares stocks with
  each other (Table 6).
- **Known when the design was written:** the study of [212 signals](../publication-decay) here had shown each signal after its own first study:
  revenue 0.41% a month after 2003, earnings 0.44% after 1981, price 0.85% after 1989; weighted by size 0.12%, −0.02% and 1.33%; its file also has
  averages after costs. The study of [momentum](../momentum) had shown later returns too. These months overlap with our test; the three together, and
  the years after 2009 by themselves, had not been computed.
- **What could overturn this.** With a third of the historical costs the version by size would break even. Stocks that pass all three sorts may earn
  more; public data cannot show it. The later average depends strongly on the years since 2020, and with a limit of 5 dollars only about half is left.
