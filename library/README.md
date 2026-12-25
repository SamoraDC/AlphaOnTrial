# Library of strategies

> **Em português.** A nossa biblioteca de estratégias publicadas: as que funcionam, as que só aparecem antes dos custos, as que perderam
> dinheiro e as que os dados ainda não decidem. Cada linha leva ao estudo, com a reprodução do artigo, o teste nos anos seguintes, os
> custos, quem está do outro lado e a prova em Lean. Quem escolhe a prateleira é o programa, a partir dos resultados.

Every finished study of this repository, on the shelf where its results put it. The rules are those of the [front page](../README.md#verdicts): a
strategy *works* only if its version after costs is clearly above zero after the paper's sample. One line says who pays for the gain and
one why it worked or failed; the reports say which part of that is evidence and which a hypothesis. [What is proved](PROOFS.md) about each of them
in Lean is on a page of its own.

## What the studies teach so far

> **Em português.** O que dura: as leis do livro de ofertas e da volatilidade, o corte de risco e, com reservas, o momentum. O que não
> paga: correr atrás de ganhos de segundos com taxa comum, esperar no livro como negócio e comprar o que caiu. O que ajuda quem já vai
> negociar de qualquer forma: esperar no livro e, para quem só usa ordens a mercado, deixar o livro escolher o momento. O que engana: backtest sem
> atraso, um ano bom e a melhor de muitas regras. Cada frase abaixo leva ao estudo que a mede, e um programa confere se cada número está
> no relatório citado. A linha *In Lean* diz o que está provado sobre cada lição, com o nome do teorema: a prova mostra o que se segue das
> hipóteses, e os dados dizem se o mercado é assim. No fim estão as portas que os dados ainda deixam abertas.

**What lasts**

- **Laws last, trades do not.** [Order flow](../papers/order-flow-imbalance/README.md) explains 67.7% of the price moves of ten seconds on another
  market and years later (65% in the paper), and [past volatility](../papers/har-volatility/README.md) forecasts tomorrow's as well as ever (72.7%
  after 69.6% in the paper). Probably because a law takes nothing from anybody, so nobody is paid to end it. A trade lives on somebody's loss: the
  average [published signal](../papers/publication-decay/README.md) earned 59% less after its paper.
  *In Lean:* the more traders compete for a gap, the closer it comes to what a trade costs them, and not to zero
  ([`competition_leaves_the_cost`](../lean/Common.lean)); and even an exact law of the same ten seconds may forecast nothing of the next
  ([`an_exact_law_can_forecast_nothing`](../papers/order-flow-imbalance/OrderFlowImbalanceOutcome.lean)).
- **The order book does see ahead, but little.** [It beats](../papers/predictable-horizon/README.md) a forecast of no change up to 72 seconds ahead,
  yet it foresees only 5.1% of the squared move of the next second and 1.2% of a minute.
  *In Lean:* how much of a move a trader must foresee before orders at the market can pay, for any shape of the forecast
  ([`share_needed`](../papers/predictable-horizon/PredictableHorizonOutcome.lean)).
- **Risk is easier to cut than a gain is to earn.** Leaving stocks below their [ten-month average](../papers/moving-average-timing/README.md) still
  saves 19.3% of the volatility, and a dealer who [leans against the stock held](../papers/market-making/README.md) still cuts 57% of the risk. Neither
  shows a profit.
  *In Lean:* where stocks beat bills, a rule whose signal knows nothing looks calmer too, and has the lower Sharpe ratio
  ([`empty_signal_loses`](../papers/moving-average-timing/MovingAverageTiming.lean)), so calm alone is no proof of skill.
- **Buying winners is seen more often in later data than buying losers, and it lives where little money fits.** [Three signals on
  stocks](../papers/triple-momentum/README.md) kept 90% of their gain, but weighted by company size nothing is shown after costs. Among [32 rules on
  coins](../papers/trading-strategies-151/README.md) momentum is the only family with a clear gain after costs, 45.6% a year, and a few coins and
  one year made most of it.
  *In Lean:* in a market with one common factor the profit of buying winners has three sources, and only one of them is slow news
  ([`expected_profit`](../papers/momentum/Momentum.lean)); it pays only while crashes are rare enough
  ([`pays_iff_crashes_are_rare`](../papers/momentum/MomentumOutcome.lean)).
- **Waiting saves money for somebody who has to trade anyway.** It costs 20% to 30% less to [wait in the book
  first](../papers/realized-spread-term/README.md) and to buy at the market only if nobody came. For somebody who does not have to trade the same
  orders are a losing business.
  *In Lean:* for somebody who knows nothing about the next move, waiting is cheaper exactly when the loss per filled order and the maker's fee are
  less than the half-spread and the taker's fee ([`waiting_is_cheaper_iff`](../papers/realized-spread-term/RealizedSpreadTermOutcome.lean)).
