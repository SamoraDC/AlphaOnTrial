# AlphaOnTrial

*By [Davi Samora](https://github.com/SamoraDC)*

**What is left of published trading strategies?** Each study repeats a famous result of quantitative finance from public data, tests it on later data,
subtracts the costs of trading, asks who pays for the gain, and proves the argument in the proof assistant Lean 4.

The aim is not to attack the papers. It is to learn what works, where, for how long, and why. Like a clinical trial, every test has a public design,
and every outcome is published. In 28 of the 39 studies the design was public before anybody here had seen the later data.

![The verdicts of all studies in three bars: does the result repeat, is it there in later data, what is left after costs](docs/report/three_questions.svg)

**Of the results that can be repeated on the paper's own years, most come out as published. Most gains look smaller in later data. After costs one
strategy clearly shows a gain, sixteen clearly lose, and for the others the data cannot tell.** The one gain is not a source of income: it is a saving for
a client who has to trade anyway and lets the order book choose the moment. A last test on days kept apart for it confirmed the saving. The next chart
shows why the fast strategies fail: the gain of each signal is real (blue), but trading on it costs many times more (orange).

![Gain of each order book signal per round trip next to the cost of the same round trip](docs/report/signal_and_cost.svg)

| You want | Read |
| --- | --- |
| everything in one document | **[the report (PDF)](docs/report/AlphaOnTrial.pdf)**: two pages of summary, the method, the lessons, what is proved, and one chapter for each study |
| what works, what does not, and why | [the library of strategies](library/README.md) |
| one paper | its line in the scoreboard below |
| the mathematics | [what is proved in Lean](library/PROOFS.md) |
| to check it yourself | [one command](#running-it) that downloads the public data and repeats every number |

## Scoreboard

<!-- results: written by `python -m paperlab report`, do not edit -->
**39 studies.** Reproduction: reproduced 16, partly 6, not reproduced 1, not testable 16. After the sample: holds 5, present 10, still positive 3, decayed 4, inconclusive 6, mostly gone 1, absent 3, reversed 3, nothing to follow 3, too few data 1. Tradable after costs: yes 1, not shown 19, no 16, not a strategy 3.

### Bonds, currencies and commodities

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Currency carry](papers/currency-carry/README.md) | Lustig et al. (2011), RFS | % per year | 5.08 | 5.00 | 0.34 (0.2) | 7% | 0.34 (0.2) | inconclusive |

Who pays:

- **Currency carry**: Most likely those who owe high-rate currencies and pay for foreign money; perhaps also savers who hold low-rate currencies as shelter from crises.

### Crypto

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Bitcoin momentum](papers/bitcoin-momentum/README.md) | Liu and Tsyvinski (2021), RFS | % next week per 1% this week | 0.19 | 0.19 | 0.12 (2.2)\* | 61% | 4.97 → 3.72 (1.8)<br>% per week | still positive |

Who pays:

- **Bitcoin momentum**: Probably large, early holders who sell into a rise to take their gain and miss the next week's extra gain; this is a hypothesis.

