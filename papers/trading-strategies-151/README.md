# Which of the 151 Trading Strategies earn anything?

Kakushadze and Serur (2018), [151 Trading Strategies](https://doi.org/10.1007/978-3-030-02792-6), Palgrave Macmillan. We read the authors' [Spanish
edition](https://arxiv.org/abs/1912.04492), which they put on arXiv in full; the numbers of sections and equations below are those of that edition.
The program code in its appendix is for one intraday strategy on stocks, not for the rules used here.

> **Summary.** The book describes more than 150 strategies and does not say how much any of them earned. We tested 32 of its rules on the 50 most
> traded futures of Binance; these rules need only prices, volumes and funding rates (funding is a payment between the buyers and sellers of a
> future). From 2021 to 2026 the average rule earned a little before costs (a Sharpe ratio, or gain per unit of risk, of 0.22 a year) and nothing
> after costs (−0.03). Only the momentum family, which buys what rose most and sells what fell most, stands out. It earned 45.6% a year after costs,
> but very unevenly: at a rate of 212.7% a year in 2026, and with losses in 2022 and 2024. Since we tried 32 rules, no single gain can be
> distinguished from luck, so we have not shown that any rule can be traded at a profit. The rules that bet on a return of the price trade more than
> the whole capital every day, and their costs are about ten times their gain. The people who pay the momentum rules are probably those who sell short
> what has just risen; this is a hypothesis that deserves a study of its own with other data.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **not shown** |

| Estimate (t) | Published | Ours, days used to write the code | Ours, all other days |
| --- | ---: | ---: | ---: |
|  |  | 2020-01 to 2020-12 | 2021-01 to 2026-12 |
| **Average Sharpe ratio of the rules**, a year |  | 0.89 (3.7)\* | 0.22 (2.1)\* |
| … the same after trading costs |  | 0.53 (2.0) | −0.033 (−0.3) |
| Winners minus losers: seven rules in equal parts, % per year |  | 75.8 (1.3) | 49.0 (2.3)\* |
| … the same after trading costs |  | 73.4 (1.3) | 45.6 (2.2)\* |
| Trends, each contract alone: nine rules in equal parts, % per year |  | 71.3 (1.1) | 37.9 (1.4) |
| … the same after trading costs |  | 61.4 (0.9) | 28.0 (1.0) |
| Back to the average: nine rules in equal parts, % per year |  | −27.9 (−0.8) | 3.70 (0.2) |
| … the same after trading costs |  | −61.5 (−1.7) | −32.4 (−1.7) |
| The side that is paid: three rules in equal parts, % per year |  | 116 (1.9) | 14.0 (0.7) |
| … the same after trading costs |  | 111 (1.8) | 8.91 (0.5) |
| All rules, combined as in section 3.20, % per year |  | 29.7 (0.6) | 2.42 (0.2) |
| … the same after trading costs |  | 7.09 (0.1) | −19.8 (−1.5) |

\* the 95% interval excludes “no effect”.

![Average Sharpe ratio of the rules over time](results/effect.svg)

Data: 46,575 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

The book is a catalogue: it gives more than 150 strategies with their formulas and deliberately does not say what any of them earned (section 1). The
authors warn that signals found by searching through data are weak and short-lived, that costs consume what each of them earns alone (3.20) and that
good strategies can stop working overnight (1). Some rules contradict each other: one buys what rose (3.1), another sells what rose (3.9).

## Reproduction

There is no published result to compare with. We ask which rules earn something in a market that everybody can trade, and whether that is enough to
pay for the trades. The book has 174 sections named after a strategy. We take the 29 that need only prices, volume and interest rates; on a perpetual
future (a future without an end date) funding takes the place of interest. Three of the sections have two versions, which gives 32 rules, each written
as one short function in [`rules.py`](rules.py). Section 3.20, the mixture of many rules, is the 33rd portfolio; it weights the rules by what they
earned after costs up to the day before. Every midnight (UTC) a rule sees the 50 futures of Binance with the largest traded value over the last 30
days, among those that have traded for at least 60 days, delisted ones included. It then says which share of the capital it wants in each. Orders are
filled five minutes later. In a mix, what one rule buys and another sells is not traded, and the rest is scaled up to use the whole capital. We used
2020 to write the code. That year had 30 contracts on average and one strong rise, in which buying everything had a Sharpe ratio of 1.17. It proves
nothing; its tables are in commit `6f71ab7`.

## After the sample

**The average rule earned a little before costs and nothing after them.** From 2021 to 2026 its Sharpe ratio was 0.22 a year (t = 2.1, that is, 2.1
standard errors above zero; interval 0.01 to 0.43), and −0.03 after costs (−0.25 to 0.18). *Present* means only that there was some gain before costs.
Buying all contracts, without any rule, had a Sharpe ratio of 0.20 after costs. Of the 32 rules, 18 ended above zero after costs, about as many as if
a coin had been tossed for each rule. The test begins after the book was published, so we cannot compare the time before and after its publication.
The figure lacks two quarters, the third of 2023 and the first of 2026: one rule, dual momentum, held nothing in these quarters, so it has no Sharpe
ratio that could enter the average. The numbers in the tables include these days.

**2020 misled us.** The best families in that year were low risk (rules that prefer calm contracts) and carry (rules that hold the side that receives
funding), with Sharpe ratios of 1.97 and 2.09 after costs. Since 2021 they have had −0.21 and 0.19, and neither can be distinguished from zero.

<!-- table families -->
| Family | Rules | Traded per day | Before costs | An hour later | After costs | Long % | Short % | Funding % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| momentum | 7 | 0.13 | 0.62 | 0.60 | 0.56 | 32.5 | −7.73 | 15.7 |
| trend | 9 | 0.28 | 0.25 | 0.29 | 0.082 | 16.6 | 0.67 | 0.63 |
| reversal | 9 | 1.06 | 0.069 | 0.17 | −0.55 | 9.27 | 2.87 | −9.03 |
| low risk | 3 | 0.10 | −0.14 | −0.16 | −0.21 | 19.1 | −13.7 | −9.33 |
| carry | 3 | 0.15 | 0.27 | 0.23 | 0.19 | −16.1 | −12.4 | 39.3 |
| learning | 1 | 0.16 | −0.52 | −0.49 | −0.66 | 0.34 | −13.6 | −2.28 |
<!-- /table -->

*2021 to 2026, averages over the single rules of each family. "Traded per day": 1 is the whole capital. "Before costs", "An hour later" and "After
costs" are Sharpe ratios a year; "An hour later" is before costs, with orders filled an hour after midnight. "Long", "Short" and "Funding": what the
contracts bought, the contracts sold short and the funding brought, in % per year. "Learning": the nearest neighbours of 3.17, a rule that looks for
similar days in the past.*

**Only momentum is clearly above zero, if we look at it alone.** Its seven rules in equal parts earned 45.6% a year after costs (t = 2.2, interval 3%
to 88%), a Sharpe ratio of 0.80 ([table](results/mixes.csv)). But it is the best of six families, and the best of six needs a t of about 2.5 before
luck becomes unlikely. No single rule stands out as a winner once we take into account that we tried 32. The best one, momentum filtered by a moving
average, has p = 0.013 (the chance that a worthless rule looks at least as good) when it is judged alone, and 0.42 as the best of all
([table](results/rules.csv)). And the years are very unequal:

<!-- table years: Year, Rules above zero %, Momentum %, Trend %, Reversal %, Low risk %, Carry %, All rules %, No rule % -->
| Year | Rules above zero % | Momentum % | Trend % | Reversal % | Low risk % | Carry % | All rules % | No rule % |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | 46.9 | 56.1 | 131 | −65.9 | −81.0 | −21.1 | 31.8 | 217 |
| 2022 | 37.5 | −28.8 | −26.9 | −35.3 | 30.3 | 1.04 | −24.6 | −133 |
| 2023 | 46.9 | 30.0 | 44.8 | −47.2 | −13.2 | 39.0 | 17.7 | 89.0 |
| 2024 | 31.2 | −24.7 | −18.0 | −28.9 | 13.4 | 35.9 | −13.4 | 17.3 |
| 2025 | 34.4 | 42.3 | −4.30 | −95.5 | 36.1 | −28.6 | −27.0 | −77.2 |
| 2026 | 65.6 | 213 | 43.1 | 88.7 | −29.5 | 28.8 | 160 | −10.1 |
<!-- /table -->

*After costs, each family in equal parts, as a rate per year; 2026 ends with November. "No rule" buys all contracts.*

About seven tenths of the momentum gain came in 2026; the five years before average about 15% a year, with losses in two. The standard error of the
average is 21 percentage points, so our test would find a true gain in four cases out of five only if it were at least about 60% a year. This is what
*inconclusive* means for trends, reversal and carry: they are not shown to be dead, but six years are not enough to see a gain.

## Can it be traded?

**Not shown**, for three different reasons.
- *The mixture of 3.20, which our design names as the version to trade: hardly any gain, and then the costs.* It earned 2.4% a year before costs (t =
  0.2) and −19.8% after costs (t = −1.5). All rules in equal parts earned 22.1% after costs, a Sharpe ratio of 0.49. Both results may be chance.
- *Reversal: the gain is too small.* Together its rules earned 3.7% a year before costs and paid 36 percentage points for trading. The best of them,
  pairs (3.8), falls from a Sharpe ratio of 0.81 before costs to 0.07 after costs. Even the lowest public fee does not make them profitable.
- *Momentum: too few data.* It trades an eighth of the capital per day, and costs took 3.4 percentage points. Its Sharpe ratio stayed above zero on
  the 25 most traded contracts (0.77), on the hundred contracts that follow after the first 50 (0.52) and when positions were held for 28 days (0.61;
  [table](results/versions.csv)). But these results come from the same years, so they are not independent evidence.

Our costs are the fee that a regular client paid on that day ([sources](../../catalogue/fees.csv)), one price step and one basis point (a hundredth of
a percent). We also charge them on the small trades that bring the positions back to their planned size each day. These costs are realistic for orders
of a few thousand dollars. We do not know how much more money the rules could take, above all in small coins after a jump. One can sell a future short
without borrowing a coin: funding takes the place of the borrowing fee, and we include it. We do not include the case in which the exchange closes a
losing position by force.

## Who pays

**In the authors' view.** For most rules they do not say. Reversal is expected to work because stocks of one industry move together (3.21), and market
makers lose to those who know more (3.19). They write that nothing explains at first sight why the crossing of two averages should forecast anything
(p. 64), but they do not advise against it. Signals found by searching through data are weak, short-lived and
cannot be traded alone (p. 63 of the Spanish edition, our translation).

**In the data.** The gain of *momentum* had two sources: the contracts bought rose (32.5% a year for the average rule, partly with the whole market),
and the rules received funding (15.7%). The past losers, which the rules sold short, did not bring a gain: −7.7%. So the payer is on the other side of
the past winners: people who sold them too early, or who sold them short and paid funding on top. A recalculation that is not among the saved tables
gives the same 45.6%; most of its funding came from contracts bought, and a few small coins made most of the gain of 2026. *Reversal* paid 9.0% in
funding. Two of its rules (3.10 and 3.18) lost so clearly after costs that bad luck does not explain it, even among 32 rules. Nearly all of this loss
was trading costs, so here the follower of the rule pays. *Carry* received 39.3% in funding and lost 28 percentage points on prices.

**Why they accept it.** *Evidence of others:* at the broker eToro small traders sell winning stocks but follow the trend in coins ([Kogan and others
2024](https://doi.org/10.1016/j.jfineco.2024.103897), abstract). This speaks against the idea that the payer is a small client who sells a winner too
early. On another exchange, Hyperliquid, people who trade by hand lost 1.11 billion dollars from March 2025 to June 2026, measured two hours after
each trade; the reasons were hurried orders, positions closed by force and fees ([Jia and others 2026](https://doi.org/10.4230/LIPIcs.AFT.2026.36),
abstract). *Our hypothesis:* those who sell a coin short after a jump expect it to fall back, but the exchange closes their position by force before
it does. We cannot test this.

**What changed.** There are four possible reasons why so little is left, and our numbers give a clear answer only on the first.
- *Costs* take all of the gain that the average rule had since 2021, and most of them fall on the nine reversal rules. They do not explain why its
  Sharpe ratio before costs fell from 0.89 in 2020 to 0.22. The fee rose from 0.04% to 0.05% between May 2023 and May 2024.
- *Luck:* our data for 2020 cover ten months and one strong rise, so its numbers may have been luck. We cannot say how large this part is.
- *Readers:* articles about momentum among coins have been public since at least 2019 ([Liu, Tsyvinski and Wu](https://doi.org/10.3386/w25882);
  [2022](https://doi.org/10.1111/jofi.13119) in the *Journal of Finance*). We cannot see what effect their readers had.
- *Risk and losers:* in the week to 23 March 2026 the coin SIREN rose 340%; an analyst said, without confirmation, that one group of wallets held 88%
  of it ([Cointelegraph](https://cointelegraph.com/news/siren-token-340-percent-surge-wallet-concentration-claims)). It was the largest gain in our
  recalculation. *Hypothesis:* in 2026 the payers were the short sellers of a few coins that were mostly in the hands of a small group.

## What Lean proves

[`TradingStrategies.lean`](TradingStrategies.lean) takes the simplest rule of reversal (3.9 and 10.3): sell each contract in proportion to how far its
last return was above the average, and buy it in proportion to how far it was below. The proof splits the expected profit of this rule into three
parts, as [Lo and MacKinlay (1990)](https://doi.org/10.1093/rfs/3.2.175) did. The first is what the average return of all contracts carries over to
the next period. From this we subtract what each contract carries over by itself, and also how far contracts with a high average return before still
have one after. Momentum earns the opposite. A profit of momentum does not show that anything can be forecast: if no return says anything about a
later one and each contract keeps its own average, momentum still earns the variance of these averages across contracts, and reversal loses it. A coin
that rises 340% in a week, as SIREN did in 2026, does not keep its average. Of a rule and its opposite at most one earns after costs, and both lose if
the gain before costs is smaller than the cost. The theorem does not say which of the three parts is at work, and it is about weights in proportion to
the return, not about buying the best tenth and selling the worst.

**What went wrong.** [`TradingStrategiesOutcome.lean`](TradingStrategiesOutcome.lean) proves two conditions. *For the reader of a catalogue:* suppose
that each of *n* worthless rules has a chance of at most *a* to look as good as some given level. Then the chance that at least one of them does is at
most *n* times *a*, however the rules move together. So the p of a single rule must be below 0.05/*n*. The best of the 32 has 0.013, which is eight
times too high. This does not prove that it was luck: for rules that move together, 0.42 is only an upper limit. *For each rule:* it pays exactly when
it earns more per dollar traded than a dollar traded costs. Reversal and momentum paid the same, 0.07 to 0.08 cents per dollar traded; reversal earned
less than 0.01 cents per dollar traded, momentum more than one cent. Two things remain hypotheses: that our p-values are right for such returns, and
that momentum will earn as much again. Momentum among coins is the only candidate here that deserves a study of its own, on data other than these.

## Deviations and limits

- **What could overturn this.** A few more months like those of 2026, or their opposite, could change the answer about momentum. Cheaper trading, with
  waiting orders, could change the result of pairs and daily reversal; our data cannot test it.
- **Another market.** The authors write for stocks, funds, currencies and commodities; for coins they give only a neural network and a method that
  reads the mood in messages (section 18).
- **A month of the book is a week here**, because few futures live for years: twelve months become twelve weeks, also where the book allows six to
  twelve months (4.1, 4.6 and 3.4). What the book counts in days, such as averages of 10 and 30 days, stays the same. Of a portfolio that the book
  holds for a month, we renew one seventh every day; for low volatility it is one part in 84, for the nearest neighbours one fifth.
- **Numbers that the book leaves open** were set once: the best and the worst tenth of the contracts for the two sides, 100 days for the long average
  (the book: 100 to 200), a channel of 20 days, five groups and the pairs from the correlations of 60 days, ten neighbours.
- **Fourteen rules are not market-neutral**, which means that they do not buy and sell equal amounts: the rules on a single price, the filtered and
  the dual momentum, 10.4, 4.6, the nearest neighbours and the carry of the whole market. So their result includes the rise or fall of all coins.
- **Replaced or missing.** Funding stands for interest. Open interest (10.3.1) and the size and value factors (3.7, 4.2, 4.3) are not in our data; in
  3.6 low volatility replaces value, and in 8.4 the momentum of 3.1 replaces that of 8.1. Left out: 4.1 and 8.2, which 3.1 and 8.2.1 cover; 9.4 (needs
  five years); 6.5 (only the size of a position); 18.2 (training left to the reader); 6.2, 8.5 and 3.19, which need order books.
- **Corrected by a second reader** when only the numbers of 2020 were known: 9.5 now uses fifths instead of tenths, volume is counted in coins,
  averages end on the day before the price, and the variance in 8.4 was corrected. Coins that are always worth about a dollar were removed.
- **Known when the design was written:** the results after 2020 of momentum, reversal and [Bitcoin's momentum](../bitcoin-momentum) in other markets
  or with other rules, and papers on momentum among coins. We knew no result of these rules in this market.
