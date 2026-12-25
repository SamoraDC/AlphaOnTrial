# Do the losers of many years come back?

De Bondt and Thaler (1985), [Does the Stock Market Overreact?](https://doi.org/10.1111/j.1540-6261.1985.tb05004.x), *Journal of Finance* 40(3),
793–805, which we read in full in a scan of the journal version on a [course page of Tulane
University](https://breesefine7110.tulane.edu/wp-content/uploads/sites/16/2015/10/Debondt-and-Thaler.pdf). We found no code of the authors. The
portfolios come from [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and from the replication of [Chen and
Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Summary.** The paper bought the stocks that had fallen most in three years and sold those that had risen most; in the next three years the losers
> ended 24.6 points ahead, or 0.68% a month. Our version, with five years of past returns, earned 1.36% a month in the sample (0.56% and 0.69% in the
> versions closest to the paper) and 0.36% from 1981 to 2026, which the data cannot tell from zero. Only January is still clear: in that month the
> losers beat the average stock by 5.1%, after falling behind it from October to December. This looks like selling to lower a tax bill, not like the
> overreaction of the paper. A profit is not shown: weighted by company size, the rule earns −0.23% a month after costs, which also cannot be told
> from zero. The payer is probably whoever sells the losing stock in December, just before the rise.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1933-01 to 1980-12 | 1933-01 to 1980-12 | 1981-01 to 2026-10 | 1981-01 to 1985-07 | 1985-08 to 2026-10 |
| **Long-term losers minus winners**, % per month | 0.68 (2.2)\* | 1.36 (3.1)\* | 0.36 (1.1) | 0.71 (1.0) | 0.33 (0.9) |
| Losers against the average stock in January, % per January | 5.60 (3.1)\* | 6.79 (3.8)\* | 5.06 (5.5)\* |  | 5.23 (5.0)\* |
| Losers minus winners, February to December, % per month | 0.12 | 0.59 (1.5) | −0.22 (−0.8) | 0.31 (0.5) | −0.28 (−0.9) |
| Losers against the average stock, % per month | 0.54 | 0.86 (3.1)\* | 0.10 (0.4) | 0.026 (0.0) | 0.11 (0.4) |
| Average stock against the winners, % per month | 0.14 | 0.50 (2.4)\* | 0.26 (2.1)\* | 0.69 (1.9) | 0.22 (1.7) |
| Losers minus winners, stocks weighted by size, % per month |  | 0.72 (1.8) | 0.076 (0.2) | 0.91 (1.3) | −0.017 (0.0) |
| … the same after trading costs |  | 0.41 (1.0) | −0.23 (−0.7) | 0.60 (0.9) | −0.33 (−0.9) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **27%** of the effect in the sample (95% interval −26% to 123%). The drop is 0.99 (t = 1.79, p = 0.040).
- Half-life, if it decayed exponentially from the end of the sample: 8.76 years (95% interval: 0 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 98%; the smallest effect that would be found with a probability of 80% is 0.97. If half of the effect were lost, this would show as a drop with probability 33%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 1943-06, from 3.60 to 0.53, p = 0.002 (searched from 1937-10 to 2022-02).

![Long-term losers minus winners over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Long-term losers minus winners; Losers minus winners, stocks weighted by size*. The design was public in commit `24920ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Every three years from December 1932 to December 1977, rank the stocks of the New York Stock Exchange (NYSE) by their return over the past three
years. Buy the 35 worst, sell the 35 best and wait. After 36 months the losers were 19.6% ahead of the average stock and the winners about 5.0%
behind, a gap of 24.6% (t = 2.20, p. 799), most of it earned in January. (The t-value is an estimate divided by its error; about two is needed to call
it clear.) The authors still call overreaction "qualitatively different from the January effect" (p. 800). After one month the same bet is [short-term
reversal](../short-term-reversal); over one year the sign is the opposite ([momentum](../momentum)).

## Reproduction

The paper adds up 36 monthly returns. We take the average per month, so 24.6% becomes 0.68%, and no two observations overlap. The main effect earns
1.36%, twice as much, so the verdict is only *partly*. Our main effect uses another sort; sorts closer to the paper's give an effect of about its
size:

<!-- table constructions: Sort, Sample %, Sample t, Later %, Later t -->
| Sort | Sample % | Sample t | Later % | Later t |
| --- | ---: | ---: | ---: | ---: |
| Paper: NYSE, 3 years, 35 stocks | 0.68 | 2.20 |  |  |
| NYSE stocks only, 3 years, fifths | 0.56 | 1.77 | 0.076 | 0.29 |
| All exchanges, 3 years, fifths | 0.69 | 2.17 | 0.41 | 1.16 |
| … only shares above 5 dollars | 0.31 | 1.52 | 0.21 | 1.05 |
| All exchanges, 3 years, tenths | 0.93 | 2.36 | 0.40 | 0.88 |
| All exchanges, 5 years, tenths (main effect) | 1.36 | 3.05 | 0.41 | 1.20 |
| … weighted by size | 0.72 | 1.79 | 0.033 | 0.098 |
<!-- /table -->

*% per month. "3 years" ranks months 36 to 13 before the holding month, "5 years" months 60 to 13. "Later" is 1981 to 2025 and belongs to the next
section. [Full table](results/constructions.csv).*

Sorted into fifths on three years of returns, both all stocks and NYSE stocks alone come close to the paper, also when January and the other months
are taken separately. Tenths are more extreme and earn more, 0.93% against 0.69%, as the paper predicts. The rest, up to 1.36%, comes with five years
instead of three and with another builder of the portfolios; we cannot separate the two. The paper's own five-year sorts did not earn more after 36
months (23.0%, Table I).

**January and the two sides.** Three Januaries bring 20.7 of the paper's 24.6 points. Our Januaries bring 9.78% each; our other months earn 0.59%
each, not clearly above zero (t = 1.5). Losers beat the average stock by 0.86% per month and winners trail it by 0.50%. The authors' own arithmetic on
our portfolios gives a gap of 48.9% after 36 months, above zero in 13 of 16 periods ([table](results/paper_test.csv)). **The bet earned most in small
and cheap shares.** Without those below five dollars the three-year sort falls from 0.69% to 0.31%. In the largest fifth of companies the bet shows
nothing (0.11%, t = 0.5), while in the smallest fifth it earns 1.10% ([table](results/sizes.csv)); the authors argue against such a "small-firm
phenomenon" (p. 799). Weighted by size, nothing is left once the [size and value factors](../value-and-size) are held constant (0.012%,
[table](results/factors.csv)). With equal weights 0.41% is left (t = 1.7).

## After the sample

**Smaller, but not shown to be gone.** Since 1981 losers beat winners by 0.36% per month, 27% of what they earned in our sample. The interval runs
from −0.32% to 1.05%, so zero and the paper's 0.68% are both possible. An unchanged effect would have shown with a probability of 98%, so our 1.36%
has probably not lasted (p = 0.040, the probability of such a drop by luck alone). But the loss of half would show in only 33% of cases, and an effect
must reach 0.97% to be found in 80% of cases: a bet of the paper's size would often go unseen. The authors' arithmetic on 15 later periods of three
years gives a gap of 14.6% (t = 1.5). **How fast?** The data cannot say: a steady fall would have halved the effect in 8.76 years, but any speed fits.
Whether the article mattered cannot be seen: the bet earned 0.71% between the sample and the article (interval −1.17% to 2.59%) and 0.33% after it. In
the figure the last three blocks, from 2011, lie below zero, but each interval still contains zero. The most likely break is June 1943, long before
the article: 3.60% before it, 0.53% after. So the first ten years earned more than half of the sample's total, and the first of its 16 test periods,
1933 to 1935, alone more than a quarter.

<!-- table seasons -->
| Side | Months | Sample % | Sample t | Later % | Later t |
| --- | --- | ---: | ---: | ---: | ---: |
| Losers against the average stock | January | 6.79 | 3.81 | 5.06 | 5.45 |
| Losers against the average stock | February to September | 0.66 | 1.78 | 0.028 | 0.15 |
| Losers against the average stock | October to December | −0.59 | −1.40 | −1.37 | −4.35 |
| Average stock against the winners | January | 2.99 | 3.49 | 1.71 | 6.10 |
| Average stock against the winners | February to September | 0.44 | 1.76 | 0.30 | 1.79 |
| Average stock against the winners | October to December | −0.18 | −0.65 | −0.32 | −2.05 |
<!-- /table -->

**What is left comes in January.** In that month losers still beat the average stock by 5.06% (6.79% in the sample), and by 5.23% since publication.
From February to September they gain nothing we can see, and from October to December they fall behind by 1.37% per month. Over the whole year this
nearly cancels: 0.10% per month (t = 0.4). Outside January the full bet, losers minus winners, was not clearly above zero in the sample, so there was
*nothing to follow*; since then it has earned −0.22%. Prices should correct a wrong opinion in any month: a gain that comes only in January is not the
overreaction of the paper. **In January it is largest in small companies.** The bet then earns 4.83% in the smallest fifth of companies and 0.96% in
the largest; over the whole year no size is clearly above zero. With three-year sorts it is 6.04% for all stocks and 1.54% for those above five
dollars. NYSE stocks alone, the paper's market, still have 3.45% in January but show almost nothing over the year (0.076%, t = 0.3). Of the main
effect 0.24% is left once size and value are held constant (t = 0.9).

## Can it be traded?

**A profit is not shown, and the first reason is the size of the effect.** Weighted by size, so that large companies count most, the bet earned 0.076%
per month before costs and −0.23% after them. The interval, −0.92% to 0.45%, leaves room for a small profit, but nothing points to one, and the bet
was not clear in the sample either. Our cost of 0.31% is an assumption and probably too high: a similar sort on three years cost 0.13% from 1981 to
2017 ([table](results/costs.csv)). That is still more than the bet earned. **With equal weights** the January gain is largest in tiny companies, where
little money can be invested and a trade is expensive; we have no cost for them. Perhaps a part of this gain could never be earned: closing prices
tend to be bids (the price at which a dealer buys) in December and asks (the price at which a dealer sells) in early January. So the data show a gain
that nobody can trade, above all in low-priced stocks (Keim [1989](https://ideas.repec.org/p/fth/pennfi/22-89.html), abstract). **Holding only in
January** avoids the bad months, but both sides must be bought and sold again each year; we did not test it. Fees for borrowing the winners are left
out everywhere.

## Who pays

**In the authors' view** those who misjudge news pay: "most people tend to 'overreact' to unexpected and dramatic news events" (p. 793). Risk is not
the reason, they say: winners had the higher beta (how strongly a stock moves with the market), 1.369 against 1.026 (p. 801). January stays
unexplained (p. 804).

**In the data** we can see when somebody pays, but not who. *Sellers of losers at the end of the year* miss the 5.06% of January, after falling behind
by 1.37% per month since October (t = −4.3). The paper saw the same two movements (p. 803). Whoever holds losers all year gives up nothing we can see.
*Owners of winners* earned 0.26% per month less than the average stock, just clear of zero (t = 2.1); since publication the gap is 0.22% (t = 1.7).
Prices do not show who sold, but others have looked at this. Private clients of Merrill Lynch bought less than normal, compared with their sales, in
late December and more than normal in early January, 1971 to 1985 (Ritter [1988](https://doi.org/10.1111/j.1540-6261.1988.tb04601.x), abstract).

**Why they accept it.** *Tax (evidence of others).* A loss sold by December cuts this year's tax. The pattern was weaker when the law gave a reason to
sell earlier in the year (Poterba and Weisbenner [2001](https://doi.org/10.1111/0022-1082.00328), abstract). George and Hwang
([2007](https://doi.org/10.1111/j.1540-6261.2007.01295.x), [draft of 2006](https://www.bauer.uh.edu/tgeorge/papers/gh5-paper.pdf), pp. 17 and 36–37)
find that losers come back only in January, and that nothing comes back in Hong Kong, which does not tax such gains. They explain winners by tax too:
owners put off selling, so the price stays too high. That should show outside January; in our data it does only weakly (0.30% from February to
September, t = 1.8). *Against tax alone:* De Bondt and Thaler ask why losers rebound again in later Januaries, and by more than they fell (p. 804).
*Habit (hypothesis):* tax pays for giving up 5% only after a very large loss (see the proof). Others may sell because the year ends, without seeing
the price.

**What changed.** The January payer still seems to be there. Three things around this payer have changed; we tested none of them. *Tax years:* the Tax
Reform Act of 1986 gave all mutual funds a tax year that ends on 31 October. They then sold losers earlier (Gibson, Safieddine and Titman
[2000](https://doi.org/10.2307/2676209), abstract). Bhabra, Dhillon and Ramirez ([1999](https://doi.org/10.2307/3666300), abstract) find a stronger
January after the act and suspect the end of the lower tax on capital gains. Our data fit only in part: the autumn fall is 1.37% per month after the
sample and 0.59% in it, but the January gain did not grow (5.23% since publication, 6.79% in the sample). *Interest:* when it is low, saving a tax one
year sooner is worth little. Kang, Pekkala, Polk and Ribeiro
([2011](https://eprints.lse.ac.uk/43096/1/Stock%20prices%20under%20pressure%28published%29.pdf), p. 28) explain weak recent Januaries with this, not
with clever traders. For our bet this is a *hypothesis*. *Cheaper trading:* [Nasdaq](https://www.finra.org/rules-guidance/notices/01-20) stocks were
due to be priced in cents by 9 April 2001. That helps those who buy in December; we did not split our Januaries there. Kang and others suspect that
few traders keep money ready for a chance that comes once a year (p. 5).

**Why is the effect smaller?** *Luck or odd times:* probably a large part. Without the years before June 1943 the sample would have earned little more
than half of its 1.36%; but we picked those years after seeing them. *Trading costs* do not explain the fall, which is there before costs. *Readers of
the paper*, *cheaper trading* or *a risk that left* (the Depression?): our numbers cannot separate them.

## What Lean proves

[`LongTermReversal.lean`](LongTermReversal.lean) turns the paper's two hypotheses (p. 795) into a model: before the sort, prices move by more than the
news is worth; after it, a share of the error is corrected. A rule that uses only the past then earns, on average, the premium for risk of its stocks
plus a fixed share of the past gap between winners and losers. That share is zero if nobody overreacts. So if losers carry no higher premium for risk,
a profit means overreaction, which is the inference of the paper. And if people overreact, the choice with the wider past gap earns more on average,
at the same premium. Not proved: that people overreact, or that losers are as safe as winners. The model knows only these two sources and gives every
stock the same share of overreaction: sales under pressure are left out, and a bet that earns 1.10% in the smallest companies and 0.11% in the largest
does not fit one share for all. It has no seasons either, so January is outside it.

**What went wrong.** [`LongTermReversalOutcome.lean`](LongTermReversalOutcome.lean) sets one good month against eleven. A bet held all year pays
exactly when January earns more than the other months lose and the trades cost. Weighted by size, January brought 2.03% from 1981 to 2025 and the
average other month −0.15%, or 0.033% per month over the year (the first ten months of 2026 lift this to the 0.076% above). A gain is left only if
trading costs less than 0.033% per month, and the similar sort cost 0.13%. The second part is about the seller. Selling just before the rise is no
mistake exactly when a year of interest on the tax saved is worth at least the rise after tax. With a tax of 30%, interest of at most 5% (the example
of Kang and others, p. 2) and our January of 5.06%, the share must have lost more than 71% of the price paid. Without interest no loss is large
enough. So tax pays for the sale only if most of the money is already lost; whoever has lost less sells too cheaply. *Not shown by the data:* that
this cost belongs to this sort, that such uncertain averages are the true ones, that the seller would otherwise sell in January (waiting for years
costs more), that the money goes into the average stock, and what the seller had paid for the share.

## Deviations and limits

- **The strategy is similar, not identical**: five years of returns without the last, tenths of all exchanges, sorted anew each month. The paper ranks
  on three years and holds 35 NYSE stocks on each side for three years. Its average stock covers all stocks, ours only the sort.
- **Later data were opened before**, on 2026-12-23 in the old project, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml): the main effect and the version by size
  with its cost. We knew them, and a three-year sort in [another study here](../publication-decay/SIGNALS.md), when we wrote this design. The other
  effects and the seasons describe who earns and when; they are not blind tests. The authors themselves saw 1981 and 1982 in their other sorts (Table
  I, Figure 3).
- **The cost is an assumption**, as we found none published for this sort: that of momentum, 0.65% a month ([Novy-Marx and Velikov
  2016](https://doi.org/10.1093/rfs/hhv063), [authors' version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3), scaled down
  for a slower sort. The measured cost is from [Chen and Velikov (2023)](https://doi.org/10.1017/S0022109022000874).
- **What could overturn the result:** the choice of stocks. With NYSE stocks almost nothing is left over the year; in January tiny companies and
  recorded closing prices weigh most. More years could move *inconclusive* either way. Even a lower cost would not show a profit for the bet weighted
  by size.
