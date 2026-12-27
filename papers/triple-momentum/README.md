# Do three kinds of momentum together earn more than the sum of their parts?

Chen, Chen, Hsin and Lee (2014), [Does revenue momentum drive or ride earnings or price momentum?](https://doi.org/10.1016/j.jbankfin.2013.09.021),
*Journal of Banking & Finance* 38, 166–185. We read the journal version, in the [open copy](https://ir.lib.nycu.edu.tw/handle/11536/23670) at the
university of one of the authors. If they published their code, we did not find it.

> **Summary.** Hardly, going by the paper's own numbers. Stocks that are best on sales news, earnings news and past returns at once beat those that
> are worst on all three by 1.44% a month, while the three signals, each measured with the other two held constant, already add up to 1.37%. The data
> to test such stocks again aren't free, so we held the three strategies side by side. Before costs that mix is still clearly above zero: 0.58% a
> month in the paper's years (0.59% in the paper) and 0.52% from 2010 to 2025. But the earnings signal has lost about two thirds of its gain, and with
> only stocks above 5 dollars, as in the paper, the mix itself fell by about half. We can't show that it pays as a trade: weighted by company size it
> made 0.17% a month before costs and −0.35% after historical costs, which are probably too high for today. Private investors who sell on good news
> and buy on bad news may be on the losing side, but that is a hypothesis from other studies.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **90%** of the effect is left (95% interval 33% to 195%). The drop is 0.058 (t = 0.29, p = 0.39).
- If the effect decayed exponentially from the end of the sample, its half-life is 51.3 years (95% interval: 3.95 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 94%. Had half of it gone, that would have shown as a drop with probability 41%. The smallest effect found with a probability of 80% is 0.46.
- If there was one sudden break, its most likely date is 2008-07, from 0.68 to 0.33 (p = 0.64, searched from 1979-04 to 2020-10).

![The three strategies in equal parts over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. The design was public in commit [`bbc0532`](https://github.com/SamoraDC/AlphaOnTrial/blob/bbc05322f6/papers/triple-momentum/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Good news keeps working after it is out. When a company sells or earns more than expected, or when its stock has risen for half a year, the stock goes
on to earn more than usual. The authors compare these three signals in US stocks from 1974 to 2009. The fifth with the best news beat the fifth with
the worst by 0.47% a month for sales (they say *revenue*), 0.58% for *earnings* and 0.72% for the past return, or *price* (Table 8). None of the three
makes another one unnecessary. Stocks that are best on all three beat those that are worst on all three by 1.44% a month. The authors conclude that
"the market does not only underestimate the individual information but also the joint implications of multiple information on firm performance"
(p. 168).

## Reproduction

The paper's data on prices and accounts aren't free. Chen and Zimmermann do publish portfolios for the same three signals ([Open Source Asset
Pricing](https://www.openassetpricing.com/)), but they sort by one signal at a time, so we can't see the few stocks that pass all three sorts at once.
We hold the three strategies side by side instead, with a third of the capital in each. Their average is 0.59% a month in the paper and 0.58% here
(t = 4.4), so it is *reproduced*.

One by one they match less well. Revenue earns more than in the paper, while price earns less and is *not reproduced* on its own (t = 1.8). Two
differences pull in opposite directions. The paper holds its portfolios for six months, while most of ours are renewed every month; renewed twice a
year they earn 0.43%, and once a year 0.34% ([table](results/holding.csv), with earnings and price in tenths). And our price strategy also holds the
cheapest stocks, which makes a big difference: in tenths it earns 1.43% with a lower limit of 5 dollars and 0.54% without.

Two of the three gains came mostly from small companies, even before 2010. When stocks are weighted by size, price still earns 0.57%, but earnings
only 0.13% and revenue −0.056%. In tenths of stocks above 5 dollars we come close to the paper's Table 4 for earnings (0.70%, theirs 0.71%). For
revenue we get less (0.39% in fifths, theirs 0.61%) and for price more (1.43%, theirs 0.93%).

That leaves the question in the title, and behind it another one: do investors misjudge the signals together, and not only each one by itself? The
size of the 1.44% can't show that. At most, a gap between that number and the sum of the averaged parts can, and the gap is small. With the other two
signals held constant, revenue earns 0.28%, earnings 0.43% and price 0.66% (Table 6, the only one of these tables that also holds size and last
month's return constant). If each signal simply adds its part, the best stocks beat the worst by the sum, 1.37%, and 1.44% is hardly more. The three
single strategies add up to 1.77%, since good news in one signal often comes with good news in the others.

Table 7 does show something. Price momentum is larger when the company news agrees with it: 1.08% a month among stocks with the best revenue news and
0.34% among those with the worst, a difference that the authors call significant (p. 175). For the best and the worst earnings news the two numbers
are 0.92% and 0.45%, but the paper gives no test of this difference. From the single cells of the same table we compute 0.22% instead of 0.45%, so
momentum is still larger after the better news. Revenue and earnings do not clearly strengthen each other ([table](results/together.csv)).

## After the sample

Before costs, and with every stock counting the same, the mix is still alive. From 2010 to 2025 it earned 0.52% a month (t = 3.4), nine tenths of what
it earned before. We call this *still positive* and not *holds*, because the interval for the share that is left runs from 33% to 195%. A loss of half
is not excluded, and these years would have shown one with a probability of only 41%. We see no fall at publication: the mix earned 0.42% a month from
2010 until then and 0.55% since. Each signal had already had a paper of its own, in 1984, 1993 and 2006 by our list of [212
signals](../publication-decay/SIGNALS.md).

Inside the mix, though, the parts moved apart ([five-year blocks](results/periods.csv)). Earnings fell from 0.62% to 0.22% (*decayed*), the only
change that is hard to explain by chance (t = 3.0). It was not a steady decline. The most likely break is in July 2008, with 0.71% before it and
0.083% after it (p = 0.001), and in the last five years of the paper the gain was already only 0.049%. In 2015 to 2019 it was −0.094%, but since 2020
it has been back at 0.39%.

Revenue fell and price rose, and both changes may be chance. Price was not clearly above zero in the sample, so its verdict is *nothing to follow*,
and much of its rise comes from 2020 to 2025, when it earned 1.63%. The mix depends strongly on the same years: it made 0.26% in 2015 to 2019 and
0.79% since, and neither number is clearly above zero by itself.

In the paper each signal also adds something to the other two. For earnings we can no longer show this: beyond the others it earned 0.33% a month in
the sample and −0.020% since ([table](results/apart.csv)). Revenue still adds 0.19%, about as much as before, but no longer clearly above zero
(t = 1.3). That is *inconclusive*, which is not the same as gone.

All this depends on which stocks are held. The nine tenths belong to the first row of the next table. With a lower limit of 5 dollars for the price,
as in the paper, the gain fell by about half, though we did not test that fall separately:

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

Without companies as small as the smallest fifth on the New York Stock Exchange (NYSE) the mix still earns 0.35%, so not all of the gain comes from
the tiniest companies. The gain from earnings does seem to come from them, since only 0.040% is left without them. With portfolios renewed only once a
year the mix earns 0.31%, about as much as in the sample, but that is no longer clearly above zero (t = 1.4). Stocks that pass all three sorts may
earn more; public data can't show it.

## Can it be traded?

Trading the three strategies costs 0.52% a month on average, and with stocks weighted by size they make 0.17% before costs (t = 0.9). That leaves
−0.35% (t = −1.8), much as before 2010 (−0.31%), and even the top of the interval is only 0.063%. We can't show a profit. The gain is small to begin
with and not clearly above zero, and it takes a lot of trading: every month about a third of the stocks bought and about a third of those sold short
are replaced ([Novy-Marx and Velikov](https://doi.org/10.1093/rfs/hhv063), Table 3; [copy of
2015](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf)).

These costs are probably too high for today. They are averages of the years up to 2013 for strategies that sort into tenths, and the same authors show
that costs fell strongly after US exchanges began to quote prices in cents in 2001. At a third of the historical costs the version by size would break
even. But their more patient way of trading still costs 0.32% for earnings and 0.35% for price (Table 6 of the copy). Equal weights don't help. They
earn 0.52%, no more than it costs to trade the version weighted by size, and stocks of small companies cost more to trade. The fee for borrowing the
stocks sold short comes on top. We did not measure how much money the strategy could hold.

## Who pays

Perhaps private investors, but the evidence comes from other studies and not from our data. Luo, Ravina, Sammon and Viceira ([version of
2022](https://conference.nber.org/conf_papers/f171631/f171631.pdf)) follow almost 3 million US brokerage accounts from 2010 to 2014. Many owners sell
after very good earnings and others buy after very bad ones, perhaps believing that the market exaggerates. Momentum appears only in the two fifths of
stocks where private trading is strongest, and more in small companies. Each of these people holds only a few companies and sees few such surprises,
and so hardly learns what the habit costs. Professionals may pay too. With data on funds, Frazzini
([2006](https://doi.org/10.1111/j.1540-6261.2006.00896.x)) finds that a price drifts further in the direction of the news when the news is good and
the holders have a gain, or when it is bad and they have a loss. That these people pay for our spread is a hypothesis, and part of the gain of price
momentum may be a reward for the risk of its [crashes](../momentum).

The authors think that a "conservatism bias" may be at work: "investors underweight new information in updating their prior beliefs" (p. 176), most of
all when price or company news is good (p. 178). They don't say which investors. We would add that slow investors sell too early after good news and
too late after bad.

Our own numbers show where the gain is and not who gives it up. It looks weaker when large companies have more weight. Our tables do not split the two
sides of the spread, but the file of the [212 signals](../publication-decay/results/signals.csv) does, with other years for each signal (1987 to 2003,
1974 to 1981, 1964 to 1989). There the stocks sold short brought 55% of the gain for revenue, 47% for earnings and 68% for price. So roughly half or
more was paid by holders of stocks with bad news.

The earnings signal may have faded because prices now take in such news faster. Martineau ([2022](https://doi.org/10.1561/104.00000122),
[draft](https://cfr.ivo-welch.info/published/papers/martineau2021rest.pdf)) first measures the news against analysts' forecasts. By this measure
prices no longer move further in the direction of the news in the 60 days after it, since 2006 in all but the smallest companies and since 2016 in
those too. One reason that Martineau names is fast traders who change their quotes at once. Our signal compares earnings with the year before. By that
measure Martineau finds a drift outside the smallest companies only before 1990, and for the smallest a drift of a few days. Our 0.040% without the
smallest fifth agrees with this. But our break in 2008 fits the first measure better, and our 0.39% since 2020, after the end of Martineau's data,
fits neither. The question is open. Two papers of 2025 still see the drift, and Subrahmanyam answers that this comes mostly from the tiniest companies
([summary](https://anderson-review.ucla.edu/is-post-earnings-announcement-drift-a-thing-again)).

Trading also became cheap. After prices in cents came in 2001, well-known strategies lost about half of their gain, which Chordia, Subrahmanyam and
Tong ([2014](https://doi.org/10.1016/j.jacceco.2014.06.001)) link to hedge funds, short selling and turnover. That this also explains our three
strategies is a hypothesis. Luck alone hardly explains the fall of earnings, though it may be part of the reason, and readers of this paper hardly do
either, since the most likely break came before it. We can't tell investors who knew older papers from cheaper trading, a loser who left or a risk
that pays less. For revenue and price, luck alone would be enough.

For price momentum the private investors come up again. They were moving away from single stocks until 2014, and Luo and co-authors expected weaker
momentum unless those who arrived during the pandemic stayed. Price momentum was strong after 2020, but that is a coincidence in time and not a shown
cause.

## What Lean proves

You can't see a joint mistake in the size of the crossed return, that is, in what the stocks best on all three signals earn beyond those worst on all
three. [`TripleMomentum.lean`](TripleMomentum.lean) proves that this return is always the sum of three parts, one for each signal, measured among the
best and the worst of the other two, whatever the returns are. Returns that rise with each signal don't show it either. The paper takes this pattern
as evidence (p. 168), but it also appears if each signal adds its own part and each part rises with its signal.

The signals act jointly if, and only if, the gain of one depends on the level of another. This too holds for any returns. A gap between the crossed
return and the sum of the averaged parts shows it as well, but the absence of a gap excludes nothing. In the paper the gap is small, while the gain of
price depends much on the company news (1.08% against 0.34% by revenue news, 0.92% against 0.45% by earnings news, or 0.22% from the single cells). It
stays open whether this dependence is chance (the authors call only the one on revenue news significant) and whether the third signal produces it,
which Table 7 does not hold constant. A joint effect need not be a mistake either. It may be a reward for risk, or a sign that stocks best on both
signals belong to smaller companies.

[`TripleMomentumOutcome.lean`](TripleMomentumOutcome.lean) looks at strategies held side by side. Mixing itself makes no profit. It can only save the
cost of trades that cancel between the strategies. Some division of the capital pays exactly when one strategy alone would pay with the same share of
its costs saved. With stocks weighted by size none does, because each of the three earned less than its trades cost. Any mix would have needed more
than 54.7% of the costs to fall away, equal parts about two thirds. One more signal lowers the average exactly when it earns less than the average of
those already there, as earnings now does. All of this uses averages with large errors and historical costs. Nothing is proved about the true return,
about today's cost, or about stocks that pass all three sorts, because holding those is not a mix of the three strategies.

## Deviations and limits

- Known before the design: later returns of each signal by itself. The study of [212 signals](../publication-decay) here had shown them from the end
  of each signal's own first study, with 0.41% a month for revenue after 2003, 0.44% for earnings after 1981 and 0.85% for price after 1989 (weighted
  by size 0.12%, −0.02% and 1.33%). Its file also has averages after costs, and the study of [momentum](../momentum) had shown later returns too.
  These months overlap with our test, but the three together, and the years after 2009 by themselves, had not been computed.
- We hold the strategies side by side and don't cross them. Our later data can say whether the three signals still work, but not whether they still
  strengthen each other, as Table 7 found.
- The portfolios differ. Revenue and earnings are sorted anew each month and price every three months. Only our earnings strategy leaves out stocks
  below 5 dollars, while the paper always does. The paper also leaves out transport, utilities and finance, and it keeps only stocks with twelve more
  months of returns (p. 168), which nobody could know in advance. No public file follows all these rules, so we took the one with the same fifths and
  equal weights. In the paper's data and in ours, the accounts contain later corrections.
- The costs are averages for tenths weighted by size, from 1963 or 1973 to 2013: 0.65% a month for price (measured on a sort by the return of the last
  year) and 0.46% for earnings, which we also use for revenue. Trades that would cancel between the three strategies are charged all the same.
- "What revenue earns beyond the other two" is the intercept of a regression over months. The 0.28% of the paper compares stocks with each other
  (Table 6), so the two are not the same measure.
