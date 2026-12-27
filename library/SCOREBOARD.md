# Scoreboard

All studies with their main numbers. A row reads from left to right: the number in the paper, our number for the same years, what the effect looks
like in later data, how much of it is left, and what the version that can actually be traded makes after costs. The units differ from study to study,
so don't compare the size of two rows. The words are in the [glossary](../docs/GLOSSARY.md).

<!-- results: written by `python -m paperlab report`, do not edit -->
**39 studies.** Reproduction: reproduced 16, partly 6, not reproduced 1, not testable 16. After the sample: holds 5, present 10, still positive 3, decayed 4, inconclusive 6, mostly gone 1, absent 3, reversed 3, nothing to follow 3, too few data 1. Tradable after costs: yes 1, not shown 19, no 16, not a strategy 3.

Of the 17 gains that could be followed from the paper's own years into later ones, 16 got smaller, and the median kept 46%. None of the 5 results that hold is a gain: they are the error of a backtest, a law of volatility, the loss of a rule, a cut in risk and the fall of published signals.

### Bonds, currencies and commodities

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Currency carry](../papers/currency-carry/README.md) | Lustig et al. (2011), RFS | % per year | 5.08 | 5.00 | 0.34 (0.2) | 7% | 0.34 (0.2) | inconclusive |

Who pays:

- **Currency carry**: Most likely borrowers who owe high-rate currencies and pay for foreign money, and perhaps savers who hold low-rate currencies as shelter from crises.

### Crypto

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Bitcoin momentum](../papers/bitcoin-momentum/README.md) | Liu and Tsyvinski (2021), RFS | % next week per 1% this week | 0.19 | 0.19 | 0.12 (2.2)\* | 61% | 4.97 → 3.72 (1.8)<br>% per week | still positive |

Who pays:

- **Bitcoin momentum**: Our guess is large, early holders, who sell into a rise to take their gain and miss what the next week adds.

### Market microstructure

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Slow Bitcoin markets](../papers/bitcoin-lead-lag/README.md) | Albers et al. (2021), AMF | R² in % | 28.9 | other data | 4.25 (6.1)\* | – | 0.058 → −11.0 (−42.7)\*<br>basis points per round trip | present |
| [Choosing the moment to trade](../papers/execution-timing/README.md) | Stoikov and Waeber (2016), QF | % of the spread | 33.3 | other data | 72.0 (15.1)\* | – | 0.90 → 0.31 (11.5)\*<br>basis points of the value traded | present |
| [What a backtest without delay invents](../papers/exploratory-latency/README.md) | Albers et al. (2025), QF | basis points per order | 2.09 | 1.43 | 2.35 (17.4)\* | 164% | −0.38 → −11.5 (−62.6)\*<br>basis points per round trip | holds |
| [Imbalance, taking or making](../papers/imbalance-maker-taker/README.md) | Albers et al. (2025), arXiv | basis points lost per round trip | 1.96 | 1.91 | 1.93 (42.0)\* | 101% | 1.07 → −22.6 (−11.5)\*<br>basis points per round trip | holds |
| [Market making with queue imbalance](../papers/imbalance-market-making/README.md) | Cartea et al. (2018), AMF | Sharpe ratio a year | 13.0 | other data | 15.1 (8.6)\* | – | −1.52 → −4.14 (−23.3)\*<br>basis points per fill | present |
| [Cross-impact](../papers/integrated-cross-ofi/README.md) | Cont et al. (2023), QF | points of R² | 27.0 | other data | −4.05 (−4.5)\* | – | −0.072 → −22.0 (−11.9)\*<br>basis points per round trip | reversed |
| [Market making](../papers/market-making/README.md) | Avellaneda and Stoikov (2008), QF | % of the risk of symmetric quotes | 48.0 | 51.5 | 56.5 (31.5)\* | 110% | −94.6 → −1,350 (−11.1)\*<br>half-spreads per session | holds |
| [Mechanical arbitrage](../papers/mechanical-arbitrage/README.md) | Budish et al. (2015), QJE | basis points per gap | 0.74 | other data | 0.73 (22.0)\* | – | 0.88 → −22.2 (−146.5)\*<br>basis points per round trip | present |
| [Negative drift of limit orders](../papers/negative-drift/README.md) | DeLise (2024), arXiv | price steps | 0.45 | other data | 1.42 (14.4)\* | – | −1.95 → −4.07 (−29.4)\*<br>basis points per fill | present |
| [Side of the next trade](../papers/next-trade-sign/README.md) | Muni Toke and Yoshida (2020), QF | percentage points | 3.00 | other data | 1.85 (12.0)\* | – | 0.72 → −21.7 (−12.0)\*<br>basis points per round trip | present |
| [Order flow imbalance](../papers/order-flow-imbalance/README.md) | Cont et al. (2014), JFEC | R² in % | 65.0 | other data | 67.7 (68.1)\* | – | n/a | present |
| [How far the book sees](../papers/predictable-horizon/README.md) | Lucchese et al. (2024), IJF | average price changes | 3.89 | other data | 28.5 (7.3)\* | – | 1.03 → −21.8 (−12.3)\*<br>basis points per round trip | present |
| [Fading impact of trades](../papers/propagator-response/README.md) | Bouchaud et al. (2004), QF | % of the response with permanent impact | 96.0 | other data | 78.9 (41.0)\* | – | 0.48 → −16.3 (−18.4)\*<br>basis points per round trip | present |
| [Term structure of realized spreads](../papers/realized-spread-term/README.md) | Conrad and Wahal (2020), JFE | basis points of the dollars traded | 1.46 | other data | −0.63 (−16.1)\* | – | −1.56 → −14.4 (−16.1)\*<br>basis points per fill | reversed |
| [Spread, impact and volatility](../papers/spread-impact-volatility/README.md) | Wyart et al. (2008), QF | % of the break-even spread | 108 | other data | 26.4 (−24.3)\* | – | −1.76 → −14.7 (−16.4)\*<br>basis points per fill | reversed |