- **A weak forecast is worth something to somebody who would trade anyway.** For a client who has to send a market order within a minute, the two best
  queues of the [order book](../papers/execution-timing/README.md) choose a moment that saves 0.31 basis points on 10,000 dollars, after the book and the
  fees (t = 11.5). The same signal takes 1.40 away from a client who waits with a limit order first, and costs 21.0 a round trip if nobody has to
  trade. The saving loses 17.7% of its average size a year.
  *In Lean:* for any price, any rule and any alternative, acting on a forecast pays exactly when the foreseen move exceeds what its user gives up, and
  for this client that is only a thinner book ([`the_hurdle_decides`](../papers/execution-timing/ExecutionTimingOutcome.lean)).
- **A small gain can stay for a century, and costs kill its fast version first.** Buying the [strongest
  industries](../papers/industry-momentum/README.md) of six months gained about the same in three periods since 1927 (0.30%, 0.30% and 0.37% a
  month), and still no profit is shown after costs; the version of one month gained as much since 1995 and lost 0.73% a month after them.
  *In Lean:* a rule that holds each ranking for h months trades at most 4/h dollars a month per dollar on each side, plus what prices moved
  ([`slow_rules_trade_little`](../papers/industry-momentum/IndustryMomentumOutcome.lean)).

**What does not last, or never paid**

- **At the speed of seconds the prize is real, and the fee is many times larger.** A gap between [two Bitcoin
  futures](../papers/mechanical-arbitrage/README.md) leaves 0.73 basis points (hundredths of a percent); four public fees take 22, or 8 for the best
  public client. The strongest forecasts of [the book](../papers/predictable-horizon/README.md) bring 1.03, and −21.8 is left after a round trip.
  *In Lean:* if no kind of gap gets better by waiting, some speed and some choice of gaps earn money exactly when some gaps leave more than four fees
  without delay; below that no speed and no choice helps ([`speed_helps_only_below_a_fee`](../papers/mechanical-arbitrage/MechanicalArbitrageOutcome.lean)).
- **A backtest without delay gets better while the market gets worse.** [On paper](../papers/exploratory-latency/README.md) the gain of following
  the leading exchange grew from 1.43 to 3.22 basis points an order, while the orders that still found the price they saw fell from 41% to 4%.
  *In Lean:* if larger gains bring more rivals, the orders that are filled earn less than the backtest says
  ([`backtest_too_good`](../papers/exploratory-latency/ExploratoryLatency.lean)).
- **Whoever waits in the book as a business loses before any fee**, because the price runs on after most fills: 0.63 basis points within
  [a second](../papers/realized-spread-term/README.md), 0.62 within [ten](../papers/order-flow-imbalance/README.md), 0.52 on the
  [spot market](../papers/market-making/README.md).
  *In Lean:* waiting orders earn on average exactly when the half-spread and the rebate exceed the move against them, however these are distributed
  ([`resting_pays_iff`](../papers/realized-spread-term/RealizedSpreadTermOutcome.lean)).
- **It is not the price that is against the maker but the choice of the fills.** In Bitcoin all [orders sent](../papers/imbalance-maker-taker/README.md)
  together were worth about nothing five seconds later (−0.03 basis points), those that the market filled 0.87 less than their price.
  *In Lean:* whatever decides who is filled, what the missed orders were worth never reaches the maker
  ([`fills_decide`](../papers/imbalance-maker-taker/ImbalanceMakerTakerOutcome.lean)). To be saved by withdrawing in time, the first in the
  [queue](../papers/negative-drift/README.md) must avoid more than 56% of the losses in bad fills and the last more than 92%, if the other fills
  together do not lose and those that are kept bring at most one price step each
  ([`how_good_the_forecast_must_be`](../papers/negative-drift/NegativeDriftOutcome.lean)).
- **Knowing where the price goes and standing in front are two things.** Reading the [two best queues](../papers/imbalance-market-making/README.md)
  adds 15.1 to a dealer's yearly Sharpe ratio if every market order brings a fill; at the end of a real queue the same rule loses 1.52 basis points a
  fill before fees.
  *In Lean:* if the price moves further against an order the more of the queue is gone, one place in the queue separates gain from loss, and a
  rebate can only move it back ([`one_place_decides`](../papers/imbalance-market-making/ImbalanceMarketMakingOutcome.lean)).
