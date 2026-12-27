# Library of strategies

> **In short.** *Still there:* the laws of the order book and of volatility, and rules that cut risk. *Perhaps still there:* momentum before costs.
> After costs, no version of it is safe from luck. *Didn't pay:* trading at the usual fee on signals that last seconds, market making, and buying what
> has just fallen. *Cheaper if you have to trade anyway:* a limit order first or, if you use only market orders, letting the order book pick the
> moment. *Easy to fall for:* a backtest without delay, one good year, and the best of many rules.

One study can mislead, so this page starts with what the 39 studies teach together. Each lesson links to its studies, and a test checks that the
numbers in it are in their reports. The terms are in the [glossary](../docs/GLOSSARY.md), and "we" means the owner of the project and the AI agents
that did the work.

The shelves further down sort the studies by result, with [the same rules](../library/SCOREBOARD.md#what-the-verdicts-mean) for all of them. A
strategy *works* only if its result after costs is clearly above zero out of sample, with the whole 95% interval on that side. The tables also say who
pays and why a strategy worked or failed. Which part of that is evidence and which is a hypothesis is in the reports. Numbers made from data of others
keep the terms of their providers, those from Binance Vision CC BY-NC-SA 4.0 ([list](../docs/DATA.md)).

## What the studies teach so far

**Still there**

- **Laws have held up better than trades.** [Order flow](../papers/order-flow-imbalance/README.md), the balance of buying and selling in the order
  book, explains 67.7% of the price moves of the same ten seconds. That is in crypto futures, years after the paper found 65% in US stocks. [Past
  volatility](../papers/har-volatility/README.md) predicts tomorrow's as well as ever, with 72.7% of the variation explained against 69.6% in the
  paper. The average [published stock signal](../papers/publication-decay/README.md), on the other hand, earned 59% less from 2014 to 2025 than in the
  sample of its paper. The reason is probably that a law takes nothing from anyone, so no one gains by ending it. A trade lives on someone's loss.
- **The order book sees about a minute ahead.** On average it [beats](../papers/predictable-horizon/README.md) a forecast of no change up to 72
  seconds ahead, although a few days with long horizons dominate that average. And it doesn't see much: 5.1% of the squared price move over the next
  second, and only 1.2% over the next minute.
- **Two old rules still cut risk without showing a profit.** Selling stocks when they are below their [ten-month
  average](../papers/moving-average-timing/README.md) takes 19.3% off the volatility of buy and hold, on top of what sitting out random months would
  do. A market maker who [shifts the quotes](../papers/market-making/README.md) to bring the inventory back towards zero cuts 57% of the risk.
- **Momentum has held up better than reversal, but after costs no version is safe from luck.** A mix of [three signals on
  stocks](../papers/triple-momentum/README.md), a rising price plus sales and earnings above expectations, kept 90% of its gain before costs. For the
  tradable version, value-weighted and after costs, we can't show a gain. On coins, momentum is the best of six families among [32
  rules](../papers/trading-strategies-151/README.md), with 45.6% a year after costs (the average day times 365, not compounded; t = 2.2). But the best
  of six needs a t of about 2.5 before luck becomes unlikely. Most of the gain also came in a single year, 2026, and most of that year's gain came
  from a few coins.
- **Industry momentum has made about the same for a century.** Buying the [strongest industries](../papers/industry-momentum/README.md) of the past
  six months and shorting the weakest gained 0.30%, 0.30% and 0.37% a month in three periods since 1927. After costs we can't show a profit. The fast
  version, which looks back one month, gained as much before costs since 1995, but it trades so much that it lost 0.73% a month after costs.

**For a client who has to trade anyway**

- **The one rule that survived its costs saves a client 0.31 basis points.** The client has to send a market order within a minute anyway. The rule
  compares how much is waiting at the two best prices of the [order book](../papers/execution-timing/README.md) and picks the moment. On 10,000
  dollars that is what it saves after the book and the fees (t = 11.5). The forecast is weak, so it only helps with an order you would send in any
  case. For a client who waits with a limit order first, the same signal makes things worse by 1.49, and a trader who doesn't have to trade loses 21.0
  per round trip. A [final test](reserve/README.md) on 96 days set aside for it confirmed the saving (0.30). But with 400,000 dollars only 0.12 was
  left in Bitcoin, which is barely above zero and no longer clear without the seven days that another study had read.
- **A limit order first is 20% to 30% cheaper than a market order.** That is [in our simulation](../papers/realized-spread-term/README.md), for a
  client who has to trade anyway, has no view on the next move and sends a market order only if the limit order isn't filled. A trader who doesn't
  have to trade loses money with the same orders.

**Signals too small to trade**

- **A fast signal is worth a fraction of its fees.** The gap between [two Bitcoin futures](../papers/mechanical-arbitrage/README.md) is real and
  leaves 0.73 basis points on average. But using it takes four orders, whose fees add up to 22, or to 8 at the best public rate. The strongest
  forecasts from [ten levels of the book](../papers/predictable-horizon/README.md) bring 1.03 within ten seconds, and after the costs of a round trip
  −21.8 is left.
- **If the price moves less than the trade costs, no model will help.** Even a trader who knew the next half second of
  [Bitcoin](../papers/bitcoin-lead-lag/README.md) would gain at most 1.85 basis points in the best tenth of all moments, and a round trip costs 12.2.
  So before you improve a model, compare the usual move over its horizon with the cost.
- **Being right 90.8% of the time isn't enough.** That is how often a forecast of the side of the [next order](../papers/next-trade-sign/README.md)
  came true when the model was at least 90% sure. On average the price then went 2.57 basis points its way, and a round trip costs 22.5. How far the
  price goes matters more than how often the forecast is right.