Who pays:

- **Slow Bitcoin markets**: Owners of resting orders lose a little on average, whether or not a forecast warned of the order that hit them. A trader who follows the forecast pays for the book and two fees, and the exchange earns.
- **Choosing the moment to trade**: The owners of the last resting orders in a thin queue. Hit by the clock, they still have the half-spread ten seconds later; hit by the rule, they have lost most or all of it.
- **What a backtest without delay invents**: The slow follower, who is filled mostly when the price isn't going their way, and pays for the way through the book and two fees. Where a faster trader wins, the owner of the old quote pays.
- **Imbalance, taking or making**: By our estimate of the queues, the owners of resting orders behind the first place, because after a fill the price is 0.87 basis points against them. The taker gains this and pays more than that to the exchange.
- **Market making with queue imbalance**: The owners of resting orders, above all when their own queue has become the short one. A newcomer who follows the rule is one of them.
- **Cross-impact**: A trader who acts on the forecast pays the makers and the exchange. We see no sign of makers who lose because they notice the flow of other assets late.
- **Market making**: On Binance the slow dealer pays, whose quotes are mostly filled while the price is running through them. In the model it is the traders in a hurry.
- **Mechanical arbitrage**: Makers in one of the two contracts, who lose more when their resting order is hit on the side of an open gap, and traders who go after the gaps at public fees.
- **Negative drift of limit orders**: The owners of resting orders, most of all at the end of the queue. The trader in a hurry gains from the move and hands the gain to the exchange as a fee.
- **Side of the next trade**: Makers whose quote stands in front of an order that the model expected, because the price then moves further against them than after an unexpected one. The taker doesn't keep this money: the exchange charges more than the taker gains.
- **Order flow imbalance**: The owners of resting orders. Within ten seconds of the fill the price moves further against them than the half-spread that they earned.
- **How far the book sees**: The owner of a resting order on the wrong side of the forecast, who loses 1.12 basis points more per fill than on the right side if the order is first in the queue. Further back both sides lose, and the gap of about 0.2 may be chance.
- **Fading impact of trades**: The passive side. 100 trades later the price has run further against a resting order than its half-spread, most of all after orders that could be predicted.
- **Term structure of realized spreads**: The owners of resting orders. Within a second the price moves further against them than they earned at the fill, and what the takers gain from it goes to the exchange as fees.
- **Spread, impact and volatility**: The owners of orders at the best price, who lose 1.76 basis points a fill before fees. They may be traders who have to trade anyway, and for them a market order costs more.

