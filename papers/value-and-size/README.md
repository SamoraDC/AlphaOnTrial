# Do cheap and small companies earn more?

Fama and French (1993), [Common risk factors in the returns on stocks and bonds](https://doi.org/10.1016/0304-405X%2893%2990023-5),
*Journal of Financial Economics* 33(1), 3–56 ([copy](https://www.bauer.uh.edu/rsusmel/phd/Fama-French_JFE93.pdf) on a course page). No code
was published; the portfolios are the authors' own ([library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)).

> **Resumo.** TODO after opening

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
- Half-life, if it decayed exponentially from the end of the sample: 22.9 years (95% interval 0 to never).
- What these data can show: an unchanged effect would come out above zero with probability 36%; the smallest effect found with 80% is 0.66. The loss of half of it would show as a drop with probability 17%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 2007-02, from 0.47 to −0.090, p = 0.48 (searched from 1966-09 to 2023-09).

![Value: high minus low book-to-market over time](results/effect.svg)

Data: 26 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-23, in the old project, under the protocol of commit `875fbf2`: *Value: high minus low book-to-market; Size: small minus big companies*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

Book-to-market is what a company is worth in its accounts over its price: high for cheap companies ("value"), low for expensive ones
("growth"). From July 1963 to December 1991 value beat growth by 0.40% per month and small companies beat big ones by 0.27%. HML buys
high and sells low book-to-market, SMB buys small and sells big companies. With the market they account for 93% of the movement of 25
stock portfolios and almost all differences between their average returns. The conclusion: both premiums are the pay for shared risks.

## Reproduction

The numbers nearly agree. In the same 342 months value earns 0.38% in the lowest and 0.40% in the highest of 22
[old editions](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors_archive.html) of the library ([table](results/editions.csv)):
the gap is about the size of the revisions. Our t-values allow for related months; computed as in the paper, value has 2.75, not 2.91.

<!-- table pricing -->
| Explained by | Paper, R² % | Paper, average error % | Sample, R² % | Sample, average error % | Sample, p of no error | After the sample, R² % | After the sample, average error % | After the sample, p of no error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Market alone | 77.9 | 0.26 | 79.4 | 0.26 | 0.0040 | 68.4 | 0.17 | 0 |
| Market, size and value | 93.1 | 0.088 | 93.4 | 0.094 | 0.085 | 89.2 | 0.12 | 0 |
<!-- /table -->

These are averages of 25 portfolios; the error is the monthly return left unexplained. A joint test does not reject the three factors
(p = 0.085); in the paper, with seven bond portfolios added, it just does (Table 9c). In the "most interesting" check (p. 47), the
fifth with the highest earnings yield beats the lowest by 0.49% beyond the market (paper: 0.66%); size and value explain it all.

## After the sample

TODO after opening

## Can it be traded?

The portfolios change once a year, so trading is cheap: 0.055% per month for HML and 0.057% for SMB, the averages for these very
portfolios over 1963 to 2013 in Novy-Marx and Velikov ([2016](https://doi.org/10.1093/rfs/hhv063), section 3.2 of the [authors'
version](https://mysimon.rochester.edu/novy-marx/research/ToAatTC.pdf)), rounded up. Costs fell sharply after 2000. Left out are the
effect of large orders on the price and the fee for borrowing shares, and half of HML is small companies: small value and small growth
were 2.2% and 3.7% of the value of the six groups in 1991 ([table](results/companies.csv)). TODO after opening

## Who pays

**In the authors' view** there is no loser, only a price for risk. Value companies have poor earnings for years, and their shares move
together. Growth stocks earn less because "they hedge against the common factor in returns related to relative profitability" (p. 53):
their owners pay for a kind of insurance. The authors call such stories suggestive only (p. 53).

**In the data** of the sample value companies earned 0.19% per month more than the average group, growth companies 0.18% less. Growth
stocks gave no protection when the market fell: in the worst tenth of market months value beat growth by 2.4%, while small companies
lost 2.3% against big ones. January brought most of both premiums ([table](results/parts.csv)). TODO after opening

**Why they accept it.** Lakonishok, Shleifer and Vishny ([1994](https://doi.org/10.1111/j.1540-6261.1994.tb04772.x),
[copy](https://lsvasset.com/pdf/research-papers/Contrarian-Investment-Extrapolation-and-Risk.pdf)) find no sign of insurance in almost
the same years: on the whole value did no worse in falling markets (pp. 1567–1569). They suspect habits: people expect past growth to
go on, and fund managers prefer shares that are easy to defend (pp. 1575–1576). *This is their work, not ours.*

**What changed.** TODO after opening

## What Lean proves

[`ValueAndSize.lean`](ValueAndSize.lean) proves the two steps of the argument. *A premium needs a shared risk:* if one value of a
dollar in good and bad times prices every stock, and company news can be diversified away, the premiums that common factors leave
unexplained are small together, however many stocks there are. Two groups of many companies, equally weighted, then differ in expected
return only if they differ in sensitivity to a common factor. The assumptions can hold together, as an example shows. *The intercepts
are the test:* factors that can be bought explain every expected return exactly when all intercepts are zero. This does not prove
prices rational: a mistake that many investors share also moves shares together.

## Deviations and limits

- **Some later results were known.** The old project tested value and size on 2026-12-23, under the protocol of commit
  [`875fbf2`](../../legacy/config/research/protocol.toml): 0.23% per month (t = 1.2) and 0.05% (t = 0.4) for 1992 to 2026, 0.45%
  (t = 2.1) and 0.20% (t = 1.2) for 1926 to 1963. It also opened the earnings-yield premium after March 1971 and two index funds after
  May 2000 ([report](../../legacy/README.md)). The other effects and all tables were chosen after that, before any later number of theirs
  was seen. Also seen: months before 1963, averages to 2013 (cost article), the last months (library), bad years of value after 2007.
- **The costs were raised after that opening,** from 0.05% for value and 0.04% for size, which belong to tenths of the market.
- **Two effects say less than they seem to.** More factors hardly ever lower the R², and these are made of the same companies as the 25
  portfolios: the size of the rise counts, not its t-value. The explained earnings yield is mostly value again.
- **The ideas were public before 1993.** The paper itself names Banz (1981) and Rosenberg, Reid and Lanstein (1985) (p. 3).
- **The data differ a little.** Bonds are left out. The paper's market holds only companies with accounts (p. 10), and it uses a
  company only after two years, against a bias towards survivors (p. 9); the
  [library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/f-f_factors.html) takes all US companies as the market
  and mentions no wait. From 1993 on it no longer adds deferred taxes to book value.
- **The premiums are paper returns:** they assume that every growth stock can be sold short at the closing price.
