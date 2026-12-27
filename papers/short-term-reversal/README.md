# Do last month's losers bounce back?

Jegadeesh (1990), [Evidence of Predictable Behavior of Security Returns](https://doi.org/10.1111/j.1540-6261.1990.tb05110.x), *Journal of Finance*
45(3), 881–898. The author links to a scan of the journal version on [their page](https://sites.google.com/view/njegadeesh/home), and we found no
code. The portfolios come from [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and from the replication of
[Chen and Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Summary.** Last month's losers still bounce back, but much less than they used to, and too little to trade. Buying the worst tenth of stocks and
> shorting the best made 1.99% a month beyond the market in the paper, and we get 2.38%. Since 1988 it has been 0.70%, less than a third, and only in
> the smallest companies. Bought one trading day later, even that is no longer clearly above zero. Value-weighted, the trade lost money after costs
> even in the paper's own years, and since 1988 it shows no gain before costs either (−0.36% a month). The money probably comes from hurried sellers
> of falling stocks and from investors who own or buy a stock that has just risen. The sellers no longer pay a price that we can see, perhaps because
> more buyers wait for them, but the others still give up 0.58% a month against the average stock.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **decayed** | **no** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1934-01 to 1987-12 | 1934-01 to 1987-12 | 1926-07 to 1933-12 | 1988-01 to 2026-10 | 1988-01 to 1990-07 | 1990-08 to 2026-10 |
| **Last month's losers minus winners**, % per month | 1.99 (12.6)\* | 2.38 (7.3)\* | 6.68 (3.1)\* | 0.70 (2.6)\* | 1.69 (2.6) | 0.63 (2.2)\* |
| The same, bought one trading day later, % per month (data 1963-01 to 2025-12) | 1.08 (5.4)\* | 2.05 (5.7)\* |  | 0.31 (1.1) | 1.55 (2.0) | 0.22 (0.7) |
| Losers against the average stock, % per month | 0.96 (10.2)\* | 1.10 (5.2)\* | 4.05 (2.8)\* | 0.13 (0.6) | 0.68 (1.7) | 0.087 (0.4) |
| Average stock against the winners, % per month | 1.02 (12.0)\* | 1.28 (9.1)\* | 2.63 (3.5)\* | 0.58 (4.1)\* | 1.01 (2.5) | 0.55 (4.0)\* |
| Losers minus winners, stocks weighted by size, % per month |  | 1.00 (4.0)\* | 2.34 (1.5) | −0.36 (−1.2) | −0.12 (−0.2) | −0.38 (−1.2) |
| … the same after trading costs |  | −0.65 (−2.6)\* | 0.69 (0.4) | −2.01 (−6.6)\* | −1.77 (−2.6) | −2.03 (−6.3)\* |
| Winners minus losers of the same month a year before, % per month | 0.93 (6.9)\* | 1.12 (8.0)\* | 0.29 (0.3) | 0.64 (2.9)\* | 1.31 (2.3) | 0.59 (2.5)\* |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **30%** of the effect is left (95% interval 7% to 58%). The drop is 1.67 (t = 3.97, p < 0.001).
- If the effect decayed exponentially from the end of the sample, its half-life is 8.30 years (95% interval 1.79 to 22.0 years).
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 87%. The smallest effect found with a probability of 80% is 0.78.
- If there was one sudden break, its most likely date is 1942-08, from 5.72 to 1.33 (p = 0.001, searched from 1938-09 to 2022-03).

![Last month's losers minus winners over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Last month's losers minus winners; Losers minus winners, stocks weighted by size*. The design was public in commit [`d4e5d92`](https://github.com/SamoraDC/AlphaOnTrial/blob/d4e5d92c23/papers/short-term-reversal/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Every month, buy the tenth of all stocks that fell most in the month before and short the tenth that rose most. From 1934 to 1987 this made 1.99% a
month beyond what the market explains. (The 2.49% in the abstract belongs to another sort, on a forecast from 14 past months.)

How much of that is real? A closing price is recorded at the bid or at the ask, so a stock that happens to end the month at the bid looks like a loser
and then seems to recover. Jegadeesh checked this by leaving out the last day of the month, and the profit from 1963 to 1987 fell from 1.53% to 1.08%
(Table VI). After a cost of about 0.9% a month the paper still finds it "economically significant" (p. 889).

## Reproduction

Our 2.38% is a fifth larger than the paper's number, because French's portfolios hold other stocks. Like the paper's numbers, ours are intercepts:
what is left per month when the return of the average stock is held constant (for the value-weighted version, that of the market).

<!-- table constructions: Stocks, 1934–1962 %, 1963–1987 %, Sample %, Sample t, 1988–2000 %, 2001–2025 %, Later %, Later t -->
| Stocks | 1934–1962 % | 1963–1987 % | Sample % | Sample t | 1988–2000 % | 2001–2025 % | Later % | Later t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Paper |  | 1.53 | 1.99 | 12.6 |  |  |  |  |
| NYSE stocks only | 2.49 | 1.48 | 2.02 | 6.09 | 0.44 | −0.32 | −0.064 | −0.28 |
| All exchanges, tenths cut at NYSE stocks (main effect) | 2.48 | 2.24 | 2.38 | 7.30 | 1.54 | 0.28 | 0.70 | 2.42 |
| All exchanges, tenths of all stocks | 2.49 | 2.74 | 2.62 | 7.58 | 2.42 | 0.54 | 1.18 | 3.01 |
<!-- /table -->

With stocks of the New York Stock Exchange (NYSE) only, we match the paper, which tells us no more about its stocks than that they come from the
monthly file of CRSP (p. 883). We stay with French's portfolios because the first test of the later data used them. Our t-value is smaller, because we
allow for months that depend on each other.

Our number is also larger when a day is left out. The paper leaves out the last day before the sort and gets 1.08%. We leave out the first day after
it, with stocks of all exchanges, and get 2.05%. A bounce between bid and ask would be over after one day, but the second to fifth days alone earned
0.96%.

The paper's other finding comes out as well. Winners of the same month a year before beat the losers by 1.12% (0.93% in the paper).

## After the sample

Less than a third is left. The effect went from 2.38% a month to 0.70% (95% interval 0.15% to 1.25%), and these data are strong enough to say so: an
unchanged effect would have shown almost surely, the loss of half of it with a probability of 87%.

Most of the rest is hard to earn, because so much of it falls on the first trading day. In the daily portfolios that day alone has made 0.97% a month
since 1988. The second to fifth days add 0.56% (t = 3.1), but only 0.37% (t = 1.5) since 2001, and later days add nothing. So a trader who buys one
day later gets 0.31%, which is not clearly different from zero (*mostly gone*).

<!-- table sizes: Companies, 1963–1987 %, 1963–1987 t, 1988–2000 %, 1988–2000 t, 2001–2026 %, 2001–2026 t -->
| Companies | 1963–1987 % | 1963–1987 t | 1988–2000 % | 1988–2000 t | 2001–2026 % | 2001–2026 t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Smallest fifth | 2.29 | 7.26 | 1.41 | 4.90 | 0.24 | 0.86 |
| 2nd | 1.00 | 4.91 | −0.22 | −0.53 | 0.19 | 0.94 |
| 3rd | 1.04 | 5.42 | −0.067 | −0.15 | −0.024 | −0.099 |
| 4th | 1.04 | 5.68 | −0.040 | −0.10 | −0.20 | −0.72 |
| Largest fifth | 0.67 | 3.17 | −0.17 | −0.44 | −0.12 | −0.41 |
<!-- /table -->

The effect seems to have disappeared in two steps. In the four larger fifths it no longer shows in 1988–2000. In the smallest fifth it went on, but
since 2001 it is not clearly different from zero there either, and in the figure the blocks from 2003 on lie on both sides of zero. The word *decayed*
therefore rests on very small companies and on recorded prices. With NYSE stocks only, nothing shows any more (−0.064%, t = −0.28).

We can't see whether publication mattered. The 31 months between the sample and the article earned 1.69%, but the interval runs from −0.40% to 3.78%.
The most likely single break is far from there, in 1942, after years of much larger reversals.

The bet on the same month a year before kept 57% (*decayed*). But those years include the sample of a later paper on it, which ends in 2002, and after
that [our count of 212 signals](../publication-decay/SIGNALS.md) finds −0.031% a month.

## Can it be traded?

Value-weighted, the trade made 1.00% a month in the sample and cost 1.65%, so it did not pay even then. The cost is that of Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063), read in the [authors' version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3),
an average of 1963 to 2013. They find that nine tenths of the stocks change each month.

Since 1988 there has been no gain to pay the costs with. Beyond the market the trade makes −0.36% a month before costs (interval −0.99% to 0.26%) and
−2.01% after them, and its plain average is 0.01%. The 1.65% is too high for recent years. Chen and Velikov
([2023](https://doi.org/10.1017/S0022109022000874)) write that these costs "overestimate expected costs going forward" (p. 974), and with their
spreads a similar sort cost only 0.41% in 2001–2017. But it earned 0.29% on plain average, so that is still a loss of 0.12%. Even at zero cost the
*no* in the table would become *not shown* and never *yes*.

With equal weights the cost decides. In the same years the sort earned 1.54% and paid 2.39%. What is left comes from the smallest companies, where
little money can be invested. None of this includes the fee for borrowing shares.

## Who pays

In the sample both sides paid about the same, measured against the average stock: 1.10% a month on the losers and 1.28% on the winners. Since 1988
they have parted ways. Sellers of a falling stock have paid no visible price (0.13%, t = 0.6). Those who own or buy a stock that has just risen still
give up 0.58% (t = 4.1), although part of this may be the bounce between bid and ask.

The paper names nobody and leaves open "market inefficiency" or changing expected returns (p. 897). Jegadeesh and Titman
([1995](https://doi.org/10.1006/jfin.1995.1006), [open copy](https://escholarship.org/content/qt8gn9j2cr/qt8gn9j2cr.pdf)) are more specific. These
profits "are compensation for bearing inventory risk and cannot be realized by traders transacting at bid and ask prices" (p. 130). So people in a
hurry pay the dealers, who buy from them below the true price and sell to them above it.

Da, Liu and Schaumburg ([2014](https://doi.org/10.1287/mnsc.2013.1766), abstract) trace the losers' side to forced sellers and the winners' side to
optimists whom short sellers cannot stop at once. That is their evidence, but it fits our split. Anyone with money can buy from a forced seller, while
only a trader who borrows shares can correct an optimist. And no bill shows the optimists what it costs them: since 1988 last month's winners still
earned 0.21% a month more than Treasury bills. That their owners do not notice the cost is our hypothesis.

A trader who takes the other side may be paid for risk. After the most turbulent third of months the bet earned 3.76% in the sample, after the calm
third 1.70%. Since 1988 it was 1.44% and 0.53%, a gap that may be chance. Nagel ([2012](https://doi.org/10.1093/rfs/hhs066), abstract) finds such
returns predictable with the VIX, an index of expected volatility: in turmoil, those who normally supply cash withdraw.

Luck in the sample is not the main reason for the fall. The effect was there in 1934–1962, in 1963–1987 and, before the sample, in 1926–1933, although
some luck may remain. Competition is likely, but not proven. A daily version of the bet fell from 1.38% a day in 1995 to 0.13% in 2007, before costs
([Khandani and Lo](http://web.mit.edu/Alo/www/Papers/august07.pdf), p. 12), and the authors name competition, technology and calmer markets. Readers
of the article may compete too. Our own hypothesis is that hurried sellers still exist, but that more buyers wait for them. We can't check it, because
we have prices and not traders.

New rules may be behind the second step. From 20 January 1997 customers could compete with Nasdaq dealers, and spreads fell ([Barclay and others
1999](https://doi.org/10.1111/0022-1082.00097), abstract). All [Nasdaq](https://www.finra.org/rules-guidance/notices/01-20) stocks were due to be
priced in cents by 9 April 2001. But the larger companies no longer showed the effect before that, and the delayed bet has its most likely break in
February 1992, before both rules. Luck aside, our numbers can't separate these explanations.

## What Lean proves

In a simple model, part of the measured profit is nothing but the spread. Suppose that a closing price is the true price plus or minus half the
spread, and that pure chance decides which (Roll's model). Then the average measured profit has exactly three parts: a quarter of the squared spread
(footnote 21, times 1 − 1/n for n stocks), plus the reversal of true prices, minus differences between expected returns.
[`ShortTermReversal.lean`](ShortTermReversal.lean) proves this, and also the author's argument: without the last day the spread drops out, so what
survives comes from true prices. But the profit can't tell whether a stock comes back itself or follows another one a month later. And if neither
happens, a trader who pays any part of the spread does not gain on average.

Whether markets follow this model is not proved, and in some ways they don't. Informed sellers and falling markets make the side of the last trade
depend on the news and on other stocks. The model also holds all stocks and not two tenths, and each of them trades every day.

[`ShortTermReversalOutcome.lean`](ShortTermReversalOutcome.lean) asks how much of the spread a trader can afford to pay. With the [measured profit and
cost](results/costs.csv), equally weighted, a trader who pays 74% of the spreads or more in the sample does not gain on average. For 1988–2017 the
limit is 44%, for 2001–2017 it is 65%. Closing early does not get around this. The [gain since 1988](results/days.csv), closed after the 1st, 5th,
10th or last trading day, never reaches the 2.39% that buying and selling again cost in 2001–2017. Another day would need an unseen peak, 0.81% above
the measured days around it. All this assumes that the gains of one sort can be set against the costs of a similar one.

## Deviations and limits

- Known before the design: the later results of the main effect and of the value-weighted version. They were opened on 2026-12-23 in the old project,
  under the protocol of commit [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml). That test
  compared a plain average with 2.49%, while the article's number for this bet is an intercept of 1.99%. The other effects were chosen after that. We
  also knew later averages of the same sort by Chen and Zimmermann, of French's reversal factor and, up to 2013, of Novy-Marx and Velikov, and
  [another study here](../publication-decay) had published a result for the same month a year before.
- Trades are at closing prices, so part of the gain may be the bounce between bid and ask.
- One cost is charged for all years, which is too much for the recent ones.
- We did not test the forecast from 14 months, January (where the paper finds twice as much) or the regressions of Table I.