- **Buying what fell paid in no form that we tested, after costs:** not after [a month](../papers/short-term-reversal/README.md), not after [an
  hour's crash](../papers/intraday-crash-reversal/README.md) (−0.38% a trade), not against [common
  factors](../papers/pca-statistical-arbitrage/README.md), not after [years](../papers/long-term-reversal/README.md), where only January is left
  (5.06%).
  *In Lean:* if the part of a fall that comes back is not above zero, waiting for larger falls does not help either
  ([`no_filter_helps`](../papers/intraday-crash-reversal/IntradayCrashOutcome.lean)); and a profit measured from last prices can be the spread alone
  ([`spread_is_not_a_profit`](../papers/short-term-reversal/ShortTermReversal.lean)).
- **A gain without costs proves nothing.** On [perpetual futures](../papers/perpetual-arbitrage/README.md) the rule still shows 41.8% a year
  before costs in 2026 and not one trade after them; five coins earned 27.4% a year in the sample and 1.90% since.
  *In Lean:* whatever the fees, there is a market in which a backtest without costs earns any sum you name and nobody can earn anything after them
  ([`noise_alone`](../papers/perpetual-arbitrage/PerpetualArbitrageOutcome.lean)).
- **A forecast is worth at most the move that it forecasts.** Even somebody who knew the next half second of
  [Bitcoin](../papers/bitcoin-lead-lag/README.md) would gain at most 1.85 basis points in the best tenth of all moments, and a round trip costs 12.2. So
  before improving a model, compare the usual move of its horizon with the cost.
  *In Lean:* some rule pays exactly when the forecast itself exceeds the cost at some moments; how good it is on average does not decide
  ([`pays_iff_forecast_beats_cost`](../papers/bitcoin-lead-lag/BitcoinLeadLagOutcome.lean)).
- **Ask how far the price goes, not how often the forecast is right.** Forecasts of the side of the [next
  order](../papers/next-trade-sign/README.md) that were at least 90% sure were right in 90.8% of the cases, and the price went 2.57 basis points with them
  against 22.5 for a round trip.
  *In Lean:* if a miss brings no more than a hit, whoever follows a forecast loses at least the cost less the move after a hit, however often they are
  right ([`always_right_still_loses`](../papers/next-trade-sign/NextTradeSignOutcome.lean)).
- **A better score may know nothing.** The published gain from forecasting a minute with the [order flow of other
  assets](../papers/integrated-cross-ofi/README.md), 27 points of R², appears with random numbers too (36 to 38), because two methods were compared; with
  one method for both models other contracts take away 4.05 points.
  *In Lean:* if nothing can be forecast, least squares with q slopes on n minutes has an average out-of-sample R² of at most −q / (n + 1 − q),
  whatever the predictors are ([`knowing_nothing_costs`](../papers/integrated-cross-ofi/IntegratedCrossOfiOutcome.lean)). Ask first what a model scores on
  random numbers.
- **Whoever leaves the market for most days must keep more of the gain than of the swings.** The four days around the [turn of the
  month](../papers/turn-of-the-month/README.md) brought 7.17 of the 7.47% a year that US stocks earned above bills until 1986, and 4.56 of 9.14% since. By
  the averages measured, which are uncertain, a [day of a Fed announcement](../papers/pre-fomc-drift/README.md) had to earn 0.35% since 2011 and earned
  0.13%; the [day before a holiday](../papers/preholiday-returns/README.md) had to earn 0.26% since 1983 and earned 0.13%.
  *In Lean:* for any returns and any choice of days, such a rule wins exactly when it keeps a larger share of the premium than of the swings
  ([`rule_wins_iff`](../papers/turn-of-the-month/TurnOfTheMonthOutcome.lean)); whoever stays invested and only adds money on these days has a much lower
  bar ([`tilt_helps_iff`](../papers/preholiday-returns/PreholidayReturnsOutcome.lean)).
- **What is left of a famous pattern often sits in the smallest companies, where closing prices can flatter.** The day before a
  [holiday](../papers/preholiday-returns/README.md) still beats other days by 0.37% in the smallest tenth of US companies, and in the largest by 0.048%,
  which cannot be told from zero.
  *In Lean:* if shares close at least as near to the asking price before the holiday as the day before, whoever buys at the asking price and sells at
  the bid gets less than the index shows by at least the whole spread
  ([`closing_prices_hide_the_spread`](../papers/preholiday-returns/PreholidayReturnsOutcome.lean)).
- **Mixing many rules divides the risk, not the lack of a gain.** The average of [100 famous formulas](../papers/formulaic-alphas/README.md) earned
  nothing before costs, and all of them together lost 26.2% a year after them.
  *In Lean:* a mix earns what the average formula earns plus what its weights know, for any number of formulas and any correlation
  ([`a_mix_gains_iff`](../papers/formulaic-alphas/FormulaicAlphasOutcome.lean)).
