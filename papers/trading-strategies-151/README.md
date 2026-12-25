# Which of the 151 Trading Strategies earn anything?

Kakushadze and Serur (2018), [151 Trading Strategies](https://doi.org/10.1007/978-3-030-02792-6), Palgrave Macmillan. We read the authors' [Spanish edition](https://arxiv.org/abs/1912.04492), which they put on arXiv in full;
sections and equations below have its numbers. The program code in its appendix is for one strategy on stocks within the day, not for the rules used here.

> **Summary.** The book describes more than 150 strategies and does not say how much any of them earned. We tested 32 rules, which need only price,
> volume and funding rates, on the 50 most traded futures of Binance. From 2021 to 2026 the average rule earned a little before costs (a Sharpe
> ratio of 0.22 a year) and nothing after them (−0.03). Only the momentum family, which buys what rose most and sells what fell most, stands out:
> 45.6% a year after costs, but at a pace of 212.7% a year in 2026 and with losses in 2022 and 2024. Since we tried 32 rules, no single gain can be
> told from luck; those that bet on a return of the price turn over more than the whole capital every day, and their cost is about ten times their
> gain. On the other side of momentum is probably whoever sells short what has just risen; this is a hypothesis that deserves a study of its own
> with other data.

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

Data: 46575 public files, addresses and hashes in `results/results.json`. The design was public in commit `6f71ab7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

The book is a catalogue: more than 150 strategies with their formulas, and on purpose no word on what any of them earned (section 1). The authors warn that signals mined from data are weak and short-lived, that costs eat what each
earns alone (3.20) and that good strategies can stop overnight (1). Some rules contradict each other: buy what rose (3.1), sell what rose (3.9).

## Reproduction

There is no published result to compare with. We ask which rules earn something on a market that everybody can trade, and whether that pays for the trades. Of 174 sections named after a strategy we take 29 that need only prices, volume
and the interest between longs and shorts, which on a perpetual future is the funding. Three of them have two versions, which gives 32 rules, one short function each in [`rules.py`](rules.py). Section 3.20, the mixture of many
rules, is the 33rd portfolio; it weighs the rules by what they kept after costs, up to the day before. Every midnight (UTC) a rule sees the 50 futures of Binance with the largest traded value of the last 30 days that have traded for
at least 60, delisted ones included, and says which share of the capital it wants in each. Orders are filled five minutes later. In a mix, what one rule buys and another sells is not traded, and the rest is scaled up to the whole
capital. 2020 served to write the code. It had 30 contracts on average and one strong rise, in which buying everything had a Sharpe ratio of 1.17. It proves nothing; its tables are in commit `6f71ab7`.

## After the sample

**The average rule earned a little before costs and nothing after them.** From 2021 to 2026 its Sharpe ratio, the gain per unit of risk, was 0.22 a year (t = 2.1, interval 0.01 to 0.43), and −0.03 after costs (−0.25 to 0.18).
*Present* means only that something was there before costs. Buying all contracts, without any rule, had 0.20 after costs. Of the 32 rules 18 ended above zero after costs, about what a coin would give. The book is older than all our
data, so there is no split at its publication. The figure lacks two quarters, the third of 2023 and the first of 2026: one rule, dual momentum, held nothing then, and without a result it has no Sharpe ratio to average. The numbers
in the tables include these days.

**2020 misled.** Low risk and carry were the best families then, with Sharpe ratios of 1.97 and 2.09 after costs. Since 2021 they had −0.21 and 0.19, and neither can be told from zero.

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

*2021 to 2026, averages of the rules one by one: Sharpe ratios a year; long side, short side and funding in % per year. Traded per day: 1 is the whole capital. An hour later: before costs, with orders filled an hour after midnight.
Learning: the nearest neighbours of 3.17.*

**Only momentum is clear alone.** Its seven rules in equal parts earned 45.6% a year after costs (t = 2.2, interval 3% to 88%), a Sharpe ratio of 0.80 ([table](results/mixes.csv)). But it is the best of six families, and the best of
six needs a t of about 2.5. No single rule stands out as a winner once all 32 are counted: the best, momentum filtered by a moving average, has p = 0.013 alone and 0.42 among all ([table](results/rules.csv)). And the years are very
unequal:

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

About seven tenths of the momentum gain came in 2026; the five years before average about 15% a year, with losses in two. The error of the average is 21 points, so only a true gain of about 60% a year would be found four times out
of five. *Inconclusive* for trends, reversal and carry means just this: not dead, but not visible in six years.

## Can it be traded?

**Not shown**, for three different reasons.
- *The mixture of 3.20, the design's version to trade: hardly a gain, then costs.* It earned 2.4% a year before them (t = 0.2) and −19.8% after them (t = −1.5). All rules in equal parts kept 22.1%, a Sharpe ratio of 0.49. Both may
  be chance.
- *Reversal: size of the gain.* Together its rules earned 3.7% a year and paid 36 points for trading. The best, pairs (3.8), falls from a Sharpe ratio of 0.81 to 0.07. The lowest public fee does not save them.
- *Momentum: lack of data.* It trades an eighth of the capital per day, and costs took 3.4 points. It stayed above zero on the 25 most traded contracts (0.77), on the hundred after the 50 (0.52) and when held for 28 days (0.61;
  [table](results/versions.csv)). These are the same years, not independent evidence.

Costs are the fee of a regular client on the day ([sources](../../catalogue/fees.csv)), one price step and one basis point, also on the small trades that bring positions back to their shares each day. That fits orders of some
thousand dollars; capacity is unknown, above all in small coins after a jump. Selling a future short needs no borrowed coin: funding takes the place of that fee and is counted. Forced closing by the exchange is not.

## Who pays

**In the authors' view.** For most rules they do not say. Reversal is expected to work because stocks of one industry move together (3.21), and market makers lose to those who know more (3.19). Nothing explains at first sight, they
write, why the crossing of two averages should forecast anything (p. 64); they do not advise against it. Mined signals are "débiles, efímeros y no se pueden operar por sí solos" (p. 63): weak, short-lived and not to be traded alone.

**In the data.** *Momentum* had two sources: contracts bought rose (32.5% a year for the average rule, partly with the whole market), and funding came in (15.7%). The losers sold short did not fall: −7.7%. The payer stands opposite
the winners: who sold them too early, or sold them short and paid funding on top. A recalculation that is not among the saved tables gives the same 45.6%; most of its funding came from contracts bought, and a few small coins made
most of 2026. *Reversal* paid 9.0% in funding. Two of its rules lost too clearly after costs for bad luck, even among 32 (3.10, 3.18), and nearly all of the loss was trading costs: there the follower pays. *Carry* got 39.3% in
funding and lost 28 on prices.

**Why they accept it.** *Evidence of others:* at the broker eToro small traders sell winning stocks but follow the trend in coins ([Kogan and others 2024](https://doi.org/10.1016/j.jfineco.2024.103897), abstract), which speaks
against the small client who cashes in. On another exchange, Hyperliquid, traders who click by hand lost 1.11 billion dollars from March 2025 to June 2026, counted two hours after each trade, by hurried orders, forced closing and
fees ([Jia and others 2026](https://doi.org/10.4230/LIPIcs.AFT.2026.36), abstract). *Our hypothesis:* who shorts a coin after a jump expects it to fall back and is closed out by force before it does. We cannot test it.

**What changed.** Of four possible reasons why so little is left, our numbers speak clearly to one.
- *Costs* take all of the later gain of the average rule, and most of them fall on the nine reversal rules. They do not explain its fall before costs, from 0.89 in 2020 to 0.22. The fee rose from 0.04% to 0.05% between May 2023 and
  May 2024.
- *Luck:* 2020 was ten months and one rise, so its numbers may have been luck. We cannot say how much.
- *Readers:* momentum among coins has been in print since at least 2019 ([Liu, Tsyvinski and Wu](https://doi.org/10.3386/w25882); [2022](https://doi.org/10.1111/jofi.13119) in the *Journal of Finance*). We cannot see their effect.
- *Risk and losers:* in the week to 23 March 2026 the coin SIREN rose 340%; an analyst said, unconfirmed, that one group of wallets held 88% of it
  ([Cointelegraph](https://cointelegraph.com/news/siren-token-340-percent-surge-wallet-concentration-claims)). It was the largest gain in our recalculation. *Hypothesis:* in 2026 the short sellers of a few cornered coins paid.

## What Lean proves

[`TradingStrategies.lean`](TradingStrategies.lean) takes the simplest rule, to hold every contract in proportion to minus the distance of its last return from the average (3.9 and 10.3), and splits its expected profit into three
sources, as [Lo and MacKinlay (1990)](https://doi.org/10.1093/rfs/3.2.175) did: what the average of all contracts carries over to the next period, less what each contract carries over by itself, less how far contracts with a high
average return before also have one after. Momentum earns the opposite. Its profit does not show that anything can be forecast: if no return says anything about a later one and each contract keeps its own average, it still earns the spread of these
averages, and reversal loses it. A coin that rises 340% in a week, as SIREN did in 2026, does not keep its average. Of a rule and its opposite at most one earns after costs, and both lose if the gain before costs is smaller than the cost.
The theorem does not say which source is at work, and it is about weights in proportion to the return, not about the best and the worst tenth.

**What went wrong.** [`TradingStrategiesOutcome.lean`](TradingStrategiesOutcome.lean) has two conditions. *For the reader of a catalogue:* if each of *n* worthless rules has a chance of at most *a* to look so good, the chance that
at least one does is at most *n* times *a*, however they move together. So a single p must be below 0.05/*n*. The best of 32 has 0.013, eight times too much. This does not prove that it was luck: for rules that move together 0.42 is
a ceiling. *For each rule:* it pays exactly when it earns more per dollar traded than a dollar traded costs. Reversal and momentum paid the same, 0.07 to 0.08 cents; reversal earned less than 0.01 cents with it, momentum more than
one cent. That our p-values are right for such returns, and that momentum will earn as much again, are hypotheses. Momentum among coins is the only candidate here worth a study of its own, on other data than these.

## Deviations and limits

- **What could overturn this.** A few more months like those of 2026, or their opposite, could change the answer about momentum. Cheaper trading, with waiting orders, could change the result of pairs and daily reversal; our data
  cannot test it.
- **Another market.** The authors write for stocks, funds, currencies and commodities; for coins they give only a neural network and a reading of moods (section 18).
- **A month of the book is a week here**, because few futures live for years: twelve months become twelve weeks, also where the book allows six to twelve (4.1, 4.6 and 3.4). What it counts in days, such as averages of 10 and 30,
  stays. Portfolios held for a month are renewed by one seventh every day, low volatility by one part in 84, the neighbours by one fifth.
- **Numbers the book leaves open** were set once: a tenth on each side, 100 days for the long average (the book: 100 to 200), a channel of 20 days, five groups and the pairs from the correlations of 60 days, ten neighbours.
- **Fourteen rules are not neutral**: those on a single price, the filtered and the dual momentum, 10.4, 4.6, the neighbours and the carry of the whole market. Their result contains the rise or fall of all coins.
- **Replaced or missing.** Funding stands for interest. Open interest (10.3.1) and the size and value factors (3.7, 4.2, 4.3) are not in our data; in 3.6 low volatility replaces value, in 8.4 the momentum of 3.1 that of 8.1. Left
  out: 4.1 and 8.2, which 3.1 and 8.2.1 cover; 9.4 (needs five years); 6.5 (only the size of a position); 18.2 (training left to the reader); 6.2, 8.5 and 3.19, which need order books.
- **Corrected by a second reader** when the numbers of 2020 were known and nothing later was: fifths instead of tenths in 9.5, volume in coins, averages that end the day before the price, the variance in 8.4. Dollar coins were
  removed.
- **Known when the design was written:** the results after 2020 of momentum, reversal and [Bitcoin's momentum](../bitcoin-momentum) on other markets or rules, and papers on momentum among coins; nothing of these rules.
