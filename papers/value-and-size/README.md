# Do cheap and small companies earn more?

Fama and French (1993), [Common risk factors in the returns on stocks and bonds](https://doi.org/10.1016/0304-405X%2893%2990023-5),
*Journal of Financial Economics* 33(1), 3–56 ([copy](https://www.bauer.uh.edu/rsusmel/phd/Fama-French_JFE93.pdf) on a course page). No code
was published; the portfolios are the authors' own ([library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)).

> **Summary.** The paper says that cheap companies (a high book value for their price) and small ones earn more because they share a risk. We
> reproduce it: from 1963 to 1991 cheap companies earned 0.38% a month more than expensive ones (0.40% in the paper); the gain of small ones was never
> clear. After the sample the premium of cheap companies was 0.23%, but it swings so much that it may be as large as before or gone: we cannot say
> that "value" is dead. A profit after costs is not shown, and whoever bought cheap companies and sold expensive ones lost 58% between 2007 and 2020
> and has not recovered yet. In the sample the payers were probably people who bought fashionable, expensive companies (growth stocks); from 2007 to
> 2020 those who bet on the cheap ones paid.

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

\* the 95% interval excludes “no effect”.

- Left after the sample: **62%** of the effect in the sample (95% interval −75% to 543%). The drop is 0.14 (t = 0.53, p = 0.30).
- Half-life, if it decayed exponentially from the end of the sample: 22.9 years (95% interval: 0 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 36%; the smallest effect that would be found with a probability of 80% is 0.66. If half of the effect were lost, this would show as a drop with probability 17%, and as *decayed* less often, since the effect must then also stay above zero.
- Most likely single break: 2007-02, from 0.47 to −0.090, p = 0.48 (searched from 1966-09 to 2023-09).

![Value: high minus low book-to-market over time](results/effect.svg)

Data: 26 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Value: high minus low book-to-market; Size: small minus big companies*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Book-to-market is what a company is worth in its accounts, divided by its price on the stock market: high for cheap companies ("value"), low for
expensive ones ("growth"). From July 1963 to December 1991 value beat growth by 0.40% per month and small companies beat big ones by 0.27%. HML (high
minus low) is the first of these trades, SMB (small minus big) the second. With the market they account for 93% of the movement of 25 stock portfolios
and almost all differences between their average returns. The authors conclude that both premiums are the pay for shared risks.

## Reproduction

The numbers nearly agree. In the same months value earns 0.38% in the lowest and 0.40% in the highest of 22 [old
editions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors_archive.html) of the library
([table](results/editions.csv)): the gap is about the size of the revisions. Computed as in the paper, value has t = 2.75, not 2.91 (t is an estimate
divided by its error; about two is needed to call it clear). The table above shows 2.4 because our error margin also allows for good and bad months
that come in runs.

The model works as printed ([table](results/pricing.csv)). The market alone leaves 0.26% per month of the average portfolio's return unexplained, as
in the paper, and size and value cut this to 0.094% (paper: 0.088%). A joint test of all portfolios does not reject the three factors (p = 0.085, the
probability of gaps this large by luck alone); in the paper, with seven bond portfolios added, the test just rejects them (Table 9c). In the "most
interesting" check (p. 47), the fifth of companies with the highest earnings yield (profit divided by price) beats the lowest by 0.49% beyond the
market (paper: 0.66%); size and value explain it all.

## After the sample

**The data show neither that value is alive nor that it is dead.** Since 1992 it earned 0.23% per month, 62% of the old premium. The interval is
−0.23% to 0.70%: the premium may be zero, and it may be larger than before. 35 years are too few: an unchanged premium would show with a probability
of only 36%, the loss of half of it with 17%.

**It is not even shown that it fell** (p = 0.30), and nothing visible happened when the paper appeared. The average since publication is 0.16%, but in
the figure the first three blocks of five years after the sample lie above the paper's line, but their intervals are wide. The bad years came later:
the most likely break is February 2007, from 0.47% to −0.09%, and the test cannot confirm it (p = 0.48). Money invested in the premium lost 58% from
January 2007 to September 2020 and had not come back by October 2026, the longest and deepest fall since 1926 ([table](results/losses.csv)).

**Size had nothing to follow:** it was not clearly above zero in the sample, nor in the paper (t = 1.73). **The shared movement is still there, but
its pay is in doubt.** Beyond the market, size and value add 20.8 points of R² (the share of the movement explained), after 14.0 in the sample, but
the joint test now rejects the three factors as an explanation of the average returns. The earnings-yield check is inconclusive: size and value
explain 0.26% per month of that premium (t = 1.1).

## Can it be traded?

**A profit is not shown.** For value the reason is too little evidence, not the cost: 0.18% per month is left after costs (t = 0.8), hidden by large
swings. For size the estimate itself is too small: 0.050% before costs, less than the cost. The portfolios change once a year, so trading is cheap:
0.055% per month for HML and 0.057% for SMB, the averages for these very portfolios over 1963 to 2013 in Novy-Marx and Velikov
([2016](https://doi.org/10.1093/rfs/hhv063), section 3.2 of the [authors' version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf)),
rounded up. Left out are the effect of large orders on the price and the fee for borrowing shares. Half of HML is small companies, now 0.95% (value)
and 0.86% (growth) of the total value of the six groups ([table](results/companies.csv)). This is no limit for a small trader, but it is one for a
large fund. For a more spread-out value strategy the same article estimates room for about 50 billion dollars on each side at the end of 2012 (Table
7). Among big companies value earned 0.11% per month since 1992 (t = 0.5), among small ones 0.36% (t = 1.4).

## Who pays

**In the authors' view** there is no loser, only a price for risk. Value companies have poor earnings for years, and their shares move together.
Growth stocks earn less because "they hedge against the common factor in returns related to relative profitability" (p. 53): their owners pay for
a kind of insurance. The authors call such stories suggestive only (p. 53).

**In the data** owners of growth stocks earned 0.18% per month less than the average group in the sample (t = 2.1, just short of clear), and
value companies 0.19% more (t = 2.7); since 1992 it is 0.12% on each side, neither clear. Growth stocks did not protect when the market fell: in
its worst tenth of months value beat growth by 2.4% in the sample and by 1.0% since (t = 0.6). The January premium shrank most, from 2.6% to
0.11%; the other months gave 0.18% and then 0.24% ([table](results/parts.csv)). We noticed this after the opening and did not test it.

**Why they accept it.** Lakonishok, Shleifer and Vishny ([1994](https://doi.org/10.1111/j.1540-6261.1994.tb04772.x),
[copy](https://lsvasset.com/pdf/research-papers/Contrarian-Investment-Extrapolation-and-Risk.pdf)) find no sign of insurance either (pp.
1567–1569). They suspect habits: people expect past growth to go on, and fund managers prefer shares that are easy to defend (pp. 1575–1576).
Later work found such owners (*evidence of other papers, not ours*): *Institutions.* Growth stocks that many US institutions were entering earned
0.72% per month less than market and size explain, those they were leaving 0.30% less, 1982 to 2012, all companies weighted equally (Edelen, Ince
and Kadlec, [2016](https://doi.org/10.1016/j.jfineco.2016.01.002), Table 4 of the [draft of
2014](https://www.unsw.edu.au/business/sites/default/files/seminars-conferences/R-Edele-Institutional-Investors-and-Anomalies.pdf)). Almost no US
fund holds mainly cheap stocks (Lettau, Ludvigson and Manoel, [2018](https://ideas.repec.org/p/nbr/nberwo/25381.html)). *Households.* In Sweden,
1999 to 2007, owners of growth stocks had more debt and riskier incomes (Betermier, Calvet and Sodini,
[2017](https://doi.org/10.1111/jofi.12473)). That fits a fair price: whoever may lose a job avoids companies that suffer at the same time.

**What changed.** *Prices (evidence):* from July 2007 to June 2020 growth stocks became more expensive compared with value stocks than at any time
since 1963. This cost value 7.2 points a year; the rest of its return was 1.1% a year, after 5.9% before (Arnott et al.,
[2021](https://doi.org/10.1080/0015198X.2020.1842704), [copy](https://people.duke.edu/~charvey/Research/Published_Papers/P149_Reports_of_values.pdf),
pp. 55–59; two authors work for an investment firm with a commercial interest). So the roles changed: followers of the rule lost, and owners of growth
stocks won. That says how value lost, not why. *Accounts (evidence, same source):* brands and research that a company builds itself do not count as
book value. If they are counted, two fifths of the loss disappear (p. 53). *Trading (evidence for many signals together, hypothesis for value):* their
average return about halved after prices went to cents in 2001 (Chordia, Subrahmanyam and Tong,
[2014](https://doi.org/10.1016/j.jacceco.2014.06.001)). But value did well until 2006.

**What our numbers can separate.** The lower average does not come from trading costs: it is lower even before them. As far as we can see, it does not
come from a risk that vanished either: the shared movement is still there. Our numbers cannot separate two other causes: luck (a sample that was too
good, or bad years since) and followers who slowly bid the premium away. Nor do they show whether the old losers left.

## What Lean proves

[`ValueAndSize.lean`](ValueAndSize.lean) proves the argument. *A premium needs a shared risk:* suppose that one value of a dollar (what a dollar is
worth to investors in good and in bad times) prices every stock, bought or sold short, and that company news can be diversified away. Then the
premiums that common factors leave unexplained stay small when added up, however many stocks there are. So if two equally weighted groups with equally
many companies differ in expected return, and the groups are large enough for the size of this gap, they must differ in their sensitivity to a common
factor. *The intercepts are the test:* if the factors can be bought and no mix of them is free of risk, they explain every expected return exactly
when all intercepts (what the factors leave over) are zero. The file does not prove that prices are rational (a shared mistake also moves shares
together), nor that a shared risk must be paid.

**Why it cannot be told.** [`ValueAndSizeOutcome.lean`](ValueAndSizeOutcome.lean): *a fair premium is slow to see.* With the same rule for prices and
uncorrelated months, no strategy with weights fixed in advance, of however many stocks, is expected to reach a t-value of two in 418 months unless
fair prices allow a yearly Sharpe ratio (return per unit of risk) above 0.33, a limit that nobody observes. To expect the sample's 2.4 in 342 months,
the limit must be above 0.44. The other results do not need that rule: a premium with the size and swings of the later years needs more than 1530
months, 127 years, before a t-value of two can be expected. Even the whole old premium would be expected to reach only 1.7 in the later months.

## Deviations and limits

- **Some later results were known.** The old project tested value and size on 2026-12-23, under the protocol of commit
  [`875fbf2`](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/config/research/protocol.toml): 0.23% per month (t = 1.2) and 0.05% (t =
  0.4) for 1992 to 2026, 0.45% (t = 2.1) and 0.20% (t = 1.2) for 1926 to 1963, with an older error formula. It also opened the earnings-yield premium
  after March 1971 and two index funds after May 2000 ([report](https://github.com/SamoraDC/AlphaOnTrial/blob/42706b2/legacy/README.md)). The other
  effects and all tables were chosen after that, before their later numbers were seen. Also known: months before 1963, averages to 2013 (cost
  article), the last months (library), bad years of value after 2007.
- **The costs were raised after that opening,** from 0.05% for value and 0.04% for size, which are the costs of strategies built from tenths of the
  market.
- **Two effects say less than they seem to.** More factors hardly ever lower the R², and these factors are made of the same companies as the 25
  portfolios. So the size of the rise counts, not its t-value. The explained earnings yield is mostly value again.
- **The ideas were public before 1993,** in articles of 1981 and 1985 that the paper names (p. 3). **The data differ a little.** Bonds are left out.
  The paper's market holds only companies with accounts (p. 10), and it uses a company only after two years, to avoid a bias towards companies that
  survived (p. 9); the [library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html) takes all US companies as the
  market and mentions no wait. Since 2016 its files no longer add deferred taxes to book value for fiscal years from 1993 on
  ([notes](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)).
- **What could overturn this.** A few very good or bad years, since the interval holds both zero and the whole old premium. Another measure of
  cheapness, such as price compared with sales, which we did not test. And the returns assume that every growth stock can be sold short.