- **One good year proves nothing.** Buying [every crash](../papers/intraday-crash-reversal/README.md) made 0.91% a trade in 2020 and lost
  afterwards; [pairs of coins](../papers/crypto-pairs-frequency/README.md) made 10.2% a month in 2018, 4.4% in 2019 and nothing that can be shown
  since.
  *In Lean:* how many years an effect needs to stand out from luck ([`observations_needed`](../lean/Common.lean)), and how often the best of many
  worthless rules looks good ([`luck_of_the_best`](../papers/trading-strategies-151/TradingStrategiesOutcome.lean)).

**Who pays**

- **Where a gain lasted, the loser has a reason to go on losing:** investors who [may not borrow](../papers/betting-against-beta/README.md), owners
  of dear shares that are [hard to sell short](../papers/publication-decay/README.md), people who [sell losers before the new
  year](../papers/long-term-reversal/README.md). Some of these reasons are evidence and some are hypotheses; the reports say which.
  *In Lean:* what one investor earns above the market is what the others earn below it ([`gain_is_paid_by_the_others`](../lean/Common.lean)); the
  bet on calm shares pays exactly when a borrowing limit binds somebody
  ([`bab_pays_iff_a_limit_binds`](../papers/betting-against-beta/BettingAgainstBeta.lean)).
- **Where it went, nobody is seen to pay any more**, as in [trend following](../papers/time-series-momentum/README.md) since 2010. A gain whose
  loser cannot be named is the first to doubt.

**What is still open**

- **The first place in the queue without a fee.** It made [0.38 basis points a fill](../papers/imbalance-market-making/README.md) before fees, which
  may be chance (t = 1.44), and public data do not show places. Only orders of one's own can decide it.
- **Momentum among coins.** The best single rule of [32](../papers/trading-strategies-151/README.md) does not stand out once all are counted; it
  needs a test of its own on other data.
- **The moment of an order, on days that nobody has looked at.** The [saving](../papers/execution-timing/README.md) is small, falls from year to year and was
  measured for one size of order. It is the first candidate for the days that are kept in reserve.
- **Losers held only in January.** The [rebound](../papers/long-term-reversal/README.md) is clear, its cost in the smallest companies is not known.

## The shelves

<!-- shelves: written by `python -m paperlab report`, do not edit -->
**39 strategies and laws**: works after costs 1, there before costs, no profit shown after them 7, cannot be told yet 12, loses after costs 16, laws and measurements 3.

**Counted together.** 36 of them were traded on paper after costs. If none of these earned or lost anything, luck alone would still put 0.9 on the shelf of those that work. After a correction for 36 tests at once, 1 still earns something (Choosing the moment to trade) and 15 still lose (Slow Bitcoin markets, What a backtest without delay invents, Imbalance, taking or making, Market making with queue imbalance, Cross-impact, Buying an hour's crash, Market making, Mechanical arbitrage, Negative drift of limit orders, Side of the next trade, How far the book sees, Fading impact of trades, Term structure of realized spreads, Short-term reversal, Spread, impact and volatility).

| Kind of strategy | Studies | There later, before costs | Earns after costs | Loses after costs |
| --- | ---: | ---: | ---: | ---: |
| market making | 5 | 4 | 0 | 5 |
| market timing | 4 | 2 | 0 | 0 |
| momentum | 4 | 3 | 0 | 0 |
| reversal | 4 | 1 | 0 | 2 |
| arbitrage | 2 | 2 | 0 | 1 |
| lead and lag | 2 | 2 | 0 | 2 |
| many rules | 2 | 1 | 0 | 1 |
| other | 2 | 1 | 0 | 2 |
| price forecast | 2 | 2 | 0 | 2 |
| trend | 2 | 0 | 0 | 0 |
| carry | 1 | 0 | 0 | 0 |
| execution | 1 | 1 | 1 | 0 |
| low risk | 1 | 1 | 0 | 0 |
| pairs | 1 | 0 | 0 | 0 |
| portfolio rule | 1 | 0 | 0 | 0 |
| price impact | 1 | 0 | 0 | 1 |
| value | 1 | 0 | 0 | 0 |

*Counted only where the 95% interval of the study excludes zero.*

## Works after costs

The version that can be traded earned something after costs, after the sample.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Choosing the moment to trade](../papers/execution-timing/README.md) | execution | 1 minute | 33.3 (% of the spread) | 72.0 (15.1)\* | 0.31 (11.5)\* (basis points of the value traded) | −17.7 % per year | The owners of the last resting orders on a thin queue: most or all of the half-spread, which they keep when a client trades by the clock, is gone ten seconds later. | The forecast is far too small to pay for a trade, but this client would trade and pay the fee anyway, and gives up only a somewhat thinner book. |

## There before costs, no profit shown after them