- **Predicting order flow doesn't even pay for the spread.** On eight crypto futures, past orders predict the net direction of the next hundred with
  an R² of 13.0%. For the price it is only 0.14%, because the [impact of each trade fades](../papers/propagator-response/README.md). Trading on the
  expected side and holding for ten seconds gains 0.48 basis points before costs, and the spread alone costs 1.30.

**Market making**

- **Resting orders lose money before any fee.** After most fills the price keeps moving against the order, which is adverse selection. Net of the
  half-spread earned, the average loss is 0.63 basis points [within a second](../papers/realized-spread-term/README.md), 0.62 [within
  ten](../papers/order-flow-imbalance/README.md) and 0.52 on the [spot market](../papers/market-making/README.md). So waiting in the book as a
  business didn't pay in our tests.
- **The maker's problem is which orders get filled.** Five seconds after a [fill in Bitcoin](../papers/imbalance-maker-taker/README.md) the price
  stood 0.87 basis points against the order, by our estimate of the queue. But all simulated orders together, filled or not, were worth about nothing
  (−0.03). So prices in general don't move against the maker. It's the unfilled orders that would have gained, on average.
- **A market maker who reads the queues still loses at the end of one.** If every market order filled the quotes, watching the [two best
  queues](../papers/imbalance-market-making/README.md) would add 15.1 to the annualised Sharpe ratio. At the end of a real queue the same rule loses
  1.52 basis points a fill before fees. The signal is the same in both cases, and only the fills differ.
- **Why is the book full of limit orders if they lose money?** On [eight crypto futures](../papers/spread-impact-volatility/README.md) the quoted
  spread is only 26% of what a fast market maker needs to survive the price moves that trades cause. Perhaps many of the orders belong to clients who
  have to trade anyway. A market maker compares a limit order with doing nothing, while these clients compare it with a market order, whose fee is 3.5
  basis points higher. That they own many of the orders is a hypothesis.

**Faded, or never paid**

