# Do long-term losers come back?

De Bondt and Thaler (1985), [Does the Stock Market Overreact?](https://doi.org/10.1111/j.1540-6261.1985.tb05004.x), *Journal of Finance* 40(3),
793–805. We read it in full, in a scan of the journal version on a [course page of Tulane
University](https://breesefine7110.tulane.edu/wp-content/uploads/sites/16/2015/10/Debondt-and-Thaler.pdf), and found no code by the authors. The
portfolios come from [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) and from the replication by [Chen and
Zimmermann](https://www.openassetpricing.com/) ([code](https://github.com/OpenSourceAP/CrossSection)).

> **Summary.** Stocks that have fallen for years do come back, but since 1981 only January shows it clearly. In that month they beat the average stock
> by 5.1%, after falling behind it from October to December. That looks like selling to lower a tax bill, not like the overreaction to news that the
> paper describes. The one who pays is probably the investor who sells in December, just before the rise. De Bondt and Thaler bought the worst stocks
> of three years, sold the best, and after three more years the losers were 24.6 points ahead, or 0.68% a month. Our version ranks on five years and
> made 1.36% a month in the paper's sample (0.56% and 0.69% in the sorts closest to theirs), but only 0.36% from 1981 to 2026, too little to tell from
> zero. Weighted by company size it comes to −0.23% a month after costs, which isn't clearly different from zero either.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **27%** of the effect is left (95% interval −26% to 123%). The drop is 0.99 (t = 1.79, p = 0.040).
- If the effect decayed exponentially from the end of the sample, its half-life is 8.76 years (95% interval: 0 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 98%. Had half of it gone, that would have shown as a drop with probability 33%. The smallest effect found with a probability of 80% is 0.97.
- If there was one sudden break, its most likely date is 1943-06, from 3.60 to 0.53 (p = 0.002, searched from 1937-10 to 2022-02).

![Long-term losers minus winners over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Long-term losers minus winners; Losers minus winners, stocks weighted by size*. The design was public in commit [`24920ef`](https://github.com/SamoraDC/AlphaOnTrial/blob/24920ef823/papers/long-term-reversal/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

If investors overreact to news, prices go too far and later come back, so the stocks that fell most should recover. De Bondt and Thaler turned this
into a bet. Every three years, from December 1932 to December 1977, they ranked the stocks of the New York Stock Exchange (NYSE) by their return over
the past three years, bought the 35 worst, sold the 35 best and waited. After 36 months the losers were 19.6% ahead of the average stock and the
winners about 5.0% behind, a gap of 24.6% (t = 2.20, p. 799). Most of it was earned in January, but the authors still call overreaction "qualitatively
different from the January effect" (p. 800).

How far you look back decides which way to bet. On a single month the same bet is [short-term reversal](../short-term-reversal), and over one year the
sign flips ([momentum](../momentum)).

## Reproduction

The paper adds up 36 monthly returns. We take the average per month, so 24.6% becomes 0.68% and no two observations overlap. Our main effect earns
1.36%, twice as much, and the verdict is only *partly*. But it uses another sort. With sorts closer to the paper's, the effect is about as large as
theirs:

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

Sort into fifths on three years of returns and you land close to the paper, whether you take all stocks or only those of the NYSE, and also for
January and the other months separately. Tenths are more extreme and earn more, as the paper predicts. The last step, up to 1.36%, changes two things
at once: five years instead of three, and portfolios built by French instead of Chen and Zimmermann. We can't separate the two, but the paper's own
five-year sorts did not earn more after 36 months (23.0%, Table I).

January already dominates in these years. Three Januaries bring 20.7 of the paper's 24.6 points. Ours bring 9.78% each, while our other months earn
0.59% each, not clearly above zero (t = 1.5). Both sides of the bet contribute, the losers more than the winners. If we add up our returns the way the
authors do, the gap after 36 months is 48.9%, and it is above zero in 13 of 16 periods ([table](results/paper_test.csv)).

The bet also earned most in small and cheap shares. Without those below five dollars the three-year sort falls from 0.69% to 0.31%. In the smallest
fifth of companies the bet earns 1.10%, while the largest fifth shows nothing (0.11%, t = 0.5, [table](results/sizes.csv)). The authors argue against
such a "small-firm phenomenon" (p. 799). Weighted by size, nothing is left once the [size and value factors](../value-and-size) are held constant
(0.012%, [table](results/factors.csv)). With equal weights 0.41% is left (t = 1.7).

## After the sample

The January rebound is still there. Since 1981 losers have beaten the average stock by 5.06% in that month, against 6.79% in the sample. For the rest
of the year they show no gain:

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

From February to September losers gain nothing that we can see, and from October to December they fall behind by 1.37% a month. Over the whole year
this nearly cancels: 0.10% a month is left (t = 0.4). The full bet, losers minus winners, was not clearly above zero outside January even in the
sample, so there was *nothing to follow*, and since then it has earned −0.22%.

This is hard to square with the paper's story. Prices should correct a wrong opinion in any month, so a gain that comes only in January is not the
overreaction that the authors describe.

The gain also depends on which stocks you hold. In January the bet earns 4.83% in the smallest fifth of companies and 0.96% in the largest, and over
the whole year no size is clearly above zero. With three-year sorts it is 6.04% in January for all stocks and 1.54% for those above five dollars. NYSE
stocks alone, the paper's market, still have 3.45% in January but show almost nothing over the year (0.076%, t = 0.3). So the choice of stocks could
overturn our answer. In January tiny companies and recorded closing prices weigh most.

Taking the year as a whole, losers have beaten winners by 0.36% a month since 1981. That is 27% of what they earned in our sample, and with size and
value held constant it shrinks to 0.24% (t = 0.9). Our 1.36% has probably not lasted: an unchanged effect would have shown with a probability of 98%,
and luck alone would rarely cause such a drop (p = 0.040). But it isn't shown to be gone. Zero and the paper's 0.68% both lie in the interval (−0.32%
to 1.05%), and a bet of the paper's size would often go unseen, because an effect must reach 0.97% to be found in 80% of cases. Added up the authors'
way, 15 later periods of three years give a gap of 14.6% (t = 1.5). In the figure the last three blocks, from 2011, lie below zero, but each interval
still contains it. More years could move our *inconclusive* either way.

Why did it shrink? Luck or odd times in the first years are probably a large part of the answer. The most likely break is June 1943, long before the
article, with 3.60% a month before it and 0.53% after. The first ten years earned more than half of the sample's total, and the first of the 16 test
periods, 1933 to 1935, alone more than a quarter. Without the years before June 1943 the sample would have made little more than half of its 1.36%,
but we picked those years after seeing them. Trading costs don't explain the fall, which is there before costs. Our numbers can't separate readers of
the paper, cheaper trading and a risk that has gone away (that of the Depression, perhaps). They can't even show whether the article mattered: the bet
earned 0.71% between the sample and the article (interval −1.17% to 2.59%) and 0.33% after it. Any speed of decay fits as well.

## Can it be traded?

Weighted by size, the bet has made 0.076% a month since 1981. We charge 0.31% for trading, which leaves −0.23%. The interval, −0.92% to 0.45%, has
room for a small profit, but nothing points to one, and the bet wasn't clear in the sample either. The main problem is that there was so little to
earn. Our cost is an assumption and probably too high. A similar sort on three years cost 0.13% from 1981 to 2017 ([table](results/costs.csv)), but
that is still more than the bet earned, so a lower cost would not turn this into a profit that we could show.

With equal weights the January gain is largest in tiny companies, where little money can be invested and a trade is expensive. We have no cost for
them. Part of this gain could perhaps never be earned: closing prices tend to be bids in December and asks in early January, so the data show a gain
that no trader can get, above all in low-priced stocks (Keim [1989](https://ideas.repec.org/p/fth/pennfi/22-89.html), abstract). Holding the bet only
in January avoids the bad months, but then both sides must be bought and sold again each year, and we did not test it. Fees for borrowing the winners
are left out everywhere.

## Who pays

The likely loser is the investor who sells a losing stock just before the new year. We can't see them, because prices show when somebody pays and not
who. But we do see the bill. Sellers at the end of the year miss the 5.06% of January, after the stock has fallen behind by 1.37% a month since
October (t = −4.3). The paper saw the same two movements (p. 803). Holding losers all year costs nothing that we can see. Owners of winners have
earned 0.26% a month less than the average stock, which is just clear of zero (t = 2.1), and since publication the gap is 0.22% (t = 1.7).

For the sellers themselves we have to rely on other studies. Private clients of Merrill Lynch bought less than normal, compared with their sales, in
late December and more than normal in early January, from 1971 to 1985 (Ritter [1988](https://doi.org/10.1111/j.1540-6261.1988.tb04601.x), abstract).
Tax gives them a reason, since a loss sold by December cuts this year's bill. The pattern was weaker when the law gave a reason to sell earlier in the
year (Poterba and Weisbenner [2001](https://doi.org/10.1111/0022-1082.00328), abstract). George and Hwang
([2007](https://doi.org/10.1111/j.1540-6261.2007.01295.x), [draft of 2006](https://www.bauer.uh.edu/tgeorge/papers/gh5-paper.pdf), pp. 17 and 36–37)
find that losers come back only in January, and that nothing comes back in Hong Kong, which does not tax such gains. They explain winners by tax too:
owners put off selling, so the price stays too high. That should show outside January, and in our data it does only weakly (0.30% from February to
September, t = 1.8).

Tax alone may not be enough. De Bondt and Thaler ask why losers rebound again in later Januaries, and by more than they fell (p. 804). And tax pays
for giving up 5% only after a very large loss, as the proof below shows. Others may sell out of habit, because the year ends, without looking at the
price. That last part is only our guess.

The authors themselves had other losers in mind, people who misjudge news: "most people tend to 'overreact' to unexpected and dramatic news events"
(p. 793). Risk is not the reason, they say, since winners had the higher beta, 1.369 against 1.026 (p. 801). January stays unexplained (p. 804).

The December seller still seems to be there, although some things around them have changed. We tested none of these changes. The Tax Reform Act of
1986 gave all mutual funds a tax year that ends on 31 October, and they then sold losers earlier (Gibson, Safieddine and Titman
[2000](https://doi.org/10.2307/2676209), abstract). Bhabra, Dhillon and Ramirez ([1999](https://doi.org/10.2307/3666300), abstract) find a stronger
January after the act and suspect the end of the lower tax on capital gains. Our data fit only in part. The autumn fall went from 0.59% a month in the
sample to 1.37% after it, but the January gain did not grow. Low interest may play a part too, because saving a tax one year sooner is then worth
little. Kang, Pekkala, Polk and Ribeiro ([2011](https://eprints.lse.ac.uk/43096/1/Stock%20prices%20under%20pressure%28published%29.pdf), p. 28)
explain weak recent Januaries with this and not with clever traders, but for our bet it is a hypothesis. They also suspect that few traders keep money
ready for a chance that comes once a year (p. 5).

## What Lean proves

When does a profit from past losers mean that investors overreacted? Take the paper's two hypotheses (p. 795) as a model: prices first move by more
than the news is worth, and later a share of the error is corrected. A rule that uses only the past then earns, on average, the risk premium of its
stocks plus a fixed share of the past gap between winners and losers ([`LongTermReversal.lean`](LongTermReversal.lean)). The share is zero if nobody
overreacts. So if losers carry no higher risk premium, a profit does mean overreaction, which is the inference of the paper. And if people overreact,
the choice with the wider past gap earns more on average, at the same premium.

That people do overreact, or that losers are as safe as winners, is not proved. The model leaves out sales under pressure, and it has no seasons, so
January is outside it. It also gives every stock the same share of overreaction, which doesn't fit a bet that earns 1.10% in the smallest companies
and 0.11% in the largest.

[`LongTermReversalOutcome.lean`](LongTermReversalOutcome.lean) sets the one good month against the other eleven. A bet held all year pays if, and only
if, January earns more than the other months lose and the trades cost. Weighted by size, January brought 2.03% from 1981 to 2025 and the average other
month −0.15%, or 0.033% a month over the year. (The first ten months of 2026 lift this to the 0.076% above.) Trading would have to cost less than
0.033% a month to leave a gain, and the similar sort cost 0.13%.

The same file looks at the seller. Selling just before the rise is no mistake exactly when a year of interest on the tax saved is worth at least the
rise after tax. With a tax of 30%, interest of at most 5% (the example of Kang and others, p. 2) and our January of 5.06%, the share must have lost
more than 71% of the price paid. Without interest no loss is large enough. So tax justifies the sale only if most of the money is already lost, and an
investor who has lost less sells too cheaply. The data don't show that the 0.13% belongs to this sort, that such uncertain averages are the true ones,
that the seller would otherwise sell in January (waiting for years costs more), that the money goes into the average stock, or what the seller had
paid for the share.

## Deviations and limits

- Known before the design: the main effect and the version by size with its cost, which were opened on 2026-12-23 in the old project, under the
  protocol of commit [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml), and a three-year sort in
  [another study here](../publication-decay/SIGNALS.md). The other effects and the seasons describe who earns and when; they are not blind tests. The
  authors themselves saw 1981 and 1982 in their other sorts (Table I, Figure 3).
- Our strategy is only similar to the paper's: five years of returns without the last, tenths of all exchanges, sorted anew each month. The paper
  ranks on three years and holds 35 NYSE stocks on each side for three years. Its average stock covers all stocks, ours only those in the sort.
- We found no published cost for this sort. The 0.31% is the cost of momentum, 0.65% a month ([Novy-Marx and Velikov
  2016](https://doi.org/10.1093/rfs/hhv063), [authors' version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf), Table 3), scaled down
  for a slower sort. The measured cost of the similar sort is from [Chen and Velikov (2023)](https://doi.org/10.1017/S0022109022000874).