The effect is still visible in later data. What is left after costs is too small or too uncertain.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Perpetual against spot](../papers/perpetual-arbitrage/README.md) | arbitrage | hours to weeks | 3.79 (per year) | 2.30 (6.0)\* | 0.23 (1.0) (% per year) | 56% left | Buyers of perpetuals who paid dearly for borrowed money in the boom of 2020 and 2021; today they seldom pay more than the trade costs. | Fees stayed while gaps shrank, so the occasions went: most of the income was gone by May 2021, before the paper appeared, and what came back in 2024 did not last. |
| [Pre-holiday returns](../papers/preholiday-returns/README.md) | market timing | 8 days a year | 0.34 (% per holiday) | 0.096 (2.7)\* | 0.030 (0.9) (% per holiday) | 28% left | Whoever sells one close too early; perhaps people who do not want to hold shares while the exchange is closed, which is a hypothesis. | The gain of these days fell by more than half while the rest of the year paid more, so a rule that leaves the market for all other days gives up most of what stocks pay; much of the fall came before the article was printed. |
| [151 Trading Strategies](../papers/trading-strategies-151/README.md) | many rules | a day to 12 weeks | – (a year) | 0.22 (2.1)\* | −19.8 (−1.5) (% per year) |  | Probably those who sell short what has just risen, which is not proved; whoever trades the whole capital every day is the one who pays the costs. | What the average rule earned was no more than its trades cost; momentum trades little and kept its gain, but most of that came in 2026. |
| [Turn of the month](../papers/turn-of-the-month/README.md) | market timing | 4 days a month | 0.41 (% per month) | 0.19 (2.2)\* | 0.14 (1.5) (% per month) | 46% left | Probably funds that must sell before the month ends to have cash for pensions and dividends, and so their clients; this is evidence from another study, and disputed. | The four days are now less far ahead of the others, because they earn less and the rest of the month earns more, above all the three days just before them; so a rule that leaves the market for the other days gives up half of the premium to avoid half of the swings. |
| [Bitcoin momentum](../papers/bitcoin-momentum/README.md) | momentum | a week | 0.19 (% next week per 1% this week) | 0.12 (2.2)\* | 3.72 (1.8) (% per week) | 61% left | Probably large, early holders who sell into a rise to take their gain and miss the next week's extra gain; this is a hypothesis. | The rise after a good week is smaller than before and hangs on few very good weeks; fees and spread make it uncertain. |
| [Betting against beta](../papers/betting-against-beta/README.md) | low risk | a month | 0.70 (% per month) | 0.50 (2.9)\* | 0.36 (1.3) (% per month) | 74% left | Investors who want more than the market but may not or will not borrow, so they hold high-beta stocks that pay too little for their risk. | The gain is still there before costs, but it needs borrowed money and much trading in small companies, and in the paper's version that costs as much as it earns. |
| [Triple momentum](../papers/triple-momentum/README.md) | momentum | 1 to 3 months | 0.59 (% per month) | 0.52 (3.4)\* | −0.35 (−1.8) (% per month) | 90% left | Perhaps private investors in smaller companies who sell on good news and buy on bad; a hypothesis from another study of brokerage accounts, our data do not show it. | The mix stayed above zero mostly because past returns earned more, which may be chance, while earnings news earned less, perhaps because prices now take it in faster; weighted by company size, too little is left to pay for the trading. |

## Cannot be told yet