### Market timing and calendar

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Forecasting the stock market](../papers/equity-premium-prediction/README.md) | Welch and Goyal (2008), RFS | points per year | 0.23 | 0.22 | 0.31 (1.9) | 142% | −0.054 → −0.059 (−0.7)<br>% per month | too few data |
| [Moving-average timing](../papers/moving-average-timing/README.md) | Faber (2007), JWM | Sharpe ratio a year | 0.14 | 0.18 | 0.057 (0.2) | 32% | 0.050 (0.2) | nothing to follow |
| [Pre-FOMC drift](../papers/pre-fomc-drift/README.md) | Lucca and Moench (2015), JF | % per meeting | 0.36 | 0.36 | 0.13 (1.2) | 36% | 0.031 (0.3) | inconclusive |
| [Pre-holiday returns](../papers/preholiday-returns/README.md) | Ariel (1990), JF | % per holiday | 0.34 | 0.34 | 0.096 (2.7)\* | 28% | 0.13 → 0.030 (0.9) | decayed |
| [Trend following](../papers/time-series-momentum/README.md) | Moskowitz et al. (2012), JFE | % per month | 1.58 | 1.24 | 0.29 (1.1) | 23% | 0.44 → 0.19 (0.8) | inconclusive |
| [Turn of the month](../papers/turn-of-the-month/README.md) | Lakonishok and Smidt (1988), RFS | % per month | 0.41 | 0.41 | 0.19 (2.2)\* | 46% | 0.24 → 0.14 (1.5) | decayed |

Who pays:

- **Forecasting the stock market**: Investors who leave stocks because a model calls them expensive. They miss a reward for risk that goes to those who stay, though the loss is not clear once their own lower risk is counted.
- **Moving-average timing**: We see no loser, because no gain is shown. Followers of the rule miss what the wild months earn, and investors who keep their stocks receive it.
- **Pre-FOMC drift**: Investors who sold before the announcement and bought back later, perhaps for fear of the news. Neither the authors nor our data can name them.
- **Pre-holiday returns**: People who sell one day too early, perhaps because they don't want to hold stocks while the exchange is closed. That is a guess, since prices don't show who trades.
- **Trend following**: The paper names firms that use futures to get rid of a risk. In the 12 contracts that we could test this was never clear, and since 2010 we see no one paying.
- **Turn of the month**: Probably funds that must sell before the month ends to have cash for pensions and dividends, and through them their clients. This comes from another study, and it is disputed.

### Portfolio choice

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Equal weights against optimised ones](../papers/naive-diversification/README.md) | DeMiguel et al. (2009), RFS | monthly Sharpe ratio | 0.053 | 0.053 | 0.026 (0.4) | 49% | 0.0011 → −0.0017 (−0.1) | nothing to follow |

Who pays:

- **Equal weights against optimised ones**: Probably investors who trust their own estimates and trade too much. Their costs go to brokers and dealers, and the paper names nobody on the other side.