### Market microstructure

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Slow Bitcoin markets](papers/bitcoin-lead-lag/README.md) | Albers et al. (2021), AMF | R² in % | 28.9 | other data | 4.25 (6.1)\* | – | 0.058 → −11.0 (−42.7)\*<br>basis points per round trip | present |
| [Choosing the moment to trade](papers/execution-timing/README.md) | Stoikov and Waeber (2016), QF | % of the spread | 33.3 | other data | 72.0 (15.1)\* | – | 0.90 → 0.31 (11.5)\*<br>basis points of the value traded | present |
| [What a backtest without delay invents](papers/exploratory-latency/README.md) | Albers et al. (2025), QF | basis points per order | 2.09 | 1.43 | 2.35 (17.4)\* | 164% | −0.38 → −11.5 (−62.6)\*<br>basis points per round trip | holds |
| [Imbalance, taking or making](papers/imbalance-maker-taker/README.md) | Albers et al. (2025), arXiv | basis points lost per round trip | 1.96 | 1.91 | 1.93 (42.0)\* | 101% | 1.07 → −22.6 (−11.5)\*<br>basis points per round trip | holds |
| [Market making with queue imbalance](papers/imbalance-market-making/README.md) | Cartea et al. (2018), AMF | Sharpe ratio a year | 13.0 | other data | 15.1 (8.6)\* | – | −1.52 → −4.14 (−23.3)\*<br>basis points per fill | present |
| [Cross-impact](papers/integrated-cross-ofi/README.md) | Cont et al. (2023), QF | points of R² | 27.0 | other data | −4.05 (−4.5)\* | – | −0.072 → −22.0 (−11.9)\*<br>basis points per round trip | reversed |
| [Market making](papers/market-making/README.md) | Avellaneda and Stoikov (2008), QF | % of the risk of symmetric quotes | 48.0 | 51.5 | 56.5 (31.5)\* | 110% | −94.6 → −1,350 (−11.1)\*<br>half-spreads per session | holds |
| [Mechanical arbitrage](papers/mechanical-arbitrage/README.md) | Budish et al. (2015), QJE | basis points per gap | 0.74 | other data | 0.73 (22.0)\* | – | 0.88 → −22.2 (−146.5)\*<br>basis points per round trip | present |
| [Negative drift of limit orders](papers/negative-drift/README.md) | DeLise (2024), arXiv | price steps | 0.45 | other data | 1.42 (14.4)\* | – | −1.95 → −4.07 (−29.4)\*<br>basis points per fill | present |
| [Side of the next trade](papers/next-trade-sign/README.md) | Muni Toke and Yoshida (2020), QF | percentage points | 3.00 | other data | 1.85 (12.0)\* | – | 0.72 → −21.7 (−12.0)\*<br>basis points per round trip | present |
| [Order flow imbalance](papers/order-flow-imbalance/README.md) | Cont et al. (2014), JFEC | R² in % | 65.0 | other data | 67.7 (68.1)\* | – | n/a | present |
| [How far the book sees](papers/predictable-horizon/README.md) | Lucchese et al. (2024), IJF | average price changes | 3.89 | other data | 28.5 (7.3)\* | – | 1.03 → −21.8 (−12.3)\*<br>basis points per round trip | present |
| [Fading impact of trades](papers/propagator-response/README.md) | Bouchaud et al. (2004), QF | % of the response with permanent impact | 96.0 | other data | 78.9 (41.0)\* | – | 0.48 → −16.3 (−18.4)\*<br>basis points per round trip | present |
| [Term structure of realized spreads](papers/realized-spread-term/README.md) | Conrad and Wahal (2020), JFE | basis points of the dollars traded | 1.46 | other data | −0.63 (−16.1)\* | – | −1.56 → −14.4 (−16.1)\*<br>basis points per fill | reversed |
| [Spread, impact and volatility](papers/spread-impact-volatility/README.md) | Wyart et al. (2008), QF | % of the break-even spread | 108 | other data | 26.4 (−24.3)\* | – | −1.76 → −14.7 (−16.4)\*<br>basis points per fill | reversed |

Who pays:

- **Slow Bitcoin markets**: Owners of resting orders lose a little on average, whether or not a forecast warned of the order that hit them; whoever trades on the forecast pays for the book and two fees, and the exchange earns.
- **Choosing the moment to trade**: The owners of the last resting orders in a thin queue. When a client trades by the clock, they keep the half-spread; when the rule chooses the moment, most or all of it is gone ten seconds later.
- **What a backtest without delay invents**: The slow follower, who is filled mostly when the price does not move the right way, and pays for the way through the book and two fees. Where a fast trader wins, the owner of the old quote pays.
- **Imbalance, taking or making**: By our estimate of the queues, owners of resting orders behind the first place: after a fill the price is 0.87 basis points against them; the taker who gains it pays more than that to the exchange.
- **Market making with queue imbalance**: Owners of resting orders, above all those who wait while their own queue is the short one; a newcomer who follows the rule is one of them.
- **Cross-impact**: Whoever trades on the forecast pays the owners of the quotes and the exchange; we see nobody who loses because they notice the flow of other assets late.
- **Market making**: In the model, traders in a hurry; on Binance, the slow dealer, whose quotes are mostly filled when the price is running through them.
- **Mechanical arbitrage**: The owners of waiting orders in one of the two contracts, who lose more when their order is taken on the side of an open gap; and whoever trades the gap at public fees.
- **Negative drift of limit orders**: The owners of waiting orders, most of all those at the end of the queue; the trader in a hurry gains from the move and hands the gain to the exchange as a fee.
- **Side of the next trade**: Owners of quotes left standing in front of an order that the model expected: the price moves further against them than after an unexpected order. The taker does not keep this money, because the exchange charges more than the taker gains.
- **Order flow imbalance**: The owners of resting orders: the price moves further against them within ten seconds than they earned at the fill.
- **How far the book sees**: The owner of a resting order that the forecast points against: at the front of the queue they lose 1.12 basis points more per fill than if it favoured them. Further back the orders on both sides lose, and the gap of about 0.2 may be chance.
- **Fading impact of trades**: Owners of waiting orders: 100 trades later the price has gone further against them than half of the spread, most of all after orders that could be foreseen.
- **Term structure of realized spreads**: The owners of resting orders: within a second the price moves further against them than they earned at the fill, and what traders in a hurry gain from it goes to the exchange as fees.
- **Spread, impact and volatility**: The owners of orders at the best price, who lose 1.76 basis points a fill before fees; they may be people who have to trade anyway, and for them a market order costs more.

