# Do last month's losers bounce back?

Jegadeesh (1990), [Evidence of Predictable Behavior of Security Returns](https://doi.org/10.1111/j.1540-6261.1990.tb05110.x), *Journal of Finance*
45(3), 881–898; the author links to a scan of the journal version on [their page](https://sites.google.com/view/njegadeesh/home). We found no code of
the author. The portfolios come from [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and from the
replication of [Chen and Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Summary.** Buying the stocks that fell most in the last month and selling those that rose most earned 1.99% a month in the paper and 2.38% in our
> reproduction, beyond what the market explains. After the sample (1988–2026) less than a third was left, 0.70% a month, and only in the smallest
> companies. If the stocks are bought one trading day later, what is left can no longer be told from zero. It cannot be traded: weighted by company
> size, the rule shows no gain even before costs (−0.36% a month). The payers are probably people who sell in a hurry while a stock falls and people
> who own or buy a stock that has just risen. The first no longer pay a visible price, perhaps because more people wait to buy from them; the second
> still lose 0.58% a month against the average stock.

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **30%** of the effect in the sample (95% interval 7% to 58%). The drop is 1.67 (t = 3.97, p < 0.001).
- Half-life, if it decayed exponentially from the end of the sample: 8.30 years (95% interval 1.79 to 22.0 years).
- What these data can show: an unchanged effect would come out above zero with probability 100%; the smallest effect that would be found with a probability of 80% is 0.78. If half of the effect were lost, this would show as a drop with probability 87%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 1942-08, from 5.72 to 1.33, p = 0.001 (searched from 1938-09 to 2022-03).

![Last month's losers minus winners over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Last month's losers minus winners; Losers minus winners, stocks weighted by size*. The design was public in commit `d4e5d92` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Each month, buy the tenth of all stocks that fell most in the month before and sell the tenth that rose most. From 1934 to 1987 this earned 1.99% per
month beyond what the market explains. The 2.49% of the abstract belongs to a sort on a forecast from 14 past months. Is the profit real? A closing
price is recorded at the bid or at the ask, the prices at which a dealer buys and sells. A stock that ends the month at the bid looks like a loser and
then seems to recover. Without the last day of the month, the profit from 1963 to 1987 fell from 1.53% to 1.08% (Table VI). After a cost of about 0.9%
per month the paper still finds it "economically significant" (p. 889).

## Reproduction

The numbers are intercepts, as in the paper: what is left per month when the return of the average stock is held constant (for the version by size,
that of the market). Our main effect uses French's portfolios and is a fifth larger, because it holds other stocks:

<!-- table constructions: Stocks, 1934–1962 %, 1963–1987 %, Sample %, Sample t, 1988–2000 %, 2001–2025 %, Later %, Later t -->
| Stocks | 1934–1962 % | 1963–1987 % | Sample % | Sample t | 1988–2000 % | 2001–2025 % | Later % | Later t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Paper |  | 1.53 | 1.99 | 12.6 |  |  |  |  |
| NYSE stocks only | 2.49 | 1.48 | 2.02 | 6.09 | 0.44 | −0.32 | −0.064 | −0.28 |
| All exchanges, tenths cut at NYSE stocks (main effect) | 2.48 | 2.24 | 2.38 | 7.30 | 1.54 | 0.28 | 0.70 | 2.42 |
| All exchanges, tenths of all stocks | 2.49 | 2.74 | 2.62 | 7.58 | 2.42 | 0.54 | 1.18 | 3.01 |
<!-- /table -->

With stocks of the New York Stock Exchange (NYSE) only, we match the paper, which only says that it uses the monthly file of CRSP, an archive of
prices (p. 883). We keep French's portfolios because the first test of the later data used them. Our t-value, the estimate divided by its error, is
smaller because we allow for months that depend on each other.

**One day later.** The paper leaves out the last day before the sort. We leave out the first day after it, with stocks of all exchanges, and find
2.05%, not 1.08%. A bounce between bid and ask would be over after one day, but the second to fifth days alone earned 0.96%. The second finding of the
paper is matched too: winners of the same month a year before beat losers by 1.12% (paper: 0.93%).

## After the sample

*Decayed*: still there, but much smaller. Of 2.38% per month, 0.70% is left, with a 95% interval from 0.15% to 1.25%. The data could answer: an
unchanged effect would have shown almost surely, the loss of half with a probability of 87%. How fast? If the fall was steady, half was gone after 8.3
years, but anything from 1.79 to 22 years fits. Most of what is left is hard to earn. Bought one trading day later, the bet earns 0.31%, which cannot
be told from zero (*mostly gone*). In the daily portfolios, the first day alone earns 0.97% per month since 1988. The second to fifth days add 0.56%
(t = 3.1), but 0.37% (t = 1.5) since 2001; later days add nothing.

<!-- table sizes: Companies, 1963–1987 %, 1963–1987 t, 1988–2000 %, 1988–2000 t, 2001–2026 %, 2001–2026 t -->
| Companies | 1963–1987 % | 1963–1987 t | 1988–2000 % | 1988–2000 t | 2001–2026 % | 2001–2026 t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Smallest fifth | 2.29 | 7.26 | 1.41 | 4.90 | 0.24 | 0.86 |
| 2nd | 1.00 | 4.91 | −0.22 | −0.53 | 0.19 | 0.94 |
| 3rd | 1.04 | 5.42 | −0.067 | −0.15 | −0.024 | −0.099 |
| 4th | 1.04 | 5.68 | −0.040 | −0.10 | −0.20 | −0.72 |
| Largest fifth | 0.67 | 3.17 | −0.17 | −0.44 | −0.12 | −0.41 |
<!-- /table -->

The effect seems to have disappeared in two steps. In the four larger fifths it no longer shows in 1988–2000. In the smallest fifth it continued, but
since 2001 it cannot be told from zero there either. In the figure, the blocks from 2003 on lie on both sides of zero. Whether publication mattered
cannot be seen: the 31 months between the sample and the article earned 1.69%, with an interval from −0.40% to 3.78%. The most likely single break is
in 1942, after years of much larger reversals. The bet on the same month a year before kept 57% (*decayed*). But those years include the sample of a
later paper on it, which ends in 2002; [our count of 212 signals](../publication-decay/SIGNALS.md) finds −0.031% per month after that.

## Can it be traded?

After costs the bet did not pay even in the sample. Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063), read in the [authors'
version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3) find that nine tenths of the stocks change each month, at a cost of
1.65% per month (average of 1963 to 2013), for tenths weighted by size. These earned only 1.00% before costs.

After the sample it cannot be traded either. Weighted by size, the bet leaves −0.36% beyond the market before costs (interval −0.99% to 0.26%) and
−2.01% after them; its plain average is 0.01%. The cost of 1.65% is too high for recent years: Chen and Velikov
([2023](https://doi.org/10.1017/S0022109022000874)) write that these costs "overestimate expected costs going forward" (p. 974). With their spreads
(the gaps between bid and ask), a similar sort cost 0.41% in 2001–2017 and earned 0.29% on plain average, a loss of 0.12%. So the first reason is the
size of the effect: even with free trading no profit is shown. Weighted equally, the reason is the cost: in the same years the sort earned 1.54% and
paid 2.39%. What is left comes from the smallest companies, where little money can be invested. Fees for borrowing shares are not included.

## Who pays

**In the author's view** nobody is named; the paper leaves open "market inefficiency" or changing expected returns (p. 897). Jegadeesh and Titman
([1995](https://doi.org/10.1006/jfin.1995.1006), [open copy](https://escholarship.org/content/qt8gn9j2cr/qt8gn9j2cr.pdf)) write that these profits
"are compensation for bearing inventory risk and cannot be realized by traders transacting at bid and ask prices" (p. 130). Those in a hurry pay:
dealers buy from them below the true price and sell to them above it.

**In the data** both sides paid about the same in the sample, against the average stock: 1.10% per month on losers and 1.28% on winners. Since 1988
sellers of a falling stock have paid no visible price (0.13%, t = 0.6). Those who own or buy a stock that has just risen still give up 0.58% (t =
4.1); part of this may be the bounce between bid and ask.

**Why they accept it.** They need to trade, or they do not see the price. Da, Liu and Schaumburg ([2014](https://doi.org/10.1287/mnsc.2013.1766),
abstract) trace the losers' side to forced sellers and the winners' side to optimists whom short sellers cannot stop at once. *This evidence is
theirs.* It fits our split: anyone with money can buy from the first, but only somebody who borrows shares can correct the second. And no bill shows
the cost: since 1988 last month's winners still earned 0.21% per month more than Treasury bills. *That their owners do not notice is our hypothesis.*
Whoever takes the other side may be paid for risk. After the most turbulent third of months the bet earned 3.76% in the sample, after the calm third
1.70%. Since 1988 it was 1.44% and 0.53%, a gap that may be chance. Nagel ([2012](https://doi.org/10.1093/rfs/hhs066), abstract) finds such returns
predictable with the VIX, an index of expected volatility: in turmoil, those who normally supply cash withdraw.

**What changed.** There are four possible reasons for the fall. Our numbers say something about the first; they cannot separate the other three:

- *Luck of the sample:* not the main reason. The effect was there in 1934–1962, in 1963–1987 and earlier, in 1926–1933. Some luck may remain.
- *Competition:* likely, not proven. A daily version of the bet fell from 1.38% per day in 1995 to 0.13% in 2007, before costs ([Khandani and
  Lo](http://web.mit.edu/Alo/www/Papers/august07.pdf), p. 12). They name competition, technology and calmer markets. Readers of the article may
  compete too.
- *Rules and costs:* perhaps the second step. From 20 January 1997 customers could compete with Nasdaq dealers, and spreads fell ([Barclay and others
  1999](https://doi.org/10.1111/0022-1082.00097), abstract). All [Nasdaq](https://www.finra.org/rules-guidance/notices/01-20) stocks were due to be
  priced in cents by 9 April 2001. But the larger companies no longer showed the effect before that, and the delayed bet has its most likely break in
  February 1992, before both rules.
- *The payer went away:* we cannot see it, because we have prices and not traders. *Our hypothesis: hurried sellers still exist, but more buyers wait
  for them.*

## What Lean proves

[`ShortTermReversal.lean`](ShortTermReversal.lean): closing prices are true prices plus or minus half the spread (Roll's model). The average measured
profit has three parts: a quarter of the squared spread (footnote 21; times 1 − 1/n for n stocks), plus the reversal of true prices, minus differences
between expected returns. Without the last day the spread drops out, so what survives comes from true prices: the author's argument. But a stock may
come back itself, or it may follow another one a month later; the profit cannot tell which. If neither happens, nobody who pays any part of the spread
gains on average. Not proved: that markets follow the model. In the model it is pure chance whether a price is recorded at the bid or at the ask; in
real markets informed sellers and falling markets make it depend on the news and on other stocks. The model also holds all stocks, not two tenths, and
each trades every day.

**What went wrong.** [`ShortTermReversalOutcome.lean`](ShortTermReversalOutcome.lean): with the [measured profit and cost](results/costs.csv), equally
weighted, whoever pays 74% of the spreads or more in the sample, 44% in 1988–2017 or 65% in 2001–2017 does not gain on average. The [gain since
1988](results/days.csv), closed after the 1st, 5th, 10th or last trading day, never reaches the 2.39% that buying and selling again cost in 2001–2017;
another day would need an unseen peak, 0.81% above the measured days around it. This assumes that the gains of one sort can be set against the costs
of a similar one.

## Deviations and limits

- **Later data were opened before**, on 2026-12-23 in the old project, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml): the main effect and the version by size.
  That test compared a plain average with 2.49%; the article's number for this bet is an intercept of 1.99%.
- **The other effects were chosen after that.** We also knew later averages of the same sort by Chen and Zimmermann, of French's reversal factor and,
  up to 2013, of Novy-Marx and Velikov; [another study here](../publication-decay) had published a result for the same month a year before.
- **Not covered:** the forecast from 14 months, January (twice as much in the paper) and the regressions of Table I. Trades are at closing prices.
- **What could change the answer:** the choice of stocks. With NYSE stocks only, nothing shows any more (−0.064%, t = −0.28); *decayed* rests on very
  small companies and recorded prices. The "no" after costs uses one cost for all years; at zero cost it would read *not shown*, never *yes*.