### Statistical arbitrage

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Pairs of coins](../papers/crypto-pairs-frequency/README.md) | Fil and Kristoufek (2020), IEEE Access | % per month | 11.6 | 7.99 | −1.32 (−1.3) | −17% | 2.09 → −2.45 (−1.7) | mostly gone |
| [100 of the 101 formulas](../papers/formulaic-alphas/README.md) | Kakushadze (2016), Wilmott | Sharpe ratio a year | 2.27 | other data | −0.0026 (0.0) | – | −1.52 → −26.2 (−2.4)\*<br>% per year | absent |
| [Buying an hour's crash](../papers/intraday-crash-reversal/README.md) | Zawadowski et al. (2006), QF | % per trade | 1.93 | other data | −0.13 (−1.7) | – | −0.070 → −0.38 (−5.1)\* | absent |
| [Residuals of common factors](../papers/pca-statistical-arbitrage/README.md) | Avellaneda and Lee (2010), QF | Sharpe ratio a year | 1.44 | other data | −0.40 (−1.2) | – | −0.51 (−1.5) | absent |
| [Perpetual against spot](../papers/perpetual-arbitrage/README.md) | He et al. (2022), Working paper | Sharpe ratio a year | 3.79 | 4.13 | 2.30 (6.0)\* | 56% | 0.29 → 0.23 (1.0)<br>% per year | decayed |
| [32 rules from 151 Trading Strategies](../papers/trading-strategies-151/README.md) | Kakushadze and Serur (2018), Palgrave | Sharpe ratio a year | – | other data | 0.22 (2.1)\* | – | 2.42 → −19.8 (−1.5)<br>% per year | present |

Who pays:

- **Pairs of coins**: Probably people who traded small coins in a hurry and paid the traders on the other side. That is a hypothesis, because the data don't show who they were.
- **100 of the 101 formulas**: The followers of the formulas pay the exchange and the market makers. We saw nobody who pays the followers.
- **Buying an hour's crash**: The buyer who comes right after the crash gets no rebound and pays the fees and the spread. That they also lose to the sellers is not shown.
- **Residuals of common factors**: The followers of the rule pay the exchange, the market makers and, through funding, the traders on the other side of the contracts. We found nobody who loses to the followers.
- **Perpetual against spot**: The buyers of perpetuals, who paid dearly for borrowed money in the boom of 2020 and 2021. Today they seldom pay more than the trade costs.
- **32 rules from 151 Trading Strategies**: Traders who sell short what has just risen probably pay the followers of momentum, but this is not proved. A rule that trades the whole capital every day pays for that in costs.

### Stock selection

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Betting against beta](../papers/betting-against-beta/README.md) | Frazzini and Pedersen (2014), JFE | % per month | 0.70 | 0.68 | 0.50 (2.9)\* | 74% | 0.48 → 0.36 (1.3) | still positive |
| [Industry momentum](../papers/industry-momentum/README.md) | Moskowitz and Grinblatt (1999), JF | % per month | 0.43 | 0.30 | 0.37 (2.3)\* | 121% | 0.17 (1.1) | nothing to follow |
| [Long-term reversal](../papers/long-term-reversal/README.md) | De Bondt and Thaler (1985), JF | % per month | 0.68 | 1.36 | 0.36 (1.1) | 27% | 0.076 → −0.23 (−0.7) | inconclusive |
| [Momentum](../papers/momentum/README.md) | Jegadeesh and Titman (1993), JF | % per month | 1.31 | 1.33 | 0.70 (1.9) | 53% | 0.84 → 0.19 (0.6) | inconclusive |
| [Short-term reversal](../papers/short-term-reversal/README.md) | Jegadeesh (1990), JF | % per month | 1.99 | 2.38 | 0.70 (2.6)\* | 30% | −0.36 → −2.01 (−6.6)\* | decayed |
| [Triple momentum](../papers/triple-momentum/README.md) | Chen et al. (2014), JBF | % per month | 0.59 | 0.58 | 0.52 (3.4)\* | 90% | 0.17 → −0.35 (−1.8) | still positive |
| [Value and size](../papers/value-and-size/README.md) | Fama and French (1993), JFE | % per month | 0.40 | 0.38 | 0.23 (1.0) | 62% | 0.18 (0.8) | inconclusive |

Who pays:

- **Betting against beta**: Investors who want more than the market return but can't or won't borrow. They hold high-beta stocks instead, which pay too little for their risk.
- **Industry momentum**: Perhaps investors who are slow to take in news about an industry, and others who arrive late, when it is already popular. That is a guess, and our numbers show no clear loser.
- **Long-term reversal**: Most likely investors who sell a losing stock just before the new year, many of them to save tax, and so miss the January that follows.
- **Momentum**: Other papers point to investors who sell winners early and hang on to past losers, most likely because they do not want to admit a loss. In crashes such as that of 2009, the followers of the rule pay.
- **Short-term reversal**: Probably hurried sellers of falling stocks, whose loss no longer shows, and investors who own or buy stocks that have just risen, whose loss still does.
- **Triple momentum**: Perhaps private investors in smaller companies who sell on good news and buy on bad news. This is a hypothesis from a study of brokerage accounts, and our data do not show it.
- **Value and size**: In the sample most likely buyers of popular growth stocks, fund managers among them. From 2007 to 2020 it was the investors who bet on cheap companies.

### The effect of publication

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Decay of published stock signals](../papers/publication-decay/README.md) | McLean and Pontiff (2016), JF | % of its in-sample return | 57.9 | 48.5 | 59.2 (4.0)\* | 122% | n/a | holds |

Who pays:

- **Decay of published stock signals**: Mostly people who hold overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side.

### Volatility and risk

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Volatility from three averages (HAR)](../papers/har-volatility/README.md) | Corsi (2009), JFEC | % of the variation explained | 69.6 | 68.1 | 72.7 (14.9)\* | 107% | n/a | holds |