### Market timing and calendar

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Forecasting the stock market](papers/equity-premium-prediction/README.md) | Welch and Goyal (2008), RFS | points per year | 0.23 | 0.22 | 0.31 (1.9) | 142% | −0.054 → −0.059 (−0.7)<br>% per month | too few data |
| [Moving-average timing](papers/moving-average-timing/README.md) | Faber (2007), JWM | Sharpe ratio a year | 0.14 | 0.18 | 0.057 (0.2) | 32% | 0.050 (0.2) | nothing to follow |
| [Pre-FOMC drift](papers/pre-fomc-drift/README.md) | Lucca and Moench (2015), JF | % per meeting | 0.36 | 0.36 | 0.13 (1.2) | 36% | 0.031 (0.3) | inconclusive |
| [Pre-holiday returns](papers/preholiday-returns/README.md) | Ariel (1990), JF | % per holiday | 0.34 | 0.34 | 0.096 (2.7)\* | 28% | 0.13 → 0.030 (0.9) | decayed |
| [Trend following](papers/time-series-momentum/README.md) | Moskowitz et al. (2012), JFE | % per month | 1.58 | 1.24 | 0.29 (1.1) | 23% | 0.44 → 0.19 (0.8) | inconclusive |
| [Turn of the month](papers/turn-of-the-month/README.md) | Lakonishok and Smidt (1988), RFS | % per month | 0.41 | 0.41 | 0.19 (2.2)\* | 46% | 0.24 → 0.14 (1.5) | decayed |

Who pays:

- **Forecasting the stock market**: Investors who leave stocks because a model calls them expensive: they miss the reward for risk, which goes to those who keep their stocks. After counting their lower risk, the loss is not clear.
- **Moving-average timing**: No loser is seen, because no gain is shown. Those who follow the rule miss what the wild months earn; those who keep their stocks receive it.
- **Pre-FOMC drift**: Whoever sold stocks before the announcement and bought them back later, perhaps for fear of the news; neither the authors nor our data can name them.
- **Pre-holiday returns**: People who sell one day too early, perhaps because they do not want to hold stocks while the exchange is closed; this is a hypothesis.
- **Trend following**: In the paper, firms that use futures to get rid of a risk; in the 12 contracts that we could test this was never clear, and since 2010 we do not see anybody pay.
- **Turn of the month**: Probably funds that must sell before the month ends to have cash for pensions and dividends, and through them their clients. This is evidence from another study, and disputed.

### Portfolio choice

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Equal weights against optimised ones](papers/naive-diversification/README.md) | DeMiguel et al. (2009), RFS | monthly Sharpe ratio | 0.053 | 0.053 | 0.026 (0.4) | 49% | 0.0011 → −0.0017 (−0.1) | nothing to follow |

Who pays:

- **Equal weights against optimised ones**: Probably investors who trust their own estimates and trade too much; their costs go to brokers and dealers. The paper names nobody on the other side.