The later data are too few or too noisy, or there was no clear effect to follow.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Pairs of coins](../papers/crypto-pairs-frequency/README.md) | pairs | a day | 11.6 (% per month) | −1.32 (−1.3) | −2.45 (−1.7) (% per month) | gone by 2020 | Hypothesis: traders of small coins in a hurry, who paid whoever took the other side; candles do not show who they were. | The gain of one round trip fell from about 1.0% to 0.5% while its assumed cost stayed at 0.6%, and most of the fall came before the article was printed. |
| [Pre-FOMC drift](../papers/pre-fomc-drift/README.md) | market timing | 1 day | 0.36 (% per meeting) | 0.13 (1.2) | 0.031 (0.3) | 36% left | Whoever sold stocks before the announcement and bought them back later, perhaps for fear of the news; neither the authors nor our data can name them. | The meeting days paid less than before and all other days nearly three times as much, so the meetings no longer held enough of the market's gain to make up for sitting out the others; both changes may be partly chance. |
| [Residuals of common factors](../papers/pca-statistical-arbitrage/README.md) | reversal | about a week | 1.44 (a year) | −0.40 (−1.2) | −0.51 (−1.5) |  | Nobody was seen to pay the rule; whoever follows it pays the exchange, those who quote the prices and, through funding, the traders on the other side. | In the first five days after the signal, prices came back on average by less than a round trip costs; decided six times a day, the same rule gained no more and paid five and a half times the costs. |
| [Currency carry](../papers/currency-carry/README.md) | carry | a month | 5.08 (% per year) | 0.34 (0.2) | 0.34 (0.2) | 7% left | Most likely those who owe high-rate currencies and pay for foreign money; perhaps also savers who hold low-rate currencies as shelter from crises. | Since 2010 high-rate currencies fell by about as much as their extra interest paid, so almost nothing was left; eleven years cannot say whether that lasts. |
| [Forecasting the stock market](../papers/equity-premium-prediction/README.md) | market timing | a month | 0.23 (points per year) | 0.31 (1.9) | −0.059 (−0.7) (% per month) | no: the predictors still miss | Investors who leave stocks because a model calls them expensive: they miss the reward for risk, which goes to those who hold on. After counting their lower risk, the loss is not clear. | The predictors were never clearly better than the past average; who left stocks because of them missed part of the reward for risk. |
| [Industry momentum](../papers/industry-momentum/README.md) | momentum | 6 months | 0.43 (% per month) | 0.37 (2.3)\* | 0.17 (1.1) | 121% left | Hypothesis: investors who are slow to take in news about an industry, and others who arrive late when it is already popular; our numbers show no loser clearly. | The average gain of the six-month rule was small in every period, and after costs thirty years cannot tell it from luck; the one-month rule gains no more and trades almost six times as much. |
| [Long-term reversal](../papers/long-term-reversal/README.md) | reversal | a month (in the paper 3 years) | 0.68 (% per month) | 0.36 (1.1) | −0.23 (−0.7) (% per month) | 27% left | Most likely people who sell losers just before the new year, many of them to save tax, and miss the January that follows. | Losers rebound by about 5% in January, most of all in the smallest companies, but fall behind from October to December; weighted by size, January does not pay for the rest of the year and the trades. |
| [Momentum](../papers/momentum/README.md) | momentum | 6 months | 1.31 (% per month) | 0.70 (1.9) | 0.19 (0.6) (% per month) | 53% left | Holders of past losers and people who sell winners early, most likely because they do not want to admit a loss; followers of the rule pay in crashes such as 2009. | Winners were ahead by about half as much as before, which is not clearly more than nothing; weighted by company size, trading takes most of what is left. |
| [Moving-average timing](../papers/moving-average-timing/README.md) | trend | a month | 0.14 (per year) | 0.057 (0.2) | 0.050 (0.2) | the calm stayed, the gain is not shown | No loser is seen, because no gain is shown. The follower goes without what the wild months earn; whoever keeps the shares receives it. | Stocks are still twice as wild while the rule is out, but since 2006 these months earned 0.99% a month above bills, so leaving them gained little. With 48 such months this may be chance. |
| [Equal weights against optimised ones](../papers/naive-diversification/README.md) | portfolio rule | a month | 0.053 (monthly Sharpe ratio) | 0.026 (0.4) | −0.0017 (−0.1) (monthly Sharpe ratio) | 49% left | Probably investors who trust their own estimates and trade too much; their costs go to brokers and dealers. The paper names nobody on the other side. | The paper blames errors in the estimated averages for the poor optimised portfolios. It also divides their weights by a net sum that can be almost zero, so a few single months weigh heavily in the result; the lead of equal weights was never clear of luck. |
| [Trend following](../papers/time-series-momentum/README.md) | trend | a month | 1.58 (% per month) | 0.29 (1.1) | 0.19 (0.8) (% per month) | 23% left | In the paper, firms that use futures to be rid of a risk; in the 12 contracts we could test this was never clear, and since 2010 nobody is seen to pay. | The gain fell before costs and before the article was printed, most likely around 2009; others find that prices moved less and turned more often, but the cause is not proved. |
| [Value and size](../papers/value-and-size/README.md) | value | a year | 0.40 (% per month) | 0.23 (1.0) | 0.18 (0.8) | 62% left | In the sample, most likely buyers of popular growth stocks, among them fund managers; from 2007 to 2020 those who bet on cheap companies. | The premium swings so much that 35 years cannot tell; most of the loss from 2007 to 2020 came from growth stocks becoming dearer. |

## Loses after costs