Who pays:

- **Volatility from three averages (HAR)**: No one: the model forecasts the size of a move and not its direction, and we tested no trade.

\* the 95% interval excludes “no effect”.

a → b: the version of the strategy that can be traded is not the one in the rest of the row; a is its result before costs, b its result after them. If this version has another unit, the unit stands below.

What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). What is made from the data of [Coin Metrics](https://github.com/coinmetrics/data) keeps its licence, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
<!-- /results -->

One row is special. In *Spread, impact and volatility* "no effect" means 100%, the spread at which a fast market maker breaks even, so its t-value
measures the distance from there.

## What the verdicts mean

Code assigns the verdicts, with the same rules for every study. Nobody writes one by hand. *Above zero* means that the whole 95% interval is above
zero; *smaller*, *more than half* and *less than half* are one-sided tests at 5%. When the data can't show something, the verdict calls it open and
not dead.

| Question | Verdict | When |
| --- | --- | --- |
| Does it reproduce? | **reproduced** | 75% to 133% of the published size, and above zero unless the paper's own number was not |
| | **partly** | our number is positive, but only one of these two conditions holds |
| | **not reproduced** | neither |
| | **not testable** | the paper's own result can't be rebuilt from public data |
| Is it there after the sample? | **holds** | above zero, and more than half of the effect in the sample |
| | **decayed** | above zero, but smaller than in the sample |
| | **still positive** | above zero, but neither of the two can be shown |
| | **mostly gone** | not above zero, and less than half |
| | **inconclusive** | not above zero, but half or more may still be there |
| | **reversed** | below zero |
| | **nothing to follow** | our own number in the paper's sample was not above zero |
| | **too few data** | fewer than 24 later observations |
| Is it there in another market? | **present** | above zero |
| | **absent** | not above zero, and less than half of the published size; a smaller effect may still be there |
| | **inconclusive** | neither can be shown |
| | **reversed** | below zero |
| Does it pay after costs? | **yes** | the version that can be traded earned something after costs, after the sample |
| | **no** | it lost |
| | **not shown** | neither is clear |
| | **not a strategy** | there is no trade to charge: the result is a relation, a forecast of volatility or an average of many signals |
| | **not tested** | the costs are not known for most of the later years |

The third question is for papers whose data are not public. There, a smaller size alone is not called decay, because it may come from the market and
not from time.

## Before you read too much into a verdict

*Reproduced* covers different amounts of work. In four of the 16 cases the monthly returns are the authors' own file (betting against beta, currency
carry, time series momentum, value and size). In four others somebody else had already sorted the stocks (momentum, short-term reversal, triple
momentum, the fall after publication), and one is a simulation run again (market making). The other seven start from prices, quotes or an index.

The 16 losses aren't 16 independent results. Twelve come from the same days of the same order books, and they say two things. A signal worth about one
basis point at best can't pay the fees of a regular client (eight studies), and a limit order at the end of the queue loses to the trades that fill it
even before fees (four). Some of these papers propose no trade at all. There we tested the simplest one, and the rule is ours.

*Decayed* appears only four times, although 16 of the 17 gains got smaller. The word needs data that show both things, that the effect shrank and that
something is left of it. Where the later years are too few or too noisy for that, the verdict is one of the other words.

Many answers are open simply because the data are short. Take an effect with the size and the volatility of momentum and 37 later years. If nothing
changed, or if nothing is left, the rules arrive at the exact word about half of the time. If half of the effect is left, they do so less than one
time in ten; otherwise they say *inconclusive* or *still positive*.

Part of the decay is luck and not time. Papers get published because their sample was good. If the true effect stands two standard errors above zero
and never changes, the median share left is still only about three quarters.

The standard errors allow for observations that depend on each other and stay reliable in short windows (equal-weighted cosine estimator with
Student's t; [Lazarus, Lewis, Stock and Watson 2018](https://doi.org/10.1080/07350015.2018.1506926)). Slopes and ratios that rest mostly on a few
weeks, such as those of a crisis, get a larger standard error and fewer degrees of freedom.

*Left* is the later effect as a share of the effect in our own reproduction. Reports that use the paper's own sample also give the interval of this
share, the half-life of the effect and what the data could have shown. For a mean return with 180 observations or more they also name the most likely
date of a sudden change.