- **We tried four ways of buying what had fallen, and none paid after costs.** It didn't work after [a bad
  month](../papers/short-term-reversal/README.md), after [an hour's crash](../papers/intraday-crash-reversal/README.md) (−0.38% a trade), when the
  fall was measured against [common factors](../papers/pca-statistical-arbitrage/README.md), or after a fall of [several
  years](../papers/long-term-reversal/README.md). In the last case only the rebound in January is left, 5.06% before costs.
- **Calendar rules now sit out days that pay.** Until 1986, the four days around the [turn of the month](../papers/turn-of-the-month/README.md)
  brought 7.17 of the 7.47% a year that US stocks earned above bills. Since then they have brought 4.56 of 9.14%. By our averages, which are
  uncertain, the [day of a Fed announcement](../papers/pre-fomc-drift/README.md) had to earn 0.35% before costs since 2011 to make up for leaving the
  market on the other days, and it earned 0.13%. The [day before a holiday](../papers/preholiday-returns/README.md) had to earn 0.26% with costs since
  1983, and it earned 0.13% too. The condition behind this is a theorem ([`rule_wins_iff`](../papers/turn-of-the-month/TurnOfTheMonthOutcome.lean)).
  If the market earns more than bills on average, then for any distribution of returns and any choice of days, such a rule has the higher Sharpe ratio
  after costs if, and only if, it keeps a larger share of the market's gain above bills than of its volatility.
- **When a famous pattern survives, it's often in the smallest companies.** The day before a [holiday](../papers/preholiday-returns/README.md) still
  beats other days by 0.37% in the smallest decile of US companies. In the largest decile the lead is 0.048%, which can't be told from zero. And in
  small companies, closing prices can make a pattern look better than it is.
- **Mixing 100 formulas divides the risk but creates no gain.** On crypto futures, the average of these [famous
  formulas](../papers/formulaic-alphas/README.md) earned nothing before costs. All of them together lost 26.2% a year after costs.

**Easy to fall for**

- **Random numbers bring a larger gain than the published signal.** The paper adds the [order flow of other
  companies](../papers/integrated-cross-ofi/README.md) to a one-minute forecast for US stocks and gains 27 points of R². We ran the same comparison on
  random numbers, where there is nothing to predict, and it still showed a gain, of 36 to 38 points. How can noise improve a forecast? It can't. The
  comparison fits its two models by different methods. The one without the other companies uses least squares, and with seven predictors and only 30
  minutes of data its forecasts come out far too large. The one with them uses LASSO, which shrinks its forecasts, and when there is nothing to know,
  the smaller forecast gets the better score. With one method for both the gain is gone, and in crypto futures the flow of the other contracts lowers
  R² by 4.05 points. A theorem says how badly a model without any information has to score
  ([`knowing_nothing_costs`](../papers/integrated-cross-ofi/IntegratedCrossOfiOutcome.lean)). If the returns are unrelated to each other and equally
  volatile, and each of n + 1 minutes is forecast from the other n by least squares with q slopes, the average out-of-sample R² is at most
  −q / (n + 1 − q), whatever the predictors are. With the paper's 30 minutes and eight numbers to estimate, that is at most about −35%, and the
  paper's least-squares model scores no better. This doesn't prove that the authors' models know nothing, but a comparison of two methods can't show
  that they know something. So before you trust a score, ask what random numbers get.
- **A backtest without delay gets better while the market gets worse.** From April 2023 to late 2026, the gain on paper from [following the leading
  exchange](../papers/exploratory-latency/README.md) grew from 1.43 to 3.22 basis points an order. Over the same time, the share of orders that still
  got the price they had seen fell from 41% to 4%.
- **Before costs 41.8% a year, after costs not one trade.** That is Bitcoin in 2026, for a rule that trades the gap between a [perpetual
  future](../papers/perpetual-arbitrage/README.md) and the coin itself. With the lower fees of resting orders it earned 27.4% a year on five coins in
  the sample, and 1.90% since. So a gain before costs proves nothing. Whatever the fees, there is a market in which a backtest without costs earns any
  sum you name and no one can earn anything after them ([`noise_alone`](../papers/perpetual-arbitrage/PerpetualArbitrageOutcome.lean)).
- **One good year proves nothing.** Buying [every crash](../papers/intraday-crash-reversal/README.md) made 0.91% a trade after costs in 2020 and lost
  money afterwards. [Pairs of coins](../papers/crypto-pairs-frequency/README.md) made 10.2% a month in 2018 and 4.4% in 2019, and since then we can't
  show any gain.

**Who pays**

- **Where a gain lasted, the losing side seems to have a reason to keep losing.** On that side are investors who [may not
  borrow](../papers/betting-against-beta/README.md), owners of overpriced shares that are [hard to sell short](../papers/publication-decay/README.md),
  and people who [sell their worst stocks before the new year](../papers/long-term-reversal/README.md). Prices don't show who trades, so our data
  can't prove these reasons. For the first and the last there is evidence in other papers. For the overpriced shares our numbers fit the explanation,
  no more.
- **Where a gain went away, we often can't find the loser any more.** The paper on [trend following](../papers/time-series-momentum/README.md) says
  that hedgers pay. In the 12 futures contracts that we could check this was never clear, and since 2010 we don't see anyone paying. If no one can
  name the loser, doubt that gain first.

**Still open**

- **The first place in the queue, without a fee.** It made [0.38 basis points a fill](../papers/imbalance-market-making/README.md) before fees, which
  may be chance (t = 1.44). Public data don't show where an order stands in the queue, so only a test with your own orders can decide it.
- **Momentum among coins.** The best single rule of [32](../papers/trading-strategies-151/README.md) doesn't stand out once all of them are counted.
  It needs a separate test on other data.
- **How long the saving from choosing the moment will last.** It [fell](../papers/execution-timing/README.md) by 17.7% of its average per year on the
  days of the study. On the reserved days it fell by 12.0% a year, which may be chance.
- **Old losers, held only in January.** The [rebound](../papers/long-term-reversal/README.md) is clear, but we don't know what it costs to trade it in
  the smallest companies.

## The theorems behind the lessons

A few lessons name their theorem. These are the others behind them, all checked by Lean 4. A proof shows what follows from its assumptions, and
whether a market is like that is a question for the data. *Exactly when* means if, and only if. The theorems of all studies are in
[PROOFS.md](PROOFS.md).

**Signals and speed**

- [`an_exact_law_can_forecast_nothing`](../papers/order-flow-imbalance/OrderFlowImbalanceOutcome.lean): if the next order flow is balanced on average
  and independent of the present one, no rule that trades on the present flow gains anything on average, even where the law of the same ten seconds is
  exact.
- [`share_needed`](../papers/predictable-horizon/PredictableHorizonOutcome.lean): a trader who sends market orders of the same size in a share q of
  all moments can gain only if the predicted share of the squared move, times the average squared move, exceeds q times the squared cost of a round
  trip. This holds for any shape of the forecast.
- [`pays_iff_forecast_beats_cost`](../papers/bitcoin-lead-lag/BitcoinLeadLagOutcome.lean): some rule on a forecast earns something after costs exactly
  when the forecast itself exceeds the cost at some moments. How good it is on average does not decide this.
- [`always_right_still_loses`](../papers/next-trade-sign/NextTradeSignOutcome.lean): if a miss brings no more than a hit, a trader who follows a
  forecast loses at least the cost less the move after a hit, however often they are right and for any distribution of the moves.
- [`growth_is_the_prize`](../papers/propagator-response/PropagatorResponseOutcome.lean): a trader who follows the direction of every order, starting
  just before the next trade, earns exactly the later growth of the price response, less the cost.
- [`speed_helps_only_below_a_fee`](../papers/mechanical-arbitrage/MechanicalArbitrageOutcome.lean): if no kind of gap gets better by waiting, some
  speed and some choice of gaps earn money exactly when some gaps leave more than four fees without delay. Below that no speed and no choice helps.
- [`backtest_too_good`](../papers/exploratory-latency/ExploratoryLatency.lean): if luck alone decides who comes first, the number of withdrawn quotes
  is always the same and a larger gain never brings fewer rivals, the filled orders earn on average at most what the backtest says, and less as soon
  as one larger gain brings more rivals.

**Resting orders**

- [`resting_pays_iff`](../papers/realized-spread-term/RealizedSpreadTermOutcome.lean): resting orders earn on average exactly when what they earn at
  the fill plus the rebate exceeds the average move against them, however the two are distributed.
- [`waiting_is_cheaper_iff`](../papers/realized-spread-term/RealizedSpreadTermOutcome.lean): for a client who has to trade and has no view on the next
  move, a limit order first is cheaper exactly when the loss per filled order plus the maker's fee is less than the half-spread plus the taker's fee.
  A later market order is assumed to cost the same as one now.
- [`the_hurdle_decides`](../papers/execution-timing/ExecutionTimingOutcome.lean): for any price, any rule and any alternative, acting on a forecast
  pays on average exactly when the predicted move exceeds what its user gives up. For a client who would send a market order later, that is only the
  additional cost of a thinner book.
- [`fills_decide`](../papers/imbalance-maker-taker/ImbalanceMakerTakerOutcome.lean): whatever decides who is filled, a maker earns exactly when the
  rebate is larger than the average loss after a fill, and what the missed orders were worth never reaches the maker.
- [`how_good_the_forecast_must_be`](../papers/negative-drift/NegativeDriftOutcome.lean): to stop losing by cancelling in time, the first order in the
  [queue](../papers/negative-drift/README.md) must avoid more than 56% of the losses from bad fills and the last more than 92%. This uses the averages
  that we measured, before fees, and it assumes that the other fills together do not lose and that those the maker keeps bring at most one price step
  each.
- [`one_place_decides`](../papers/imbalance-market-making/ImbalanceMarketMakingOutcome.lean): if the price moves further against an order the more of
  the queue has been used up, a single place in the queue separates gain from loss, and a wider spread, a lower fee or a rebate can only move that
  place back.
- [`two_lines`](../papers/spread-impact-volatility/SpreadImpactOutcome.lean): suppose that the spread is constant and that the price moves against a
  filled order by the paper's average move. Then fast market making earns only above the paper's break-even spread plus two maker's fees, while a
  client who has to trade, without a view on the next move, goes on waiting until the spread falls to half of that break-even spread less the gap
  between the taker's and the maker's fee.

**Rules, mixtures and luck**

- [`expected_profit`](../papers/momentum/Momentum.lean): in a market with one common factor, where no stock follows the factor or another stock with a
  delay, the expected profit of buying winners has exactly three sources: differences in expected returns, a factor that repeats itself, and company
  news that is absorbed slowly.
- [`pays_iff_crashes_are_rare`](../papers/momentum/MomentumOutcome.lean): for any distribution of returns, a strategy earns something on average
  exactly when the share of its crash months is below the average gain of the other months divided by the sum of that gain and the average loss of a
  crash month.
- [`slow_rules_trade_little`](../papers/industry-momentum/IndustryMomentumOutcome.lean): a rule that holds each
  [ranking](../papers/industry-momentum/README.md) for h months trades at most 4/h dollars a month per dollar on each side, plus what is needed to
  undo the price moves since the last trade, whatever it ranks.
- [`no_filter_helps`](../papers/intraday-crash-reversal/IntradayCrashOutcome.lean): if the same part of every fall is expected to come back and that
  part is not above zero, every choice of falls from what is known at the purchase loses as soon as trading costs anything. Waiting for larger falls
  does not leave more either, if they cost no less to trade.
- [`spread_is_not_a_profit`](../papers/short-term-reversal/ShortTermReversal.lean): if closing prices are true prices plus or minus half the spread,
  and true prices neither come back nor follow each other, a trader who pays the spread or a part of it gains nothing on average, however large the
  measured profit is.
- [`a_mix_gains_iff`](../papers/formulaic-alphas/FormulaicAlphasOutcome.lean): for any number of formulas, any correlation and any fixed weights that
  add up to one, a mix is expected to earn something exactly when what the average formula earns and what the weights know (how much more weight the
  better formulas get) add up to more than zero.
- [`luck_of_the_best`](../papers/trading-strategies-151/TradingStrategiesOutcome.lean): if n rules are worth nothing, the chance that at least one of
  them shows a p-value of a or less is at most n times a, however the rules move together.
- [`observations_needed`](../lean/Common.lean): if some years of data are expected to give an effect the t-value t, the same effect is expected to
  give z with (z/t)² times as many years, and not with fewer.

**Calendars and timing**

- [`empty_signal_loses`](../papers/moving-average-timing/MovingAverageTiming.lean): if stocks beat bills on average, by less than one standard
  deviation, a timing rule whose signal knows nothing looks calmer too, and has the lower Sharpe ratio. So calm alone is no proof of skill.
- [`tilt_helps_iff`](../papers/preholiday-returns/PreholidayReturnsOutcome.lean): if different days are not correlated and stocks earn more than bills
  over the year, an investor who stays in the market all year and adds some money on the chosen days improves the Sharpe ratio exactly when these days
  clear a lower bar than for leaving the market on the others, with their share of the risk in place of its square root.
- [`closing_prices_hide_the_spread`](../papers/preholiday-returns/PreholidayReturnsOutcome.lean): if shares close, on average, at least as near to the
  asking price before the holiday as the day before, a trader who buys at the asking price and sells at the bid gets less than the index shows, and
  the difference is at least the whole spread.

**Who pays**

- [`gain_is_paid_by_the_others`](../lean/Common.lean): if the investors together hold the market, what one of them earns above it is what the others
  earn below it.
- [`competition_leaves_the_cost`](../lean/Common.lean): the more traders compete for a gap, the closer it comes to what a trade costs them, and not to
  zero.
- [`bab_pays_iff_a_limit_binds`](../papers/betting-against-beta/BettingAgainstBeta.lean): in the paper's model, if the low beta is above zero and
  below the high one, the bet against beta never loses on average before costs, and it pays exactly when a borrowing limit keeps some investor from a
  better portfolio.

## The shelves

<!-- shelves: written by `python -m paperlab report`, do not edit -->
**39 strategies and laws**: works after costs 1, there before costs, no profit shown after them 7, cannot be told yet 12, loses after costs 16, laws and measurements 3.

**Counted together.** 36 of them were traded in a simulation and judged after costs. If none of these earned or lost anything, luck alone would still put 0.9 on the shelf of those that work. After a correction for 36 tests at once, 1 still earns something (Choosing the moment to trade) and 15 still lose (Slow Bitcoin markets; What a backtest without delay invents; Imbalance, taking or making; Market making with queue imbalance; Cross-impact; Buying an hour's crash; Market making; Mechanical arbitrage; Negative drift of limit orders; Side of the next trade; How far the book sees; Fading impact of trades; Term structure of realized spreads; Short-term reversal; Spread, impact and volatility).

| Kind of strategy | Studies | There later, before costs | Earns after costs | Loses after costs |
| --- | ---: | ---: | ---: | ---: |
| market making | 6 | 4 | 0 | 6 |
| market timing | 4 | 2 | 0 | 0 |
| momentum | 4 | 3 | 0 | 0 |
| reversal | 4 | 1 | 0 | 2 |
| arbitrage | 2 | 2 | 0 | 1 |
| lead and lag | 2 | 2 | 0 | 2 |
| many rules | 2 | 1 | 0 | 1 |
| price forecast | 2 | 2 | 0 | 2 |
| price impact | 2 | 1 | 0 | 2 |
| trend | 2 | 0 | 0 | 0 |
| carry | 1 | 0 | 0 | 0 |
| execution | 1 | 1 | 1 | 0 |
| low risk | 1 | 1 | 0 | 0 |
| pairs | 1 | 0 | 0 | 0 |
| portfolio rule | 1 | 0 | 0 | 0 |
| value | 1 | 0 | 0 | 0 |

*Counted only where the 95% interval of the study excludes zero.*

## Works after costs

The version that can be traded earned something after costs, after the sample.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Choosing the moment to trade](../papers/execution-timing/README.md) | execution | 1 minute | 33.3 (% of the spread) | 72.0 (15.1)\* | 0.31 (11.5)\* (basis points of the value traded) | −17.7 % per year | The owners of the last resting orders in a thin queue. Hit by the clock, they still have the half-spread ten seconds later; hit by the rule, they have lost most or all of it. | The forecast is far too small to pay for a trade. But this client trades and pays the fee in any case, so acting on it costs them no more than a somewhat thinner book. |

## There before costs, no profit shown after them

The effect is still visible in later data. What is left after costs is too small or too uncertain.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Perpetual against spot](../papers/perpetual-arbitrage/README.md) | arbitrage | hours to weeks | 3.79 (Sharpe ratio a year) | 2.30 (6.0)\* | 0.23 (1.0) (% per year) | 56% left | The buyers of perpetuals, who paid dearly for borrowed money in the boom of 2020 and 2021. Today they seldom pay more than the trade costs. | Gaps shrank while fees stayed the same, so the opportunities disappeared. Most of the income was gone by May 2021, before the paper appeared, and what came back in 2024 did not last. |
| [Pre-holiday returns](../papers/preholiday-returns/README.md) | market timing | 8 days a year | 0.34 (% per holiday) | 0.096 (2.7)\* | 0.030 (0.9) (% per holiday) | 28% left | People who sell one day too early, perhaps because they don't want to hold stocks while the exchange is closed. That is a guess, since prices don't show who trades. | These days now gain less than half of what they did and the rest of the year pays more, so a rule that owns stocks only on them gives up most of what stocks pay. Much of the fall came before the article was printed. |
| [32 rules from 151 Trading Strategies](../papers/trading-strategies-151/README.md) | many rules | a day to 12 weeks | – (Sharpe ratio a year) | 0.22 (2.1)\* | −19.8 (−1.5) (% per year) |  | Traders who sell short what has just risen probably pay the followers of momentum, but this is not proved. A rule that trades the whole capital every day pays for that in costs. | What the average rule earned was no more than its trades cost. Momentum trades little and kept most of its gain after costs, but most of that gain came in 2026. |
| [Turn of the month](../papers/turn-of-the-month/README.md) | market timing | 4 days a month | 0.41 (% per month) | 0.19 (2.2)\* | 0.14 (1.5) (% per month) | 46% left | Probably funds that must sell before the month ends to have cash for pensions and dividends, and through them their clients. This comes from another study, and it is disputed. | The four days earn less and the rest of the month earns more, above all the three days just before them. So a rule that leaves the market for the other days gives up half of the premium to avoid half of the swings. |
| [Bitcoin momentum](../papers/bitcoin-momentum/README.md) | momentum | a week | 0.19 (% next week per 1% this week) | 0.12 (2.2)\* | 3.72 (1.8) (% per week) | 61% left | Our guess is large, early holders, who sell into a rise to take their gain and miss what the next week adds. | The rise after a good week is smaller than it was and hangs on a few very good weeks. Once fees and spread are paid, it is too uncertain to call a profit. |
| [Betting against beta](../papers/betting-against-beta/README.md) | low risk | a month | 0.70 (% per month) | 0.50 (2.9)\* | 0.36 (1.3) (% per month) | 74% left | Investors who want more than the market return but can't or won't borrow. They hold high-beta stocks instead, which pay too little for their risk. | The gain is still there before costs, but it takes borrowed money and a lot of trading in small companies. In the paper's version that costs as much as it earns. |
| [Triple momentum](../papers/triple-momentum/README.md) | momentum | 1 to 3 months | 0.59 (% per month) | 0.52 (3.4)\* | −0.35 (−1.8) (% per month) | 90% left | Perhaps private investors in smaller companies who sell on good news and buy on bad news. This is a hypothesis from a study of brokerage accounts, and our data do not show it. | The mix stayed above zero mostly because past returns earned more, which may be chance, while earnings news earned less, perhaps because prices now take it in faster. With stocks weighted by company size, too little is left to pay for the trading. |