The version that can be traded lost money after costs, and that is not bad luck.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Slow Bitcoin markets](../papers/bitcoin-lead-lag/README.md) | lead and lag | 0.5 seconds | 28.9 (R² in %) | 4.25 (6.1)\* | −11.0 (−42.7)\* (basis points per round trip) | −10.8 % of its average | Owners of resting orders lose a little on average, whether or not a forecast warned of the order; the trader on the forecast pays the book and two fees, and the exchange earns. | The forecast is real, but the move that it forecasts is about a twentieth of the cost of a round trip. |
| [What a backtest without delay invents](../papers/exploratory-latency/README.md) | lead and lag | 2 seconds | 2.09 (basis points per order) | 2.35 (17.4)\* | −11.5 (−62.6)\* (basis points per round trip) | on paper it grew; the round trip before fees went from 1.25 to -0.38, which cannot be told from zero | The slow follower, who is filled mostly when the price does not move the right way, and pays the book and two fees. Where a fast trader wins, the owner of the old quote pays. | The price moves before an order arrives, above all when the signal is right; more and faster rivals would explain it, but the data do not name them. |
| [Imbalance, taking or making](../papers/imbalance-maker-taker/README.md) | market making | seconds | 1.96 (basis points per round trip) | 1.93 (42.0)\* | −22.6 (−11.5)\* (basis points per round trip) | 101% left | By our estimate of the queues, owners of resting orders behind the first place: after a fill the price is 0.87 basis points against them; the taker who gains it pays more than that to the exchange. | The market fills a waiting order mostly when the price turns against it, which costs more than the rebate, and what the taker gains by the signal is less than half of the lowest public fees. |
| [Mechanical arbitrage](../papers/mechanical-arbitrage/README.md) | arbitrage | seconds | 0.74 (basis points) | 0.73 (22.0)\* | −22.2 (−146.5)\* (basis points per round trip) | −10.4 % per year | Owners of resting orders in the inverse contract, who lose more when hit on the side of an open gap; and whoever trades the gap with public fees. | The gaps are real and close within seconds, but each is worth less than a basis point, and the lowest public fees for four orders cost about ten times that. |
| [Negative drift of limit orders](../papers/negative-drift/README.md) | market making | 1 second after the fill | 0.45 (price steps) | 1.42 (14.4)\* | −4.07 (−29.4)\* (basis points per fill) | no: the last in the queue lost 1.6 to 2.4 basis points per fill in every half-year; the growth in price steps (13% a year) probably comes from finer steps | The owners of waiting orders, most of all those at the end of the queue; the trader in a hurry gains the move and hands it to the exchange as a fee. | Between 70% and 92% of the fills come in the moment of a move against the order, and even the others are followed by one, so the half-spread is lost before any fee. |
| [Side of the next trade](../papers/next-trade-sign/README.md) | price forecast | 10 seconds | 3.00 (percentage points) | 1.85 (12.0)\* | −21.7 (−12.0)\* (basis points per round trip) | −0.36 % of the average | Owners of quotes left standing in front of an order that the model expected: the price runs further against them than after an unexpected one; the exchange keeps more than the taker gains. | Even when the model is more than 90% sure the price goes only 2.6 basis points its way, 2.8 after a hit, and a round trip costs 22.5, so no share of hits is enough. |
| [How far the book sees](../papers/predictable-horizon/README.md) | price forecast | 10 seconds | 3.89 (average price changes) | 28.5 (7.3)\* | −21.8 (−12.3)\* (basis points per round trip) | the next second: not shown (-4.2% a year, t = -0.7); ten seconds: from above 6.3% in 2023 to 3.4% or less since (a description, not tested) | The owner of a resting order that the forecast points against: 1.12 basis points more per fill at the front of the queue; further back both sides lose, and the gap of about 0.2 may be chance. | The book does see the next seconds, but the strongest forecasts bring about 1 basis point and a round trip costs more than 20; even in Bitcoin, the cheapest contract, two fees are over ten times the move. |
| [Term structure of realized spreads](../papers/realized-spread-term/README.md) | market making | 1 second | 1.46 (basis points of the dollars traded, all contracts together) | −0.63 (−16.1)\* | −14.4 (−16.1)\* (basis points per fill, average contract) | no clear change: a loss of 0.5 to 0.8 in every half-year | The owners of resting orders: within a second the price moves further against them than they earned at the fill, and what traders in a hurry gain from it goes to the exchange as fees. | In the most traded contracts the spread is one tiny price step, and the price moved half as much again as the passive side earned at the fill; only a rebate above 0.63 basis points would have covered it. |
| [Market making with queue imbalance](../papers/imbalance-market-making/README.md) | market making | up to 30 minutes | 13.0 (Sharpe ratio a year) | 15.1 (8.6)\* | −4.14 (−23.3)\* (basis points per fill) | not shown: -19% of its average per year (t = -1.9) | Owners of resting orders, above all those who wait while their own queue is the short one; a newcomer who follows the rule is one of them. | The imbalance tells where the price goes, but an order at the back is filled mostly when the price is about to pass it, by almost twice the half-spread that it earned. |
| [Cross-impact](../papers/integrated-cross-ofi/README.md) | price impact | 1 minute | 27.0 (points of R²) | −4.05 (−4.5)\* | −22.0 (−11.9)\* (basis points per round trip) | −3.93 % per year | Whoever trades on the forecast pays the owners of the quotes and the exchange; nobody is seen to lose by noticing the flow of other assets late. | The two forecasts were estimated by different methods; with one method the flow of other contracts adds nothing, so no move is there to pay the costs. |
| [Market making](../papers/market-making/README.md) | market making | 3 minutes | 48.0 (% of the risk of symmetric quotes) | 56.5 (31.5)\* | −1,350 (−11.1)\* (half-spreads per session) | the cut in risk held, the profit became a loss | In the model, traders in a hurry; on Binance, the slow dealer, whose quotes are filled mostly when the price is running through them. | Leaning against the inventory cuts the risk as promised, but real prices keep moving against a filled quote by more than the half-spread it earned. |
| [Buying an hour's crash](../papers/intraday-crash-reversal/README.md) | reversal | 1 hour | 1.93 (%) | −0.13 (−1.7) | −0.38 (−5.1)\* (%) | no rebound since 2022 | Whoever buys the crash at once gets no rebound and pays the fees and the spread; a loss to the sellers as well is not shown. | On average nothing of the fall came back, so nothing could pay for two trades; in the most traded contracts the price rose, but a profit after costs is not shown there. |
| [The 101 formulas](../papers/formulaic-alphas/README.md) | many rules | a day | 2.27 (a year) | −0.0026 (−0.0) | −26.2 (−2.4)\* (% per year) | nothing was there to fade | Nobody was seen to pay the formulas; whoever follows them pays the exchange and those who quote the prices. | The average formula earned nothing before costs, and mixing spreads the risk but cannot add a gain that is not there; trading nearly the whole capital every day did the rest. |
| [Short-term reversal](../papers/short-term-reversal/README.md) | reversal | a month | 1.99 (% per month) | 0.70 (2.6)\* | −2.01 (−6.6)\* (% per month) | 30% left | Hurried sellers of falling stocks, whose loss no longer shows, and those who own or buy stocks that just rose, whose loss still does. | The rebound is left only in the smallest companies and mostly on the first day, where part of it may be the jump between bid and ask; costs are larger than the gain. |
| [Fading impact of trades](../papers/propagator-response/README.md) |  |  | 96.0 (% of the response with permanent impact) | 78.9 (41.0)\* | −16.3 (−18.4)\* (basis points per round trip) |  |  | *The report is being written.* |
| [Spread, impact and volatility](../papers/spread-impact-volatility/README.md) |  |  | 108 (% of the line) | 26.4 (−24.3)\* | −14.7 (−16.4)\* (basis points per fill) |  |  | *The report is being written.* |

## Laws and measurements

Not a strategy by itself: facts that strategies build on, such as volatility, impact and spread.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Order flow imbalance](../papers/order-flow-imbalance/README.md) | price impact | 10 seconds | 65.0 (R² in %) | 67.7 (68.1)\* |  | not shown: 57% to 68% in the half-years on Bybit, lowest in 2026 | The owners of resting orders: the price moves further against them within ten seconds than they earned at the fill. | The law probably comes from how an order book works, so nobody can trade it away; but it explains the present and not the future, and what little the flow foretells is far below the fees. |
| [Volatility from three averages (HAR)](../papers/har-volatility/README.md) | volatility forecast | a day | 69.6 (%) | 72.7 (14.9)\* |  | 107% left | Nobody: it forecasts the size of the moves, not their direction, and no trade was tested. | Volatility comes in long waves, so its own past forecasts it. That did not change with the years, although yesterday alone does most of the work. |
| [Decay of published stock signals](../papers/publication-decay/README.md) | stock signals | months | 57.9 (% of its in-sample return) | 59.2 (4.0)\* |  | the fall itself: 59% less than in the sample | Mostly holders of overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side. | After their papers came out the signals earned about four tenths of what they had in the sample, and so again after 2014; the paper puts at most 26 points of the fall down to luck and the rest to investors who read it. |
<!-- /shelves -->

## How to read it

- **Before costs is not a profit.** Many effects are real and still pay nothing: competition closes a gap down to the cost of the fastest and
  cheapest trader, not to zero. [`Common.lean`](../lean/Common.lean) proves this for traders who compete for one gap.
- **Fades** is the share of the effect that is left after the paper's sample or, where the paper's own data are not public, the change per year
  in our data.
- **Many tests, some luck.** With many strategies on the shelf a few look good by chance. The shelves judge each strategy alone; *counted together*
  asks which of them would still stand if all of them had been tried by one person (Holm's correction, 5% for the whole library).
- Fees are those of a regular client. A fund or a market maker pays less and can keep what others cannot.
