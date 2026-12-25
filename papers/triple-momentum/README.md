# Do three kinds of momentum together earn more than the sum of their parts?

Chen, Chen, Hsin and Lee (2014), [Does revenue momentum drive or ride earnings or price momentum?](https://doi.org/10.1016/j.jbankfin.2013.09.021), *Journal of Banking & Finance* 38, 166–185.
We read the journal version ([open copy](https://ir.lib.nycu.edu.tw/handle/11536/23670) of a university of one of the authors). We found no code by the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1974-01 to 2009-12 | 1974-01 to 2009-12 |
| **The three strategies in equal parts**, % per month | 0.59 | 0.58 (4.4)\* |
| Best minus worst fifth by revenue surprise, % per month | 0.47 (4.4)\* | 0.61 (6.1)\* |
| Best minus worst fifth by earnings surprise, % per month | 0.58 (8.2)\* | 0.62 (6.1)\* |
| Best minus worst fifth by return of the last six months, % per month | 0.72 (3.4)\* | 0.51 (1.8) |
| What revenue earns beyond the other two, % per month |  | 0.20 (2.4)\* |
| The three in equal parts, stocks weighted by size, % per month |  | 0.22 (1.6) |
| … the same after trading costs |  | −0.31 (−2.3)\* |

\* the 95% interval excludes “no effect”.

![The three strategies in equal parts over time](results/effect.svg)

Data: 9 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

A company sells more than expected, it earns more than expected, or its share has risen for half a year: each of the three is followed by better returns than usual. From 1974 to
2009 the fifth of US shares with the best news beat the fifth with the worst by 0.47% a month for sales (*revenue*), 0.58% for *earnings* and 0.72% for *price* (Table 8). None of the
three makes another one superfluous. The shares that are best in all three beat those that are worst in all three by 1.44% a month. The authors conclude that "the market
does not only underestimate the individual information but also the joint implications of multiple information on firm performance" (p. 168).

## Reproduction

The prices and accounts behind the paper are sold. Chen and Zimmermann publish returns of portfolios for the same three signals ([Open Source Asset Pricing](https://www.openassetpricing.com/)). They
sort by one signal at a time, so the few shares that pass all three sorts at once cannot be had. We hold the three strategies side by side, a third of the capital in each. In the paper their
average is 0.59% a month, here it is 0.58% (t = 4.4): *reproduced*. The parts match less well: revenue has 0.61% instead of 0.47%, and price with 0.51% instead of 0.72% is *not reproduced* on its
own (t = 1.8). Two differences pull in opposite directions. Most of our portfolios are renewed every month, those of the paper are held for six; renewed twice a year, ours earn 0.43%, and once a year
0.34% (`results/holding.csv`). And our price strategy has no lower limit for prices, which matters: tenths earn 1.43% with a limit of 5 dollars and 0.54% without.

**Is there a joint mistake?** *The size of the triple strategy does not show one.* When the other two signals stay the same, revenue earns 0.28%, earnings 0.43% and price 0.66% (Table 6). If every
signal simply adds its part, the shares that are best in all three earn the sum, 1.37%. The paper found 1.44%. The comparison is rough: Table 6 also holds size and last month's return the same, Table 8
does not. The three single strategies add up to more, 1.77%, since good news comes in company. *Table 7 does show something:* price momentum is larger when the company news agrees.

<!-- table together -->
| Strategy, by the other signal | Other signal worst % | Other signal best % | Difference |
| --- | ---: | ---: | ---: |
| price, by revenue | 0.34 | 1.08 | 0.74 |
| price, by earnings | 0.45 | 0.92 | 0.47 |
| revenue, by earnings | 0.43 | 0.36 | −0.070 |
<!-- /table -->
*Percent a month. The authors call the first difference significant and the last one not (p. 175); for the second they give no test. In Panels A and C the printed spreads do not match the printed cells: price
after bad earnings is 0.45% or, from the cells, 0.22%. The sign for price stays; the small one for revenue and earnings turns.*

**Whom is it about?** Two of the three live mostly among small companies. Weighted by size, revenue and earnings earn next to nothing, in the paper's own years:

<!-- table versions: Stocks, Revenue %, Earnings %, Price %, Three %, t -->
| Stocks | Revenue % | Earnings % | Price % | Three % | t |
| --- | ---: | ---: | ---: | ---: | ---: |
| fifths, every stock counts the same, as in the paper | 0.61 | 0.62 | 0.51 | 0.58 | 4.44 |
| fifths, weighted by size | −0.056 | 0.13 | 0.57 | 0.22 | 1.62 |
| tenths, only stocks above 5 dollars | 0.39 | 0.70 | 1.43 | 0.84 | 5.84 |
| tenths, without the smallest fifth of the NYSE | 0.15 | 0.33 | 1.03 | 0.50 | 3.00 |
| tenths, only the NYSE | 0.15 | 0.36 | 0.74 | 0.42 | 2.20 |
<!-- /table -->
*In the last three rows only revenue is in fifths; the paper has 0.61%, 0.71% and 0.93% for tenths above 5 dollars (Table 4).*

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view** those who are slow. They speak of a "conservatism bias": investors give new information too little weight (p. 176), even less when price and
company news are both good (p. 178). We add: whoever is slow sells too early after good news and too late after bad.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`TripleMomentum.lean`](TripleMomentum.lean) asks which numbers can show a joint mistake. It first assumes that there is none: every signal adds its own part to the expected return.

1. Then the shares that are best in all three beat those that are worst in all three by exactly the sum of the three parts.
2. Returns still rise with each signal at every level of the others. The paper takes this pattern as evidence (p. 168); it appears without any joint mistake.
3. Now earnings and price together may add something of their own. It leaves two different traces. The crossed return exceeds the sum only if the best corner gains more than the worst. Price
   momentum is stronger after good earnings only if agreeing signals gain more than contradicting ones. Either trace can be there without the other: the paper has little of the first and much of the second.

The theorems do not say why a signal is followed by returns, nor that a joint part is a *mistake* and no reward for risk. They use the true parts; those of Table 6 may already hold some of a joint part.

## Deviations and limits

- **Side by side, not crossed.** Our later data can say whether the three signals still work, not whether they still strengthen each other.
- **Other portfolios.** Revenue and earnings are sorted anew each month and price every three months. Only earnings leaves out shares below 5 dollars, the paper always does. The paper also leaves out
  transport, utilities and finance, and it keeps only shares with twelve more months of returns (p. 168), which nobody could know in advance. No public file has all its rules; we took the one with its
  fifths and equal weights. The accounts in both contain later corrections.
- **Costs** are averages for tenths weighted by size, from 1963 or 1973 to 2013, by [Novy-Marx and Velikov](https://doi.org/10.1093/rfs/hhv063) (Table 3): 0.65% a month for price (return of a year) and 0.46% for
  earnings, which we also use for revenue. Trading has become cheaper since; borrowing shares is not in it. With equal weights the cost would be higher.
- **"What revenue earns beyond the other two"** is the intercept of a regression over months, not the 0.28% of the paper, which compares shares with each other (Table 6).
- **Known when the design was written:** the study of [212 signals](../publication-decay) here had shown each of the three after the end of its own first study: revenue 0.41% a month
  after 2003, earnings 0.44% after 1981, price 0.85% after 1989; weighted by size 0.12%, −0.02% and 1.33%; its file also has averages after costs. The study of [momentum](../momentum) had shown later returns of
  price momentum too. These months overlap with our test. The three together and the years after 2009 alone had not been computed.