## Cannot be told yet

The later data are too few or too noisy, or there was no clear effect to follow.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Pairs of coins](../papers/crypto-pairs-frequency/README.md) | pairs | a day | 11.6 (% per month) | −1.32 (−1.3) | −2.45 (−1.7) (% per month) | gone by 2020 | Probably people who traded small coins in a hurry and paid the traders on the other side. That is a hypothesis, because the data don't show who they were. | The gain of a round trip fell from about 1.0% to 0.5%, while its assumed cost stayed at 0.6%. Most of the fall came before the article was printed. |
| [Pre-FOMC drift](../papers/pre-fomc-drift/README.md) | market timing | 1 day | 0.36 (% per meeting) | 0.13 (1.2) | 0.031 (0.3) | 36% left | Investors who sold before the announcement and bought back later, perhaps for fear of the news. Neither the authors nor our data can name them. | The meeting days paid less than before and all other days nearly three times as much, so the meetings no longer made up for staying out on the other days. Both changes may be partly chance. |
| [Residuals of common factors](../papers/pca-statistical-arbitrage/README.md) | reversal | about a week | 1.44 (Sharpe ratio a year) | −0.40 (−1.2) | −0.51 (−1.5) |  | The followers of the rule pay the exchange, the market makers and, through funding, the traders on the other side of the contracts. We found nobody who loses to the followers. | In the first five days after the signal, prices came back by less on average than a round trip costs. Applied six times a day, the rule gained no more and paid about five and a half times the costs. |
| [Currency carry](../papers/currency-carry/README.md) | carry | a month | 5.08 (% per year) | 0.34 (0.2) | 0.34 (0.2) | 7% left | Most likely borrowers who owe high-rate currencies and pay for foreign money, and perhaps savers who hold low-rate currencies as shelter from crises. | Since 2010 high-rate currencies have fallen by nearly as much as the extra interest they paid, so almost nothing was left. Eleven years can't tell us whether that lasts. |
| [Forecasting the stock market](../papers/equity-premium-prediction/README.md) | market timing | a month | 0.23 (points per year) | 0.31 (1.9) | −0.059 (−0.7) (% per month) | no, the predictors still miss | Investors who leave stocks because a model calls them expensive. They miss a reward for risk that goes to those who stay, though the loss is not clear once their own lower risk is counted. | The predictors were never clearly better than the past average, and investors who left stocks because of them missed part of the reward for risk. |
| [Industry momentum](../papers/industry-momentum/README.md) | momentum | 6 months | 0.43 (% per month) | 0.37 (2.3)\* | 0.17 (1.1) | 121% left | Perhaps investors who are slow to take in news about an industry, and others who arrive late, when it is already popular. That is a guess, and our numbers show no clear loser. | The six-month rule gained little in every period, and after costs 30 years of data can't tell that little from luck. The one-month rule gains no more and trades almost six times as much. |
| [Long-term reversal](../papers/long-term-reversal/README.md) | reversal | a month (in the paper 3 years) | 0.68 (% per month) | 0.36 (1.1) | −0.23 (−0.7) (% per month) | 27% left | Most likely investors who sell a losing stock just before the new year, many of them to save tax, and so miss the January that follows. | Losers rebound by about 5% in January, most of all in the smallest companies, but fall behind from October to December. Weighted by size, January doesn't pay for the other months and the trades. |
| [Momentum](../papers/momentum/README.md) | momentum | a month (in the paper 3 months) | 1.31 (% per month) | 0.70 (1.9) | 0.19 (0.6) (% per month) | 53% left | Other papers point to investors who sell winners early and hang on to past losers, most likely because they do not want to admit a loss. In crashes such as that of 2009, the followers of the rule pay. | Winners are ahead by about half as much as before, which isn't clearly more than nothing. With stocks weighted by company size, trading takes most of what is left. |
| [Moving-average timing](../papers/moving-average-timing/README.md) | trend | a month | 0.14 (Sharpe ratio a year) | 0.057 (0.2) | 0.050 (0.2) | the calm is still there, a gain is not shown | We see no loser, because no gain is shown. Followers of the rule miss what the wild months earn, and investors who keep their stocks receive it. | Stocks are still twice as volatile while the rule is out, but since 2006 those months have earned 0.99% a month above bills, so leaving them gained little. There are only 48 of them, so this may be chance. |
| [Equal weights against optimised ones](../papers/naive-diversification/README.md) | portfolio rule | a month | 0.053 (monthly Sharpe ratio) | 0.026 (0.4) | −0.0017 (−0.1) (monthly Sharpe ratio) | 49% left | Probably investors who trust their own estimates and trade too much. Their costs go to brokers and dealers, and the paper names nobody on the other side. | The paper blames errors in the estimated averages for the poor optimised portfolios. It also divides their weights by a net sum that can be almost zero, so a few single months weigh heavily in a lead that was never clear of luck. |
| [Trend following](../papers/time-series-momentum/README.md) | trend | a month | 1.58 (% per month) | 0.29 (1.1) | 0.19 (0.8) (% per month) | 23% left | The paper names firms that use futures to get rid of a risk. In the 12 contracts that we could test this was never clear, and since 2010 we see no one paying. | The gain fell even without counting costs, most likely around 2009 and so before the article was printed. Other studies find that prices moved less and turned more often, but the cause is not proved. |
| [Value and size](../papers/value-and-size/README.md) | value | a year | 0.40 (% per month) | 0.23 (1.0) | 0.18 (0.8) | 62% left | In the sample most likely buyers of popular growth stocks, fund managers among them. From 2007 to 2020 it was the investors who bet on cheap companies. | The premium swings so much that 35 years of data can't settle it. Most of the loss from 2007 to 2020 came from growth stocks becoming more expensive. |

