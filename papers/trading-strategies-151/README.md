# Which of the 151 Trading Strategies earn anything?

Kakushadze and Serur (2018), [151 Trading Strategies](https://doi.org/10.1007/978-3-030-02792-6), Palgrave Macmillan. We read the authors' [Spanish edition](https://arxiv.org/abs/1912.04492), which they put on arXiv
in full; sections and equations below have its numbers. The program code in its appendix is for one strategy on stocks within the day, not for the rules used here.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, days used to write the code |
| --- | ---: | ---: |
|  |  | 2020-01 to 2020-12 |
| **Average Sharpe ratio of the rules**, a year |  | 0.89 (3.7)\* |
| … the same after trading costs |  | 0.53 (2.0) |
| Winners minus losers: seven rules in equal parts, % per year |  | 75.8 (1.3) |
| … the same after trading costs |  | 73.4 (1.3) |
| Trends, each contract alone: nine rules in equal parts, % per year |  | 71.3 (1.1) |
| … the same after trading costs |  | 61.4 (0.9) |
| Back to the average: nine rules in equal parts, % per year |  | −27.9 (−0.8) |
| … the same after trading costs |  | −61.5 (−1.7) |
| The side that is paid: three rules in equal parts, % per year |  | 116 (1.9) |
| … the same after trading costs |  | 111 (1.8) |
| All rules, combined as in section 3.20, % per year |  | 29.7 (0.6) |
| … the same after trading costs |  | 7.09 (0.1) |

\* the 95% interval excludes “no effect”.

![Average Sharpe ratio of the rules over time](results/effect.svg)

Data: 46575 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

The book is a catalogue. It describes more than 150 strategies with their formulas, from options to real estate, and says on purpose of none what it earned (section 1). The authors warn that signals mined from data
are weak and short-lived and that costs eat what each earns alone (section 3.20), and that strategies that had earned for years stopped overnight when the New York Stock Exchange became electronic (section 1). Some
rules contradict each other: buy what rose (3.1), sell what rose (3.9), follow the average (3.11), bet against the edge of the channel (3.15).

## Reproduction

There is no published result to compare with. We ask what a reader of the book would ask: which of these rules earn something on a market that everybody can trade, and does it pay for the trades? 174 sections of the
book are named after a strategy. Most need options, bonds, company accounts or houses. We take 29 that need nothing but prices, volume and the interest between longs and shorts, which on a perpetual future is the
funding. They give 32 rules, because three sections describe two versions each. Section 3.20, the mixture of many rules, is the 33rd portfolio; it weighs the rules by what they kept after costs, up to the day
before. All code is in [`rules.py`](rules.py), one short function per rule, with the number of its section.

Every midnight (UTC) a rule sees the 50 futures of Binance with the largest traded value of the last 30 days that have traded for at least 60, delisted ones included. It wants a share of the capital in each; orders
are filled five minutes later. In a mix, what one rule buys and another sells is not traded, and the rest is scaled up until the whole capital is at work. 2020 served to write the code. Its numbers rest on 30
contracts on average and on one strong rise of the whole market, in which buying everything had a Sharpe ratio of 1.17 without any rule ([`mixes.csv`](results/mixes.csv)). They prove nothing.

<!-- table families -->
| Family | Rules | Traded per day | Before costs | An hour later | After costs | Long % | Short % | Funding % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| momentum | 7 | 0.12 | 1.76 | 1.74 | 1.68 | 109 | −30.8 | 6.14 |
| trend | 9 | 0.27 | 0.60 | 0.67 | 0.47 | 75.6 | −35.6 | −6.38 |
| reversal | 9 | 1.05 | −0.23 | −0.43 | −1.22 | 77.2 | −89.7 | −3.22 |
| low risk | 3 | 0.10 | 2.06 | 2.16 | 1.97 | 104 | −46.4 | 2.35 |
| carry | 3 | 0.16 | 2.21 | 2.15 | 2.09 | 87.7 | −48.0 | 21.4 |
| learning | 1 | 0.11 | −0.23 | −0.13 | −0.36 | 32.5 | −35.1 | −2.56 |
<!-- /table -->

*Averages of the rules one by one: Sharpe ratios a year, and what the long side, the short side and funding earned, % per year.*
[`versions.csv`](results/versions.csv) trades each family an hour later, held longer, with the lowest fee, on the 25 most traded contracts and on the hundred that follow the 50, of which 2020 had too few.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** For most rules they do not say. Rules that sell what rose are expected to work because stocks of one industry move together (section 3.21), and market makers lose to those who know more
(section 3.19). Of rules on a single price, such as moving averages, they write that at first sight nothing explains why the crossing of two averages should forecast anything; they do not advise against them.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`TradingStrategies.lean`](TradingStrategies.lean) takes the simplest rule of the book, to hold every contract in proportion to minus the distance of its last return from the average (3.9 and 10.3), and splits its
expected profit into three sources, as [Lo and MacKinlay (1990)](https://doi.org/10.1093/rfs/3.2.175) did. Betting against the past return earns what the average of all contracts carries over to the next period,
less what each contract carries over by itself, less the spread between the average returns of the contracts. A rule that follows the past return earns the same with the opposite sign. So the profit of a reversal
rule does not show that single prices overshoot, and the profit of a momentum rule does not show that anything can be forecast: if no return says anything about a later one and every contract keeps its own average,
momentum still earns the spread of these averages, and reversal loses it. The last theorem is about the catalogue. Of a rule and its opposite at most one earns after costs, and both lose exactly when the gain or
loss before costs is smaller than the cost. Nothing here says which of the three sources is at work in our data. The theorem is about weights in proportion to the return, not about the best and worst tenth, and it
does not scale the position to the same size each day, as the book and our rules do.

## Deviations and limits

- **Another market.** The authors write for stocks, funds, currencies and commodities; for coins they give only a neural network and a reading of moods (section 18). All 32 rules run here on the same futures, nearly
  all on coins, so that they can be compared. The studies of [momentum](../momentum), [reversal](../short-term-reversal) and [carry](../currency-carry) test three of them on their own markets.
- **A month of the book is a week here.** Coins trade every day of the week, and few futures live for years. Formation of twelve months becomes twelve weeks, also where the book allows six to twelve (4.1, 4.6 and
  3.4); a skipped month becomes a skipped week, a year of daily returns twelve weeks of them. What the book counts in days, such as averages of 10 and 30 days, stays.
- **Numbers the book leaves open** were set once: a tenth on each side, 100 days for the long average (the book: 100 to 200), its own example where it has one, a channel of 20 days, five groups and the pairs from
  the correlations of 60 days, and for the neighbours ten of a hundred days and a forecast of five. No second version was tried.
- **Holding.** Portfolios held for a month in the book are renewed by one seventh every day, as section 3.1 suggests, so that no weekday matters; low volatility by one part in 84, the neighbours by one fifth.
- **Fourteen rules are not neutral**: those on a single price, the filtered and the dual momentum, 10.4, 4.6, the neighbours and the carry of the whole market. Their result contains the rise or fall of all coins;
  [`rules.csv`](results/rules.csv) shows long minus short. When the market falls, "Dual momentum" holds nothing instead of another fund.
- **Funding for interest.** The carry strategies of currencies buy what pays more interest. Here the rules buy the contracts whose longs are paid. Open interest, the second filter of 10.3.1, and the size and value
  factors of 3.7, 4.2 and 4.3 are not in our data; the market alone stands for them. In 3.6 low volatility replaces value, in 8.4 the momentum of 3.1 that of 8.1.
- **Left out although prices would do:** 4.1 and 8.2, which 3.1 and 8.2.1 cover; 9.4, which needs prices of five years ago; 6.5, which only sets the size of a position; the network of 18.2, because the book leaves
  its training to the reader; and arbitrage between a future and its coin (6.2), between three currencies (8.5) and market making (3.19), which need order books.
- **Costs** count every trade, also the small ones that bring positions back to their shares each day after prices moved. Who lets positions run pays less than shown.
- **Corrected by a second reader** from the text of the book, when the numbers of 2020 were known and nothing later was: fifths instead of tenths in 9.5, volume in coins instead of dollars, averages that end the day
  before the price they are compared with, the variance in 8.4 from days with positions only. Coins worth a dollar were taken out, because rules that divide by the risk would hold little else.
- **Known when the design was written:** the results after 2020 of momentum, reversal and [Bitcoin's momentum](../bitcoin-momentum) on other markets or rules, and papers that report momentum among coins; nothing of these rules.