### Statistical arbitrage

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Pairs of coins](papers/crypto-pairs-frequency/README.md) | Fil and Kristoufek (2020), IEEE Access | % per month | 11.6 | 7.99 | −1.32 (−1.3) | −17% | 2.09 → −2.45 (−1.7) | mostly gone |
| [The 101 formulas](papers/formulaic-alphas/README.md) | Kakushadze (2016), Wilmott | Sharpe ratio a year | 2.27 | other data | −0.0026 (0.0) | – | −1.52 → −26.2 (−2.4)\*<br>% per year | absent |
| [Buying an hour's crash](papers/intraday-crash-reversal/README.md) | Zawadowski et al. (2006), QF | % per trade | 1.93 | other data | −0.13 (−1.7) | – | −0.070 → −0.38 (−5.1)\* | absent |
| [Residuals of common factors](papers/pca-statistical-arbitrage/README.md) | Avellaneda and Lee (2010), QF | Sharpe ratio a year | 1.44 | other data | −0.40 (−1.2) | – | −0.51 (−1.5) | absent |
| [Perpetual against spot](papers/perpetual-arbitrage/README.md) | He et al. (2022), Working paper | Sharpe ratio a year | 3.79 | 4.13 | 2.30 (6.0)\* | 56% | 0.29 → 0.23 (1.0)<br>% per year | decayed |
| [151 Trading Strategies](papers/trading-strategies-151/README.md) | Kakushadze and Serur (2018), Palgrave | Sharpe ratio a year | – | other data | 0.22 (2.1)\* | – | 2.42 → −19.8 (−1.5)<br>% per year | present |

Who pays:

- **Pairs of coins**: Hypothesis: people who traded small coins in a hurry paid whoever took the other side; the data do not show who they were.
- **The 101 formulas**: We saw nobody who pays the followers of the formulas; they themselves pay the exchange and those who quote the prices.
- **Buying an hour's crash**: Whoever buys right after the crash gets no rebound and pays the fees and the spread; it is not shown that they also lose to the sellers.
- **Residuals of common factors**: We saw nobody who pays the followers of the rule; they themselves pay the exchange, those who quote the prices and, through funding, the traders on the other side.
- **Perpetual against spot**: Buyers of perpetuals who paid dearly for borrowed money in the boom of 2020 and 2021; today they seldom pay more than the trade costs.
- **151 Trading Strategies**: Those who sell short what has just risen probably pay the followers of momentum, which is not proved; whoever trades the whole capital every day pays the costs.

### Stock selection

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Betting against beta](papers/betting-against-beta/README.md) | Frazzini and Pedersen (2014), JFE | % per month | 0.70 | 0.68 | 0.50 (2.9)\* | 74% | 0.48 → 0.36 (1.3) | still positive |
| [Industry momentum](papers/industry-momentum/README.md) | Moskowitz and Grinblatt (1999), JF | % per month | 0.43 | 0.30 | 0.37 (2.3)\* | 121% | 0.17 (1.1) | nothing to follow |
| [Long-term reversal](papers/long-term-reversal/README.md) | De Bondt and Thaler (1985), JF | % per month | 0.68 | 1.36 | 0.36 (1.1) | 27% | 0.076 → −0.23 (−0.7) | inconclusive |
| [Momentum](papers/momentum/README.md) | Jegadeesh and Titman (1993), JF | % per month | 1.31 | 1.33 | 0.70 (1.9) | 53% | 0.84 → 0.19 (0.6) | inconclusive |
| [Short-term reversal](papers/short-term-reversal/README.md) | Jegadeesh (1990), JF | % per month | 1.99 | 2.38 | 0.70 (2.6)\* | 30% | −0.36 → −2.01 (−6.6)\* | decayed |
| [Triple momentum](papers/triple-momentum/README.md) | Chen et al. (2014), JBF | % per month | 0.59 | 0.58 | 0.52 (3.4)\* | 90% | 0.17 → −0.35 (−1.8) | still positive |
| [Value and size](papers/value-and-size/README.md) | Fama and French (1993), JFE | % per month | 0.40 | 0.38 | 0.23 (1.0) | 62% | 0.18 (0.8) | inconclusive |

Who pays:

