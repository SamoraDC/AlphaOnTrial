# Do cheap and small companies earn more?

Fama and French (1993), [Common risk factors in the returns on stocks and bonds](https://doi.org/10.1016/0304-405X%2893%2990023-5), *Journal of
Financial Economics* 33(1), 3–56 ([copy](https://www.bauer.uh.edu/rsusmel/phd/Fama-French_JFE93.pdf) on a course page). The authors published no code,
but the portfolios are their own, from [Kenneth French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html).

> **Summary.** Another 35 years of data don't settle whether value is dead. Fama and French found that cheap companies, those with a high book value
> for their price, beat expensive ones by 0.40% a month, and they read this as pay for a shared risk. We get 0.38% for the same years, 1963 to 1991,
> and 0.23% since then, with swings so large that the true premium may be zero or as big as before. A follower who bought the cheap companies and
> shorted the expensive ones lost 58% between 2007 and 2020 and has not recovered yet. The premium of small companies was never clear, and after costs
> we can't show a profit in either. In the sample the losers were probably buyers of fashionable growth stocks. From 2007 to 2020 it was the other
> side, the investors who had bet on cheap ones.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | Before the sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
|  | 1963-07 to 1991-12 | 1963-07 to 1991-12 | 1926-07 to 1963-06 | 1992-01 to 2026-10 | 1992-01 to 1993-02 | 1993-03 to 2026-10 |
| **Value: high minus low book-to-market**, % per month | 0.40 (2.9)\* | 0.38 (2.4)\* | 0.45 (1.9) | 0.23 (1.0) | 2.37 (1.4) | 0.16 (0.7) |
| … the same after trading costs |  | 0.32 (2.0) | 0.40 (1.7) | 0.18 (0.8) | 2.31 (1.4) | 0.10 (0.5) |
| Size: small minus big companies, % per month | 0.27 (1.7) | 0.26 (1.1) | 0.20 (1.1) | 0.050 (0.4) | 0.39 (0.6) | 0.038 (0.3) |
| … the same after trading costs |  | 0.20 (0.9) | 0.14 (0.8) | −0.0072 (−0.1) | 0.33 (0.5) | −0.019 (−0.1) |
| Value companies minus the average group, % per month |  | 0.19 (2.7)\* | 0.26 (1.9) | 0.12 (1.1) | 1.15 (1.3) | 0.082 (0.8) |
| Average group minus growth companies, % per month |  | 0.18 (2.1) | 0.19 (1.8) | 0.12 (0.9) | 1.22 (1.5) | 0.077 (0.6) |
| Movement of 25 portfolios explained by size and value, beyond the market, points of R² | 15.2 | 14.0 (9.0)\* | 11.0 (5.0)\* | 20.8 (5.1)\* |  | 20.4 (4.9)\* |
| Earnings-yield premium explained by size and value, beyond the market, % per month (data 1951-07 to 2026-10) | 0.62 | 0.58 (2.9)\* | 0.23 (1.3) | 0.26 (1.1) |  | 0.20 (0.8) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **62%** of the effect is left (95% interval −75% to 543%). The drop is 0.14 (t = 0.53, p = 0.30).
- If the effect decayed exponentially from the end of the sample, its half-life is 22.9 years (95% interval: 0 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 36%. Had half of it gone, that would have shown as a drop with probability 17%. The smallest effect found with a probability of 80% is 0.66.
- If there was one sudden break, its most likely date is 2007-02, from 0.47 to −0.090 (p = 0.48, searched from 1966-09 to 2023-09).

![Value: high minus low book-to-market over time](results/effect.svg)

Data: 26 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Value: high minus low book-to-market; Size: small minus big companies*. The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/value-and-size/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Fama and French sort companies by book-to-market, which is what a company is worth in its accounts divided by its price on the stock market. A high
ratio means a cheap company ("value"), a low one an expensive company ("growth"). From July 1963 to December 1991 value beat growth by 0.40% a month,
and small companies beat big ones by 0.27%. The first trade is known as HML (high minus low), the second as SMB (small minus big).

Together with the market, these two account for 93% of the movement of 25 stock portfolios and for almost all differences between their average
returns. The authors conclude that both premiums are the pay for shared risks.

## Reproduction

The numbers nearly agree, and the gap is about the size of the revisions in the library itself. In 22 [old
editions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors_archive.html) of it, value earns between 0.38% and 0.40% in
the paper's months ([table](results/editions.csv)). Computed as in the paper, value has t = 2.75, not 2.91. The table above shows 2.4 because our
error margin also allows for good and bad months that come in runs.

The model works as printed, too ([table](results/pricing.csv)). The market alone leaves 0.26% a month of the average portfolio's return unexplained,
as in the paper, and size and value cut this to 0.094% (0.088% in the paper). A joint test of all portfolios doesn't reject the three factors (p =
0.085). In the paper the test just rejects them, but there it includes seven bond portfolios as well (Table 9c). The authors' "most interesting" check
(p. 47) sorts companies by earnings yield, their profit divided by their price. The fifth with the highest yield beats the lowest by 0.49% a month
beyond the market (0.66% in the paper), and size and value explain all of it.

## After the sample

We can't say that value is dead, and we can't say that it is alive. Since 1992 it has made 0.23% a month, 62% of the old premium, but the interval
runs from −0.23% to 0.70%. The true premium may be zero, and it may be larger than before. 35 years are too few to decide this: had nothing changed at
all, the premium would have shown with a probability of only 36%. A few very good or very bad years could change the answer. So could another measure
of cheapness, such as price compared with sales, which we did not test.

It is not even clear that the premium fell (p = 0.30). Nothing visible happened when the paper appeared. The average since publication is 0.16%, yet
in the figure the first three blocks of five years after the sample lie above the paper's line, with wide intervals. The bad years came later. The
most likely break is February 2007, from 0.47% to −0.09%, though the test does not confirm it (p = 0.48). Money invested in the premium lost 58% from
January 2007 to September 2020 and had not come back by October 2026, the longest and deepest fall since 1926 ([table](results/losses.csv)). The
January premium shrank most, from 2.6% to 0.11%, while the other months gave 0.18% and then 0.24% ([table](results/parts.csv)). We noticed this after
the opening and did not test it.

For size there was *nothing to follow*. It was not clearly above zero in the sample, nor in the paper (t = 1.73).

The shared movement is still there. Beyond the market, size and value now add 20.8 points of R², up from 14.0 in the sample. But whether it is still
paid is in doubt. The joint test now rejects the three factors as an explanation of the average returns, and the earnings-yield check is inconclusive,
with 0.26% a month of that premium explained (t = 1.1).

## Can it be traded?

Trading is not what stands in the way of value. The portfolios change once a year, which costs 0.055% a month out of 0.23%. But the 0.18% that is left
swings so much (t = 0.8) that we can't call it a profit. Size fails on its own: it makes 0.050% before costs and costs 0.057%.

These costs are averages over 1963 to 2013 for exactly these portfolios, rounded up, from Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063), section 3.2 of the [authors' version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf)). The
effect of large orders on the price and the fee for borrowing shares are not in them.

A large fund would also run out of room. Half of HML is small companies, and these now make up only 0.95% (value) and 0.86% (growth) of the total
value of the six groups ([table](results/companies.csv)). For a more spread-out value strategy the same article estimates room for about 50 billion
dollars on each side at the end of 2012 (Table 7). A small trader has no such limit. Among big companies value has made only 0.11% a month since 1992
(t = 0.5), among small ones 0.36% (t = 1.4).

## Who pays

That depends on the years. In the sample it was probably the buyers of growth stocks, who earned 0.18% a month less than the average group (t = 2.1,
just short of clear), while value companies earned 0.19% more (t = 2.7). From 2007 to 2020 the roles changed: followers of the rule lost, and owners
of growth stocks won. Since 1992 as a whole it is 0.12% on each side, neither clear.

Fama and French see no loser at all, only a price for risk. Value companies have poor earnings for years, and their shares move together. Growth
stocks earn less because "they hedge against the common factor in returns related to relative profitability" (p. 53), so their owners pay for a kind
of insurance. The authors themselves call such stories suggestive only (p. 53). We see no sign of it in our data. In the worst tenth of market months
value beat growth by 2.4% in the sample and by 1.0% since (t = 0.6), so growth stocks did not protect when the market fell. Lakonishok, Shleifer and
Vishny ([1994](https://doi.org/10.1111/j.1540-6261.1994.tb04772.x),
[copy](https://lsvasset.com/pdf/research-papers/Contrarian-Investment-Extrapolation-and-Risk.pdf)) find none either (pp. 1567–1569).

They suspect habits. People expect past growth to go on, and fund managers prefer shares that are easy to defend (pp. 1575–1576). Later papers did
find such owners. Growth stocks that many US institutions were entering earned 0.72% a month less than market and size explain, and those they were
leaving 0.30% less (1982 to 2012, all companies weighted equally, from Edelen, Ince and Kadlec, [2016](https://doi.org/10.1016/j.jfineco.2016.01.002),
Table 4 of the [draft of
2014](https://www.unsw.edu.au/business/sites/default/files/seminars-conferences/R-Edele-Institutional-Investors-and-Anomalies.pdf)). Almost no US fund
holds mainly cheap stocks (Lettau, Ludvigson and Manoel, [2018](https://ideas.repec.org/p/nbr/nberwo/25381.html)). In Sweden, from 1999 to 2007,
owners of growth stocks had more debt and riskier incomes (Betermier, Calvet and Sodini, [2017](https://doi.org/10.1111/jofi.12473)). That last
finding fits a fair price for risk, since people who may lose their job avoid companies that suffer at the same time.

How did value lose so much after 2007? From July 2007 to June 2020 growth stocks became more expensive compared with value stocks than at any time
since 1963, and this cost value 7.2 points a year. The rest of its return was 1.1% a year, against 5.9% before (Arnott et al.,
[2021](https://doi.org/10.1080/0015198X.2020.1842704), [copy](https://people.duke.edu/~charvey/Research/Published_Papers/P149_Reports_of_values.pdf),
pp. 55–59; two authors work for an investment firm with a commercial interest). This says how value lost and not why. Part of it may be a matter of
accounting. Brands and research that a company builds itself do not count as book value, and if they are counted, two fifths of the loss disappear (p.
53 of the same article).

Traders may have played a part as well, but for value that is a hypothesis. Many signals together lost about half of their average return after prices
went to cents in 2001 (Chordia, Subrahmanyam and Tong, [2014](https://doi.org/10.1016/j.jacceco.2014.06.001)), and yet value did well until 2006.

Our own numbers rule out trading costs, because the average is lower even before them. As far as we can see, the risk has not vanished either, since
the shared movement is still there. What we cannot separate is luck (a sample that was too good, or bad years since) and followers who slowly bid the
premium away. Nor do we see whether the old losers left.

## What Lean proves

The paper's argument is that a premium needs a shared risk. Suppose that one rule prices every stock, bought or sold short, namely what a dollar is
worth to investors in good and in bad times. Suppose also that company news can be diversified away. Then the premiums that common factors leave
unexplained stay small when added up, however many stocks there are. So if two equally weighted groups with equally many companies differ in expected
return, and the groups are large enough for the size of this gap, they must differ in their sensitivity to a common factor.
[`ValueAndSize.lean`](ValueAndSize.lean) proves this, and it also proves that the intercepts are the right test: if the factors can be bought and no
mix of them is free of risk, they explain every expected return if, and only if, all intercepts (what the factors leave over) are zero. It does not
prove that prices are rational (a shared mistake also moves shares together), nor that a shared risk must be paid.

Even a fair premium is slow to see, and that is the subject of [`ValueAndSizeOutcome.lean`](ValueAndSizeOutcome.lean). With the same rule for prices
and uncorrelated months, no strategy with weights fixed in advance, of however many stocks, is expected to reach a t-value of two in 418 months unless
fair prices allow an annualised Sharpe ratio above 0.33, a limit that nobody observes. To expect the sample's 2.4 in 342 months, the limit must be
above 0.44. The rest needs no such rule. A premium with the size and swings of the later years takes more than 1530 months, 127 years, before a
t-value of two can be expected. Even the whole old premium would be expected to reach only 1.7 in the later months.

## Deviations and limits

- Known before the design: the later results of value and size. The old project had tested both on 2026-12-23, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml), with an older error formula: 0.23% a month
  (t = 1.2) and 0.05% (t = 0.4) for 1992 to 2026, 0.45% (t = 2.1) and 0.20% (t = 1.2) for 1926 to 1963. It had also opened the earnings-yield premium
  after March 1971 and two index funds after May 2000 ([report](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/README.md)). The other
  effects and all tables were chosen after that, before their later numbers were seen. We also knew months before 1963, averages to 2013 (from the
  cost article), the last months (from the library) and the bad years of value after 2007.
- The costs were raised after that opening, from 0.05% for value and 0.04% for size, which are the costs of strategies built from tenths of the
  market.
- The returns assume that every growth stock can be sold short.
- Two effects say less than they seem to. More factors hardly ever lower the R², and these factors are made of the same companies as the 25
  portfolios, so the size of the rise counts and its t-value does not. The explained earnings yield is mostly value again.
- Bonds are left out, and the data differ a little. The paper's market holds only companies with accounts (p. 10), and it uses a company only after
  two years, to avoid a bias towards companies that survived (p. 9). The
  [library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html) takes all US companies as the market and mentions
  no wait. Since 2016 its files no longer add deferred taxes to book value for fiscal years from 1993 on
  ([notes](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)).
- The ideas were public before 1993, in articles of 1981 and 1985 that the paper names (p. 3).