## Loses after costs

The version that can be traded lost money after costs: the whole 95% interval of its later result is below zero.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Slow Bitcoin markets](../papers/bitcoin-lead-lag/README.md) | lead and lag | 0.5 seconds | 28.9 (R² in %) | 4.25 (6.1)\* | −11.0 (−42.7)\* (basis points per round trip) | −10.8 % of its average | Owners of resting orders lose a little on average, whether or not a forecast warned of the order that hit them. A trader who follows the forecast pays for the book and two fees, and the exchange earns. | The forecast is real, but the usual move is only about a twentieth of what a round trip costs. |
| [What a backtest without delay invents](../papers/exploratory-latency/README.md) | lead and lag | 2 seconds | 2.09 (basis points per order) | 2.35 (17.4)\* | −11.5 (−62.6)\* (basis points per round trip) | on paper it grew; the round trip before fees went from 1.25 to −0.38, which cannot be told from zero | The slow follower, who is filled mostly when the price isn't going their way, and pays for the way through the book and two fees. Where a faster trader wins, the owner of the old quote pays. | The price moves before an order arrives, above all when the signal is right. More and faster rivals would explain this, but our data don't show who they are. |
| [Imbalance, taking or making](../papers/imbalance-maker-taker/README.md) | market making | seconds | 1.96 (basis points lost per round trip) | 1.93 (42.0)\* | −22.6 (−11.5)\* (basis points per round trip) | 101% left | By our estimate of the queues, the owners of resting orders behind the first place, because after a fill the price is 0.87 basis points against them. The taker gains this and pays more than that to the exchange. | A resting order is filled mostly when the price turns against it, which costs more than the rebate. The taker does gain from the signal, but less than half of the lowest public fees. |
| [Mechanical arbitrage](../papers/mechanical-arbitrage/README.md) | arbitrage | seconds | 0.74 (basis points per gap) | 0.73 (22.0)\* | −22.2 (−146.5)\* (basis points per round trip) | −10.4 % per year | Makers in one of the two contracts, who lose more when their resting order is hit on the side of an open gap, and traders who go after the gaps at public fees. | The gaps are real and close within seconds, but the average one is worth less than a basis point. It takes four market orders to collect it, and even their lowest public fees cost about ten times that. |
| [Negative drift of limit orders](../papers/negative-drift/README.md) | market making | 1 second after the fill | 0.45 (price steps) | 1.42 (14.4)\* | −4.07 (−29.4)\* (basis points per fill) | no: the last in the queue lost 1.6 to 2.4 basis points per fill in every half-year, and the growth in price steps (13% a year) probably comes from finer steps | The owners of resting orders, most of all at the end of the queue. The trader in a hurry gains from the move and hands the gain to the exchange as a fee. | Between 70% and 92% of the fills come at the moment of a move against the order, and even the others are followed by such a move. So the half-spread is lost before any fee. |
| [Side of the next trade](../papers/next-trade-sign/README.md) | price forecast | 10 seconds | 3.00 (percentage points) | 1.85 (12.0)\* | −21.7 (−12.0)\* (basis points per round trip) | −0.36 % of the average | Makers whose quote stands in front of an order that the model expected, because the price then moves further against them than after an unexpected one. The taker doesn't keep this money: the exchange charges more than the taker gains. | Even when the model is more than 90% sure, the price goes only 2.6 basis points its way on average, and 2.8 after a hit. A round trip costs 22.5, so no share of hits is enough. |
| [How far the book sees](../papers/predictable-horizon/README.md) | price forecast | 10 seconds | 3.89 (average price changes) | 28.5 (7.3)\* | −21.8 (−12.3)\* (basis points per round trip) | the next second: not shown (−4.2% a year, t = −0.7); ten seconds: from above 6.3% in 2023 to 3.4% or less since (a description, not tested) | The owner of a resting order on the wrong side of the forecast, who loses 1.12 basis points more per fill than on the right side if the order is first in the queue. Further back both sides lose, and the gap of about 0.2 may be chance. | The book does help to predict the next seconds, but the strongest forecasts bring about 1 basis point and a round trip costs more than 20. Even in Bitcoin, the cheapest contract, two fees are more than ten times the move. |
| [Fading impact of trades](../papers/propagator-response/README.md) | price impact | 10 seconds | 96.0 (% of the response with permanent impact) | 78.9 (41.0)\* | −16.3 (−18.4)\* (basis points per round trip) | 17.9 % of the average | The passive side. 100 trades later the price has run further against a resting order than its half-spread, most of all after orders that could be predicted. | Impact fades almost as fast as it must to cancel the persistence of the orders, so following the expected side makes 0.48 basis points, while the spread alone costs 1.30. |
| [Term structure of realized spreads](../papers/realized-spread-term/README.md) | market making | 1 second | 1.46 (basis points of the dollars traded) | −0.63 (−16.1)\* | −14.4 (−16.1)\* (basis points per fill) | no clear change: a loss of 0.5 to 0.8 in every half-year | The owners of resting orders. Within a second the price moves further against them than they earned at the fill, and what the takers gain from it goes to the exchange as fees. | In the most traded contracts the spread is one tiny price step, and the price moved half as much again as the passive side earned at the fill. Only a rebate above 0.63 basis points would have covered the loss. |
| [Spread, impact and volatility](../papers/spread-impact-volatility/README.md) | market making | one trade to 10 seconds | 108 (% of the break-even spread) | 26.4 (−24.3)\* | −14.7 (−16.4)\* (basis points per fill) | −14.2 % of the average | The owners of orders at the best price, who lose 1.76 basis points a fill before fees. They may be traders who have to trade anyway, and for them a market order costs more. | Large orders use up the best price and walk on to worse ones, so in seven of eight contracts a fill at the best price loses more than half a spread. Waiting may still be cheaper for a trader who has to trade, because the fee of a market order is 3.5 basis points higher. |
| [Market making with queue imbalance](../papers/imbalance-market-making/README.md) | market making | up to 30 minutes | 13.0 (Sharpe ratio a year) | 15.1 (8.6)\* | −4.14 (−23.3)\* (basis points per fill) | not shown: -19% of its average per year (t = -1.9) | The owners of resting orders, above all when their own queue has become the short one. A newcomer who follows the rule is one of them. | The imbalance does tell where the price goes. But an order at the back of the queue is filled mostly when the price is about to move past it, on average by almost twice the half-spread that the order earned. |
| [Cross-impact](../papers/integrated-cross-ofi/README.md) | price impact | 1 minute | 27.0 (points of R²) | −4.05 (−4.5)\* | −22.0 (−11.9)\* (basis points per round trip) | −3.93 % per year | A trader who acts on the forecast pays the makers and the exchange. We see no sign of makers who lose because they notice the flow of other assets late. | The paper estimated its two forecasts by different methods. With one method for both, the flow of other contracts adds nothing, so there is no move that could pay the costs. |
| [Market making](../papers/market-making/README.md) | market making | 3 minutes | 48.0 (% of the risk of symmetric quotes) | 56.5 (31.5)\* | −1,350 (−11.1)\* (half-spreads per session) | the cut in risk held, the profit became a loss | On Binance the slow dealer pays, whose quotes are mostly filled while the price is running through them. In the model it is the traders in a hurry. | Leaning against the inventory cuts the risk as promised. But after a fill the real price keeps moving against the quote, by more than the half-spread that the quote earned. |
| [Buying an hour's crash](../papers/intraday-crash-reversal/README.md) | reversal | 1 hour | 1.93 (% per trade) | −0.13 (−1.7) | −0.38 (−5.1)\* (% per trade) | no rebound since 2022 | The buyer who comes right after the crash gets no rebound and pays the fees and the spread. That they also lose to the sellers is not shown. | On average none of the fall came back, so there was nothing to pay for the two trades. In the most traded contracts the price did rise, but we can't show a profit after costs there. |
| [100 of the 101 formulas](../papers/formulaic-alphas/README.md) | many rules | a day | 2.27 (Sharpe ratio a year) | −0.0026 (0.0) | −26.2 (−2.4)\* (% per year) | nothing was there to fade | The followers of the formulas pay the exchange and the market makers. We saw nobody who pays the followers. | The average formula had no gain before costs, and mixing spreads the risk but can't add a gain that isn't there. Trading nearly the whole capital every day turned this into a large loss. |
| [Short-term reversal](../papers/short-term-reversal/README.md) | reversal | a month | 1.99 (% per month) | 0.70 (2.6)\* | −2.01 (−6.6)\* (% per month) | 30% left | Probably hurried sellers of falling stocks, whose loss no longer shows, and investors who own or buy stocks that have just risen, whose loss still does. | The rest of the rebound sits in the smallest companies and mostly on the first day, where part of it may be the bounce between bid and ask. Costs are larger than the gain. |

## Laws and measurements

Not a strategy by itself: facts that strategies build on, such as volatility, impact and spread.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Order flow imbalance](../papers/order-flow-imbalance/README.md) | price impact | 10 seconds | 65.0 (R² in %) | 67.7 (68.1)\* |  | not shown: 57% to 68% in the half-years on Bybit, lowest in 2026 | The owners of resting orders. Within ten seconds of the fill the price moves further against them than the half-spread that they earned. | The law probably comes from how an order book works, so nobody can trade it away. But it explains the present, and the little that it says about the future is worth far less than the fees. |
| [Volatility from three averages (HAR)](../papers/har-volatility/README.md) | volatility forecast | a day | 69.6 (% of the variation explained) | 72.7 (14.9)\* |  | 107% left | No one: the model forecasts the size of a move and not its direction, and we tested no trade. | Volatility comes in long waves, so its own past forecasts it, and this has not changed over the years. But yesterday alone does most of the work. |
| [Decay of published stock signals](../papers/publication-decay/README.md) | stock signals | months | 57.9 (% of its in-sample return) | 59.2 (4.0)\* |  | the fall itself: 59% less than in the sample | Mostly people who hold overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side. | In the paper the signals earned about four tenths of their in-sample return after publication, and since 2014 they have done so again. The paper puts at most 26 points of the fall down to luck and the rest to investors who read it. |
<!-- /shelves -->

## How to read it

- **Before costs is not a profit.** Many effects are real and still pay nothing: competition closes a gap down to the cost of the fastest and
  cheapest trader, not to zero. [`Common.lean`](../lean/Common.lean) proves this for traders who compete for one gap.
- **Fades** is the share of the effect that is left after the paper's sample or, where the paper's own data are not public, the change per year
  in our data.
- **Many tests, some luck.** With many strategies on the shelf a few look good by chance. The shelves judge each strategy alone; *counted together*
  asks which of them would still stand if all of them had been tried by one person (Holm's correction, 5% for the whole library).
- Fees are those of a regular client. A fund or a market maker pays less and can keep gains that others cannot.