- **Betting against beta**: Investors who want more than the market but may not or will not borrow, so they hold high-beta stocks that pay too little for their risk.
- **Industry momentum**: Hypothesis: investors who are slow to take in news about an industry, and others who arrive late when it is already popular; our numbers show no loser clearly.
- **Long-term reversal**: Most likely people who sell losers just before the new year, many of them to save tax, and miss the January that follows.
- **Momentum**: Holders of past losers and people who sell winners early, most likely because they do not want to admit a loss; followers of the rule pay in crashes such as 2009.
- **Short-term reversal**: Hurried sellers of falling stocks, whose loss no longer shows, and those who own or buy stocks that have just risen, whose loss still shows.
- **Triple momentum**: Perhaps private investors in smaller companies who sell on good news and buy on bad news. This is a hypothesis taken from a study of brokerage accounts; our data do not show it.
- **Value and size**: In the sample, most likely buyers of popular growth stocks, among them fund managers; from 2007 to 2020 those who bet on cheap companies.

### The effect of publication

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Decay of published stock signals](papers/publication-decay/README.md) | McLean and Pontiff (2016), JF | % of its in-sample return | 57.9 | 48.5 | 59.2 (4.0)\* | 122% | n/a | holds |

Who pays:

- **Decay of published stock signals**: Mostly holders of overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side.

### Volatility and risk

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Volatility from three averages (HAR)](papers/har-volatility/README.md) | Corsi (2009), JFEC | % of the variation explained | 69.6 | 68.1 | 72.7 (14.9)\* | 107% | n/a | holds |

Who pays:

- **Volatility from three averages (HAR)**: Nobody: it forecasts the size of the moves, not their direction, and no trade was tested.

\* the 95% interval excludes “no effect”.

a → b: the version of the strategy that can be traded is not the one in the rest of the row; a is its result before costs, b its result after them. If this version has another unit, the unit stands below.
<!-- /results -->

For *Spread, impact and volatility* “no effect” means 100%, the spread at which a fast market maker breaks even, so its t-value measures the distance from
there.

**[The library of strategies](library/README.md)** says [what the studies teach so far](library/README.md#what-the-studies-teach-so-far) and puts
every finished study on a shelf: what works after costs, what is there only before costs, what lost money and what cannot be decided yet, each with
the reason. The [catalogue](catalogue/README.md) lists the papers that public data can test, and [`docs/DATA.md`](docs/DATA.md) says which free
sources can be trusted for what.

## How a study works

1. **Design first.** `study.toml` fixes the claim, the published number and its place in the paper, the sample, the data, the costs and every effect
   to be measured. At this stage the code can see only the paper's own sample.
2. **Reproduction.** We compare our number in the paper's sample with the published one.
3. **The design becomes public.** Only when it is in a commit on the remote branch does `paperlab finalize` open the later years. The commit and the
   hash of the design are recorded in `results/openings.json`. Any later change to the design or to the study's own code seals the later years again
   until the new version is public too, and adds another record. A correction of the shared statistics does not seal a study again, but then every
   result must be computed again. Only the first opening is blind, and every report says how many openings there were.
4. **Later data.** We make the same estimate for the time after the sample, split it at the publication date, and subtract trading costs where the
   paper proposes a strategy.
5. **Verdict by rule.** The same code judges every study. Nobody writes a verdict by hand.
6. **Who pays.** The authors' explanation of who is on the other side and why, what the data say about it, and what
   changed in the market since. Evidence and hypothesis are marked as such.
7. **Proof.** A theorem in Lean 4 with mathlib that captures the mathematical core of the argument. A theorem shows that
   a mechanism follows from its assumptions; it cannot show that the assumptions hold in a market.

### Verdicts

Every word needs evidence. "Above zero" means that the whole 95% interval is; "smaller", "more than half" and "less than half"
are one-sided tests at 5%. What cannot be shown is called open, not dead.

| Question | Answers |
| --- | --- |
| Reproduction | **reproduced**: 75% to 133% of the published size, and above zero unless the paper's own number was not. **partly**: our number is positive, but only one of these two conditions holds. **not reproduced**. **not testable**: the paper's own result cannot be repeated from public data. |
| After the sample | **holds**: above zero, and more than half of the effect in the sample. **decayed**: above zero, but smaller than in the sample. **still positive**: above zero, but neither of these can be shown. **mostly gone**: not above zero, and less than half. **inconclusive**: not above zero, but half or more may still be there. **reversed**: below zero. **nothing to follow**: our own number in the sample was not above zero. |
| In another market | For papers whose data are not public. **present**: above zero. **absent**: not above zero, and less than half of the published size; a smaller effect may still be there. **inconclusive**: neither can be shown. **reversed**: below zero. A smaller size alone is not called decay, because it may come from the market and not from time. |
| Tradable after costs | **yes**: the version that can be traded earned something after costs, after the sample. **no**: it lost. **not shown**: neither is clear. **not a strategy**: the paper proposes none. **not tested**: the costs are not known for most of the later years. |

Fewer than 24 later observations give **too few data**.

How to read them:

- **Many answers are open because the data are short.** Take an effect with the size and the volatility of momentum and 37 later years. When nothing
  changed or when nothing is left, the rules arrive at the exact word in about half of the cases; when half is left, in less than one case in ten.
  Otherwise they say *inconclusive* or *still positive*.
- **Some decay is luck, not time.** Papers get published because their sample was good. If the true effect stands two standard errors
  above zero and never changes, the median share left is still only about three quarters.
- **Standard errors** allow for observations that depend on each other and stay reliable in short windows (equal-weighted cosine estimator with
  Student's t; [Lazarus, Lewis, Stock and Watson 2018](https://doi.org/10.1080/07350015.2018.1506926)). Slopes and ratios that depend mostly on a few
  weeks, such as those of a crisis, get a larger standard error and fewer degrees of freedom.

*Left* is the later effect as a share of the effect in our own reproduction. Reports that use the paper's own sample also give the interval of this
share, the half-life of the effect and what the data could have shown. For a mean return with 180 observations or more they also give the most likely
break, that is, the date of a sudden change.

## Running it

> **To rebuild everything on your own computer:** `python rebuild.py` downloads the public data, builds the order book tables again, runs all studies
> and compares every table and every number with those published here. You can stop it and continue later. It needs Python 3.12 or later,
> [Rust](https://rustup.rs), 40 GB of disk and patience: about 150 GB are downloaded, reduced day by day and deleted again. `python rebuild.py --help`
> explains the options, for example how to keep the original files.

```bash
python rebuild.py                            # everything: data, results, comparison with what is published
```

Or step by step:

```bash
pip install -e ".[dev]"
python -m paperlab run publication-decay     # downloads the data once, then estimates
python -m paperlab report                    # rewrites every table from results.json
python -m paperlab proofs                    # needs Lean: https://lean-lang.org/install
python -m pytest -n 4
```

Data and articles are not in the repository: they belong to their publishers. The code downloads the public files, and
`results/results.json` keeps the address, date and hash of each file or, for the monthly files of Binance, of each folder.

## What this is not

- Not investment advice, and not a trading system.
- Not blind: these papers are famous, and what happened to many of them later was already known when the designs were
  written. Fixing the design in public first limits tuning; it does not erase that knowledge.
- Not peer review: studies, reviews and proofs were written by AI agents under the direction of the owner of the repository. Lean checks the proofs,
  and other agents checked the statistics again and found errors, which were corrected and are described in the reports. No human has checked the
  interpretation; that is left to the reader.
- Not proof by dates: the history of this repository was written again on 25 December 2026. Each commit of this project now changes one file and names
  the owner as its author; older commits, from before the project, may change many files. Order, dates and contents are those of the original commits,
  except that an old access key and files of other people (books, articles, prices, tools) were taken out, with the commits that touched nothing else,
  and that commits named in files were translated into the new ones. Anybody can set a date in Git, so the order of the work is documented, not
  independently proved.

The trading project that used to be here is in the history of the repository, up to commit
[`42706b2`](https://github.com/SamoraDC/AlphaOnTrial/tree/42706b2/legacy).

## Author, licence and citation

**Davi Samora** ([@SamoraDC](https://github.com/SamoraDC)). You may use, change and share the code, the proofs and the texts,
also in a company, if you name the author and keep the licence notices. Numbers, tables and charts made from data of others follow the terms of the
providers, and some of these forbid commercial use.

| Part | Licence |
| --- | --- |
| code and Lean proofs | [Apache License 2.0](LICENSE) |
| texts of the reports and of the PDF | [Creative Commons Attribution 4.0](docs/LICENSE) |
| numbers, tables and charts made from data of others | the terms of each provider, listed in [`docs/DATA.md`](docs/DATA.md); Binance Vision: CC BY-NC-SA 4.0 |

Earlier versions, up to 25 December 2026, are under the GNU General Public License, version 3.

> Samora, D. (2026). *AlphaOnTrial: what is left of published trading strategies*. https://github.com/SamoraDC/AlphaOnTrial
