# The proofs

Each study has two proofs, written by AI agents and checked by the program Lean. The first is the argument of the paper: why the strategy should work,
and under which assumptions. The second is about the outcome: the condition that decides between gain and loss, and on which side of it the market
was.

Lean checks that a statement follows from its assumptions. Whether it says something useful is for the reader to judge. A proof doesn't show that its
assumptions hold in the market, only what follows if they do.

No proof here uses `sorry`, a gap that Lean lets pass, or an axiom beyond Lean's three standard ones. `python -m paperlab proofs` also compares the
measured numbers in a proof with the results of the study. Whether they were measured well is a question for the reports.

## Facts that several studies use

These are proved in [`Common.lean`](../lean/Common.lean):

- If you beat the market, the other holders pay for it, to the cent (`gain_is_paid_by_the_others`).
- If only estimates above a bar are published, the true effects behind them are on average no larger than the estimates. So later data that show less are
  no sign of a change (`published_estimates_overstate`).
- If orders are filled less often just before a good move, the filled ones earn on average no more than all orders do. So a test that fills every order
  is too good, if anything (`filled_orders_earn_less`).
- Traders who compete for a gap close it down to their cost and no further (`competition_leaves_the_cost`).
- If some years of data are expected to give an effect the t-value *t*, the same effect gives *z* with (*z*/*t*)² times as many years and not with
  fewer (`observations_needed`).
- If the good stretches of a trade together do not reach the cost of a round trip, there is no moment to close it at a profit (`no_exit_pays`).
- A signal that fades exponentially pays exactly those traders whose delay is shorter than its life times the logarithm of its worth over the cost
  (`fast_enough_iff`). If it is worth no more than the cost, no speed helps (`speed_does_not_help`).

<!-- proofs: written by `python -m paperlab report`, do not edit -->
**272 theorems** about 39 papers.

## Betting against beta

**The argument of the paper**, [`BettingAgainstBeta.lean`](../papers/betting-against-beta/BettingAgainstBeta.lean), in the words of [the report](../papers/betting-against-beta/README.md#what-lean-proves):

- In the paper's model expected returns rise with beta, and they rise more slowly than the CAPM says exactly when a borrowing limit keeps some investor from a portfolio they would prefer. (`security_market_line`)
- If the low beta is above zero and below the high one, the bet against beta never loses on average before costs, and it pays exactly when such a limit binds. (`bab_pays_iff_a_limit_binds`)
- Over all investors alphas add up to zero: if betas differ, those whose limit binds more than average pay those whose limit binds less. (`who_pays`)

**What decided the outcome**, [`BettingAgainstBetaOutcome.lean`](../papers/betting-against-beta/BettingAgainstBetaOutcome.lean), in the words of [the report](../papers/betting-against-beta/README.md#what-lean-proves):

- In the paper's model calm stocks are expected to earn less, dollar for dollar, than wild ones even before costs: with equal sums on both sides the bet loses. (`without_borrowing_it_loses`)
- With betas above zero, the bet pays after costs exactly when the borrowing limits are worth more than the interest gap plus a multiple of the cost per dollar held: the sum of the two betas divided by their difference. If trading costs anything and the limits are worth no more than the gap plus the cost of one dollar held, the bet loses however far apart the betas are. (`the_hurdle`)
- With the paper's positions, its interest gap of 0.587% a year on the borrowed money and the later gain, the bet breaks even at a cost of 0.22% a month per dollar held, bought or sold: above the cost of 2008 to 2017 and below that of 1968 to 2017. (`the_cost_decides`)
- What is left at the lower cost is expected to stand out from luck only after more than 40 years. (`forty_years`)

## Slow Bitcoin markets

**The argument of the paper**, [`BitcoinLeadLag.lean`](../papers/bitcoin-lead-lag/BitcoinLeadLag.lean), in the words of [the report](../papers/bitcoin-lead-lag/README.md#what-lean-proves):

- Suppose that a slow market follows a leading one only when they are further apart than a trade costs, and that it is behind now. If the leader can move far enough to pull it along, its price is expected to move towards the leader next. The leader itself is as likely to rise as to fall and cannot be forecast. (`slow_price_can_be_forecast`)
- In such a market no strategy that knows nothing about the leader's next move and closes its positions at the end has a positive expected profit after costs, however well the slow price can be forecast. (`lag_pays_nobody`)
- Trades can pay only if the best forecast from what the trader knows has, for the move until they are closed, an R² larger than the share of the moments in which one trades, times the square of the ratio of the cost to the usual size of that move. (`pays_only_if`)

**What decided the outcome**, [`BitcoinLeadLagOutcome.lean`](../papers/bitcoin-lead-lag/BitcoinLeadLagOutcome.lean), in the words of [the report](../papers/bitcoin-lead-lag/README.md#what-lean-proves):

- The best rule trades only while the forecast of the move is larger than the cost of a round trip, and it earns the average of what is left above that cost. (`best_rule_earns`)
- So some rule on a forecast earns something after costs exactly when the forecast itself is larger than the cost at some moments; its average quality does not decide this. (`pays_iff_forecast_beats_cost`)
- Before costs a forecast is worth at most the average size of the move that it forecasts, and at most the square root of the best R² that can be reached with the same information, times the usual size of that move. (`worth_at_most`)
- If the moves of different steps are unrelated and have the same mean square, a rule can pay only if the share of moments in which it trades, times the squared cost, is below the R² of the best forecast times the holding time times this mean square. (`can_pay_only_if`)
- With the measured moves and costs, and if the moves of different half seconds are unrelated, no rule earns on any of the nine contracts, even with a perfect forecast, unless its fixed holding time is longer than 150 half seconds times the share of moments in which it trades. (`no_contract_pays`)
- Suppose that no forecast has a higher R² than the one measured on the inverse contract, and that the moves of different half seconds are unrelated. At the measured cost, trades of half a second can then pay only if they are made in fewer than one of 10,000 moments, and a rule that trades in a tenth of all moments must hold for over 1,000 half seconds with the same R². If this rule holds for only half a second, a round trip must cost less than 0.39 basis points. (`what_the_main_contract_needs`)

## Bitcoin momentum

**The argument of the paper**, [`BitcoinMomentum.lean`](../papers/bitcoin-momentum/BitcoinMomentum.lean), in the words of [the report](../papers/bitcoin-momentum/README.md#what-lean-proves):

- The regression slope is the profit of holding more Bitcoin after better weeks, in units of the variance, whatever is held to begin with. (`slope_is_timing_profit`)
- Suppose that the expected return is a straight line in this week's return. Take two groups of weeks that can be recognised when the week ends, for example the best and the worst. The average returns of the weeks that follow them differ by the slope times the difference between the average returns of the two groups. (`groups_show_the_slope`)
- Timing profits, in shares of all coins, add up to zero; if the expected return rises in a straight line with this week's return, whoever tends to hold less after better weeks loses and whoever tends to hold more gains. (`who_pays`)

**What decided the outcome**, [`BitcoinMomentumOutcome.lean`](../papers/bitcoin-momentum/BitcoinMomentumOutcome.lean), in the words of [the report](../papers/bitcoin-momentum/README.md#what-lean-proves):

- If the slope is positive, the timing of the rule earns more than its costs exactly when the weekly swing (the standard deviation of a week's return) exceeds the fee times the churn, divided by the slope. Churn is the average size of the change from one weekly return to the next, in units of the swing. (`pays_iff_prices_swing_enough`)
- If all returns shrink by the same factor and nothing else changes, the slope stays, the gain of the rule shrinks with the square of the factor and its trades only with the factor, so with the same fee there is a swing below which it no longer pays. (`calmer_prices_pay_less`)
- By the measured averages the rule can now bear only a quarter of the fee that it could bear before; the later swings alone would have left half of it, the later slope alone 61%, the later churn alone 83%. (`calmer_prices_did_more`)
- By the measured averages the rule pays its fee since 2018 and would need only 39% of the actual swing; but if its profit and noise stay as they are, a t-value of 2 takes more than 976 weeks, and we have 447. (`pays_on_average_not_surely`)

## Pairs of coins

**The argument of the paper**, [`CryptoPairs.lean`](../papers/crypto-pairs-frequency/CryptoPairs.lean), in the words of [the report](../papers/crypto-pairs-frequency/README.md#what-lean-proves):

- When a pair comes together, the profit before costs is the gap, turned into returns with the standard deviation of the coin that ran ahead, less what this coin was expected to gain on the other, plus a bet on the direction of the coin that fell behind. This bet vanishes, whatever that coin does, only if both coins have the same standard deviation. (`profit_when_they_meet`)
- Before costs, a pair that comes together is sure to gain, whatever the two prices do, exactly when two conditions hold: both coins have the same standard deviation, and the gap in returns exceeds the difference of their old trends. (`sure_iff_equally_restless`)
- Suppose that parts of the gap, open on average at the signal, are expected to shrink by a fixed share from one look at the prices to the next, and that the rest is a fair game. Then some holding time fixed in advance pays on average exactly when the closing parts still open when the trader arrives exceed the cost, and so only up to one last delay. (`only_the_early_are_paid`)

**What decided the outcome**, [`CryptoPairsOutcome.lean`](../papers/crypto-pairs-frequency/CryptoPairsOutcome.lean), in the words of [the report](../papers/crypto-pairs-frequency/README.md#what-lean-proves):

- The rule pays exactly when the average round trip gains more than its four trades cost, however many round trips there are. (`pays_iff_one_trip_pays`)
- More round trips raise the profit exactly when the added ones gain more than they cost. (`more_trips_help_iff_they_pay`)
- If each round trip cost 0.6%, the measured profits mean that a round trip gained 0.99% on average in the sample and 0.53% later; on the futures the round trips gained less than half of what they cost. (`one_trip_stopped_paying`)
- If waiting longer never helps, the measured averages say that every wait up to an hour paid in the sample and that later no wait of five minutes or more did. (`the_last_delay_shrank`)

## Currency carry

**The argument of the paper**, [`CurrencyCarry.lean`](../papers/currency-carry/CurrencyCarry.lean), in the words of [the report](../papers/currency-carry/README.md#what-lean-proves):

- In the paper's model, lending in some currencies and borrowing in others earns a premium for the world shock only: the investor's exposure to it, times how much more exposed the countries are whose currencies are borrowed. (`carry_premium`)
- If volatility lowers interest rates, a country whose loading on world risk (its lasting sensitivity to it) and whose present volatility are both at least those of another has no higher rate, and its currency no higher premium. (`lower_rate_lower_premium`)
- What surprises the carry trader is the world shock, plus a remainder of the countries' own shocks whose variance is at most a bound that shrinks as both groups grow. (`carry_is_world_shock`)

**What decided the outcome**, [`CurrencyCarryOutcome.lean`](../papers/currency-carry/CurrencyCarryOutcome.lean), in the words of [the report](../papers/currency-carry/README.md#what-lean-proves):

- In the paper's model, between two equally volatile countries, the part of the interest gap that the trader keeps on average is the trader's own exposure to the world shock divided by the middle of the exposures of the two countries. The trade pays on average exactly when this part exceeds the cost as a part of the gap. (`pays_iff_exposed_enough`)
- If the variances of all shocks in the model fall by the same factor, the interest gap and the expected return fall by that factor too, and the part kept stays the same. (`calm_leaves_the_part_kept`)
- From publication to April 2020 the trader kept 37% of the gap instead of 75%, and costs took 22%; if the averages of the sample were what one could expect and the gap had shrunk by such a calm alone, 5.1% a year before costs could still have been expected, not the 2.5% that was earned. (`less_was_kept`)
- If nothing had changed, two independent estimates of the part kept, with our standard errors, would on average be further apart (in squared distance) than ours are (71% and 30%, in logs), so luck is enough to explain the fall. (`luck_is_enough`)

## Forecasting the stock market

**The argument of the paper**, [`EquityPremium.lean`](../papers/equity-premium-prediction/EquityPremium.lean), in the words of [the report](../papers/equity-premium-prediction/README.md#what-lean-proves):

- With a stable relation, the expected gain of the regression over the past average is a product: the squared signal times the difference between the squared slope and the sampling variance of the fitted slope. (`expected_gain`)
- A regression that is expected to win early and to lose later has changed by then: with a stable relation, more years never turn an expected winner into an expected loser. (`late_failure_means_change`)
- All these assumptions can hold together, for every line, every path of the predictor and every pattern of changes. (`assumptions_are_possible`)

**What decided the outcome**, [`EquityPremiumOutcome.lean`](../papers/equity-premium-prediction/EquityPremiumOutcome.lean), in the words of [the report](../papers/equity-premium-prediction/README.md#what-lean-proves):

- A timer earns more than an investor who always holds the same share of stocks exactly when the timer's skill, the covariance of the share held with the return that follows, exceeds the reward for the stocks that were not held. (`timing_pays_iff`)
- Since 2006 the timer who follows the dividend-price ratio has fallen short by half a percent a month, and the lower risk made up for little more than half of that. (`lower_risk_did_not_make_it_good`)

## Choosing the moment to trade

**The argument of the paper**, [`ExecutionTiming.lean`](../papers/execution-timing/ExecutionTiming.lean), in the words of [the report](../papers/execution-timing/README.md#what-lean-proves):

- For any price and any rule, what a seller saves on average, compared with selling at the last moment and before the cost of the book, is the fall of the price that was foreseen after the order arrived. A delay costs the fall that was foreseen between the decision and the arrival, and without a forecast no rule saves anything. (`saving_is_the_forecast`)
- If the imbalance alone tells its own future and the price plus a multiple of the imbalance is a fair game, the authors' rule saves at least as much on average as any other rule with the same delay, even one that remembers the whole past, and a longer delay never saves more. (`the_rule_is_best`)
- A client who has to sell gains exactly when the foreseen fall exceeds what the book takes in addition at that moment, compared with the end, whatever the fee; a trader who need not trade needs a fall above both costs of the book and both fees; the owner of the order that is hit loses when the fall exceeds what the book paid them. (`who_can_use_the_forecast`)

**What decided the outcome**, [`ExecutionTimingOutcome.lean`](../papers/execution-timing/ExecutionTimingOutcome.lean), in the words of [the report](../papers/execution-timing/README.md#what-lean-proves):

- For any price, any rule and any alternative, acting on a forecast pays on average exactly when the foreseen fall exceeds what its user gives up. For a client who would send a market order later, that is only the additional cost of the book; for a trader who need not trade, it is both costs of the book and both fees. (`the_hurdle_decides`)
- If a round trip costs something, the client with market orders gains at least as much from the rule as a trader who need not trade. If the fills given up were on average worth at least a market order at the end, this client also gains at least as much as one who waits with a limit order; for this comparison the rule is used only while the limit order is open. (`the_client_gains_first`)
- What the rule adds to waiting is what it adds without fees, less the taker's fee above the maker's times the share of fills given up; so if it adds nothing before fees, it does not help under any fee table in which market orders cost at least as much as filled limit orders. (`waiting_gives_up`)
- In our numbers the deeper book takes back two thirds of what the client with market orders saves; the waiting client would gain only if a filled limit order paid at least 1.66 basis points more in fees than a market order; and for a trader who need not trade, the book alone takes more than seven times the gain. (`what_we_measured`)
- If a last test on new days confirms each worthless candidate with a chance of at most alpha, and the new days are independent of the old ones, the chance that a worthless candidate is chosen and confirmed is at most alpha times the chance that a worthless one is chosen, whatever the search was and however many candidates it had. If being chosen on the old days raises the chance that a worthless candidate is confirmed on the new ones by at most some amount, that amount is added to alpha. (`one_last_test`)
- If the new days are independent of the old ones, the new average of the chosen candidate is on average its true value, however it was chosen. (`the_new_average_is_honest`)
- If each of n worthless candidates looks good on the old days with a chance of alpha, independently of the others, at least one looks good with the chance 1 - (1 - alpha)^n: more than 99% for a hundred candidates and 5%. (`the_search_finds_luck`)

## What a backtest without delay invents

**The argument of the paper**, [`ExploratoryLatency.lean`](../papers/exploratory-latency/ExploratoryLatency.lean), in the words of [the report](../papers/exploratory-latency/README.md#what-lean-proves):

- If the messages for a quote are handled in random order and at least one of them withdraws it, the chance that our order is filled is the paper's formula, and every further rival lowers it. (`lottery`)
- If luck alone decides who comes first, the number of withdrawals is always the same and a larger gain never brings fewer rivals, the orders that are filled earn on average at most what the backtest says, and less as soon as one larger gain brings more rivals. (`backtest_too_good`)
- The strategy earns money exactly when its paper gain exceeds the cost of a trade plus what the backtest invents; under the same assumptions, a paper gain that does not exceed the cost never makes money. (`pays_iff`)

**What decided the outcome**, [`ExploratoryLatencyOutcome.lean`](../papers/exploratory-latency/ExploratoryLatencyOutcome.lean), in the words of [the report](../papers/exploratory-latency/README.md#what-lean-proves):

- Whoever loses money today and becomes faster, winning good and bad races alike, can earn money exactly when the gain of the naive backtest exceeds the cost of a trade. Then they must win a larger share of the lost races than today's loss divided by the sum of this loss and the profit on paper. (`pays_iff_enough_races_won`)
- If the missed orders with the larger gains are never the easier ones to get, whoever loses money today earns nothing if they win only this share of the lost races or a smaller one, and nothing at any share if the gain of the backtest does not exceed the cost. (`hard_races_need_no_less`)
- From the paper's week to late 2026 the gain of the backtest more than doubled, while what the filled orders earned, per order sent, fell to less than a tenth of its first value. (`the_backtest_grew_and_the_money_did_not`)
- Take the averages of late 2026, the best half-year on paper. An order that costs at least twice 1.8 basis points, the lowest public fee until December 2026, leaves no profit at any speed, unless the best races are the easier ones. If good and bad races are won alike, it is enough to win about 4% of the races that we lost when an order costs this fee once, and about 32% when it costs twice the fee of 1.5 basis points that holds from 7 December 2026, both before any spread. (`races_needed_at_the_public_fee`)

## 100 of the 101 formulas

**The argument of the paper**, [`FormulaicAlphas.lean`](../papers/formulaic-alphas/FormulaicAlphas.lean), in the words of [the report](../papers/formulaic-alphas/README.md#what-lean-proves):

- Take n formulas that are alike and have the same correlation ρ, not below zero, with each other. Mixed in equal parts, they have the Sharpe ratio of one of them times the square root of n / (1 + (n − 1) ρ). (`sharpe_of_mix`)
- However many such formulas are added, if they do not lose and ρ is above zero, their mix never exceeds the Sharpe ratio of one formula divided by the square root of the correlation. (`correlation_sets_the_ceiling`)
- Because purchases of one formula are set off against sales of another, the mix pays after costs whenever its formulas pay on average, even when it is scaled up to use the whole capital. (`the_mix_pays_first`)

**What decided the outcome**, [`FormulaicAlphasOutcome.lean`](../papers/formulaic-alphas/FormulaicAlphasOutcome.lean), in the words of [the report](../papers/formulaic-alphas/README.md#what-lean-proves):

- However many formulas are mixed, with any fixed weights that add up to one and any correlation, the mix is expected to earn something exactly when the average formula and what the weights know (how much more weight the better formulas get) add up to more than zero. (`a_mix_gains_iff`)
- This stays true when the weights are chosen anew again and again: the mix earns what the average formula earns plus what the weights know. (`gain_of_changing_weights`)
- Mixing formulas that are alike keeps the sign of their ratio of gain to risk: it multiplies a gain and turns nothing into nothing. (`mixing_keeps_the_sign`)
- If the formulas earn nothing on average before costs, setting off purchases against sales cannot save their mix in equal parts: it loses as soon as it trades. (`netting_cannot_save_it`)
- With the measured averages, even if the formulas were alike and better than measured by twice the standard error, they would have, together, too little gain per unit of risk to pay the costs of our mix. (`not_even_with_luck`)

## Volatility from three averages (HAR)

**The argument of the paper**, [`Har.lean`](../papers/har-volatility/Har.lean), in the words of [the report](../papers/har-volatility/README.md#what-lean-proves):

- Suppose that traders with a daily, a weekly and a monthly horizon each react in proportion to the past volatility over their own horizon and, except for the monthly ones, to what they expect of the next longer one. If news and errors cannot be foreseen, the best forecast of tomorrow's volatility is then a constant plus three weights on its averages over the last day, week and month. (`cascade_is_a_regression`)
- Suppose that no weight is negative and that their sum s is below one. If volatility was above its mean on each of 22 days, the forecast for k days ahead keeps at least the share s^k of the smallest of these distances from the mean and at most s^(k/22), exponent rounded up, of the largest. (`memory_between_two_bounds`)
- Under the same condition on the weights the forecast returns to the mean, and its distances from the mean on all later days add up to a finite number, which the last 22 days and the weights determine: the model only looks like long memory. (`memory_is_finite`)

**What decided the outcome**, [`HarOutcome.lean`](../papers/har-volatility/HarOutcome.lean), in the words of [the report](../papers/har-volatility/README.md#what-lean-proves):

- If no weight is negative and their sum is below one, this sum alone decides how much one wild day adds to all later forecasts together; after 22 equally wild days it also matters how old the days are that carry the weight. (`a_day_and_a_month`)
- If no weight is negative and their sum is below one, and the day gets no less weight, the month no more and all three together no more, then after 22 equally wild days the forecast is no further above its mean on any later day. (`younger_weights_forget_faster`)
- One wild day adds 14.5 times its size to all later forecasts together with the weights measured before August 2007, and 14.7 times with those measured after it. But twenty trading days after a wild month the model expects at least 70% of it to be left with the old weights and at most 60% with the new ones; in all it expects at least 65 days' worth with the old weights and at most 41 with the new ones. (`a_month_is_forgotten_sooner`)

## Imbalance, taking or making

**The argument of the paper**, [`ImbalanceMakerTaker.lean`](../papers/imbalance-maker-taker/ImbalanceMakerTaker.lean), in the words of [the report](../papers/imbalance-maker-taker/README.md#what-lean-proves):

- If a waiting order is always filled when the price moves against it and never when the price moves in its favour, it collects every bad move and no good one, so a signal that finds good moves is worth nothing to the maker; the taker gets these moves and pays half of the spread and the fee. (`who_gets_the_moves`)
- If the price can move against an order at all, the average move after a fill is a loss, while the average move after an order that was not filled is none. (`fills_are_bad_news`)
- Maker and taker of a trade together lose what the exchange keeps, and both lose exactly when the average move after the trade lies between the half-spread plus the maker's rebate and the half-spread plus the taker's fee. (`both_lose_iff`)

**What decided the outcome**, [`ImbalanceMakerTakerOutcome.lean`](../papers/imbalance-maker-taker/ImbalanceMakerTakerOutcome.lean), in the words of [the report](../papers/imbalance-maker-taker/README.md#what-lean-proves):

- Whatever decides who is filled, a maker earns exactly when the rebate is larger than the average loss after a fill, and what the missed orders were worth never reaches the maker. (`fills_decide`)
- If a price that has moved against two orders has filled both, the place further in front is worth exactly the fills that only it gets, and in none of them has the price moved against the order. (`worth_of_a_place`)
- With the measured averages all orders together are worth about nothing. With the paper's rebate of 0.5 basis points, a test in which a coin decides about the fills therefore shows a gain, while the orders that the market fills lose; only a rebate above 0.87 basis points would have helped. (`the_choice_of_fills_ate_the_rebate`)
- At the measured move after a fill maker and taker both lose with the paper's fees, with those of regular clients and with the best public ones; the first in the queue gains with the paper's rebate and loses without it. (`who_loses_at_which_fees`)

## Market making with queue imbalance

**The argument of the paper**, [`ImbalanceMarketMaking.lean`](../papers/imbalance-market-making/ImbalanceMarketMaking.lean), in the words of [the report](../papers/imbalance-market-making/README.md#what-lean-proves):

- If time moves in steps, only finitely many things can happen in each and the state of the book decides their chances, the paper's equation gives the best value, and no way of quoting, even one that remembers everything, earns more on average. (`no_rule_earns_more`)
- If a coin decides who is filled, the profit per fill stays the same; if fills are likelier when the price then goes further against the order, it is never higher. (`fills_choose_the_moves`)
- A session gains exactly when the half-spread earned per fill is more than what the price took back, the fee and the share of the closing cost. (`quoting_gains_iff`)

**What decided the outcome**, [`ImbalanceMarketMakingOutcome.lean`](../papers/imbalance-market-making/ImbalanceMarketMakingOutcome.lean), in the words of [the report](../papers/imbalance-market-making/README.md#what-lean-proves):

- If the price moves further against an order the more of the queue goes, then whoever stands further back in the queue meets a larger average move at a fill. (`further_back_meets_larger_moves`)
- So there is one place in the queue that decides: waiting orders in front of it earn money, those behind it do not, and a wider spread, a lower fee or a rebate can only move it back. (`one_place_decides`)
- With the averages that we measured, the first place earned money with the best public fee, which is zero, but not with the regular one; from the middle of the queue on, no place earned money, not even with a rebate of 1.25 basis points. (`the_queue_decided`)

## Industry momentum

**The argument of the paper**, [`IndustryMomentum.lean`](../papers/industry-momentum/IndustryMomentum.lean), in the words of [the report](../papers/industry-momentum/README.md#what-lean-proves):

- In every month the profit of stock momentum is exactly the profit of industry momentum plus the profit of comparing each stock only with its own industry. (`split`)
- What happens to a whole industry cancels in the second part, so its expected profit comes only from differences inside industries and from company news absorbed slowly. (`industry_neutral_profit`)
- If expected returns do not differ inside industries and the factor has no momentum, all of momentum is momentum of industries exactly when prices neither lag behind company news nor overdo it, on average. (`all_is_industry_iff`)

**What decided the outcome**, [`IndustryMomentumOutcome.lean`](../papers/industry-momentum/IndustryMomentumOutcome.lean), in the words of [the report](../papers/industry-momentum/README.md#what-lean-proves):

- A rule that holds each ranking for h months trades at most 4/h dollars a month per dollar on each side, plus what prices moved, whatever it ranks. (`slow_rules_trade_little`)
- A rule earns something after costs exactly when its trades cost less than its gain; a gain above the cost of trading 4/h dollars plus what prices moved is sufficient for that. (`pays_after_costs`)
- After the sample the rules of one month and of six months gained the same, but the trades of the first cost almost three times that gain and those of the second about half of it. (`same_gain_other_costs`)
- If industry momentum did not fall between two periods, all that stock momentum lost, or more, was lost in comparing stocks inside their industries. (`fall_inside_industries`)

## Cross-impact

**The argument of the paper**, [`IntegratedCrossOfi.lean`](../papers/integrated-cross-ofi/IntegratedCrossOfi.lean), in the words of [the report](../papers/integrated-cross-ofi/README.md#what-lean-proves):

- Of two forecasts that contain no information about a return that is zero on average, the smaller one has the higher out-of-sample R². The difference is exactly that between their mean squares, as a share of the mean square of the return. (`gain_without_information`)
- If a price moves only with its own flow, other assets get a slope in the regression only because that flow is measured with an error; without the error their slope is zero. (`cross_term_is_measurement_error`)
- Market orders can earn money only if the part of the move that can be known is large enough for their cost and their number. (`trading_needs_skill`)

**What decided the outcome**, [`IntegratedCrossOfiOutcome.lean`](../papers/integrated-cross-ofi/IntegratedCrossOfiOutcome.lean), in the words of [the report](../papers/integrated-cross-ofi/README.md#what-lean-proves):

- Suppose that nothing can be forecast, because the returns are unrelated to each other and equally volatile. Take n + 1 minutes and forecast each of them from the other n by least squares with q slopes. The average out-of-sample R² is then at most -q / (n + 1 - q), whatever the predictors are; with the paper's 30 minutes and eight numbers to estimate, it is at most about -35%. (`knowing_nothing_costs`)
- The published score of the model with the own flow is not above this limit, the published gain is smaller than the gain of random numbers, and with one estimator for both models the measured gain is below zero. (`the_printed_gain_needs_no_information`)
- Market orders can pay only if the share of minutes traded is below the average square of what is known of the move, divided by the squared cost. (`minutes_worth_trading`)
- With what our forecasts know, that is fewer than one minute in a thousand at the measured cost; the rule held a position in more than one in ten. (`the_rule_trades_too_often`)

## Buying an hour's crash

**The argument of the paper**, [`IntradayCrash.lean`](../papers/intraday-crash-reversal/IntradayCrash.lean), in the words of [the report](../papers/intraday-crash-reversal/README.md#what-lean-proves):

- If a move is the sum of news, whose effect stays, and pressure, whose effect passes, and the two are not correlated, the slope of the rebound on the fall is the share of pressure in the variance of the moves. (`slope_is_the_share_of_pressure`)
- Buyers who dislike risk, each to a different degree but all with the same cost and the same view of the risk, together take over what others must sell exactly when the price is expected to come back by their cost plus a reward; this reward grows with the amount and the variance and shrinks with every further buyer. (`the_rebound_pays_the_risk`)
- If the same part of every fall is expected to come back, the average rebound of any filter that uses only what is known when the fall ends is that part of its average fall, and buying pays exactly when this average fall is larger than the average cost of these events divided by the part. (`pays_iff_the_average_fall_is_large`)

**What decided the outcome**, [`IntradayCrashOutcome.lean`](../papers/intraday-crash-reversal/IntradayCrashOutcome.lean), in the words of [the report](../papers/intraday-crash-reversal/README.md#what-lean-proves):

- Buying crashes pays on average exactly when the part of the average fall that comes back is larger than the average cost divided by the average fall. (`pays_iff_enough_comes_back`)
- Some choice among the crashes pays on average exactly when the buyer can sometimes recognise, from what is known at the purchase, a crash whose expected rise exceeds the expected cost; a loss over all crashes does not exclude that. (`some_filter_pays_iff`)
- If the expected rise is the same part of every fall and that part is not above zero, every choice of falls that uses only what is known at the purchase loses as soon as trading costs anything; and waiting for larger falls, if they cost no less to trade, does not leave more. (`no_filter_helps`)
- With our averages from 2021 on, a rebound of about a twenty-fifth of the fall would have paid for both trades, but slightly less than nothing came back; in the most traded contracts less than a fortieth was needed and more than a twentieth came back, which may be chance. (`a_twenty_fifth_was_needed`)

## Long-term reversal

**The argument of the paper**, [`LongTermReversal.lean`](../papers/long-term-reversal/LongTermReversal.lean), in the words of [the report](../papers/long-term-reversal/README.md#what-lean-proves):

- In a model where prices are wrong only by overreaction, a bet on past losers earns on average the risk premium of the stocks it holds plus a fixed share of the past gap between winners and losers, whatever rule chooses the stocks. (`contrarian_profit`)
- In this model, if losers carry no higher risk premium than winners, an expected profit from buying losers means that prices had overreacted. (`profit_needs_overreaction`)
- In this model, if people overreact, the rule whose losers and winners lie further apart earns more on average, as long as both carry the same risk premium. (`more_extreme_more_reversal`)

**What decided the outcome**, [`LongTermReversalOutcome.lean`](../papers/long-term-reversal/LongTermReversalOutcome.lean), in the words of [the report](../papers/long-term-reversal/README.md#what-lean-proves):

- A bet that is held all year pays exactly when January earns more than the other eleven months lose and the trades of the year cost. (`pays_iff_january_covers_the_year`)
- Weighted by size, January has paid for the other months since 1981 but not for the trades: they would have to cost less than 0.033% a month, and a similar sort cost four times as much. (`january_does_not_pay_the_trades`)
- Selling a loser just before it rises is no mistake exactly when a year of interest on the tax saved is worth at least the rise after tax. (`december_is_no_mistake_iff`)
- With a tax rate of 30% and interest of at most 5%, that holds for the average January since 1981 only if the share has lost more than 71% of what was paid for it. (`only_after_a_fall_of_71_percent`)

## Market making

**The argument of the paper**, [`MarketMaking.lean`](../papers/market-making/MarketMaking.lean), in the words of [the report](../papers/market-making/README.md#what-lean-proves):

- For a dealer who values the shares held as if they were kept to the end, the best bid and ask lie half a spread around a price that falls with these shares, every other price is worse, and the spread does not depend on these shares. (`optimal_quotes`)
- If the chance of an order depends only on the shares held, these quotes keep the average squared holdings no larger than symmetric quotes of the same spread do, and if the price has no drift, the variance of what the holdings gain and lose is no larger either; the risk of the whole profit is not covered. (`leaning_cuts_the_holding_risk`)
- If orders reach as far from the price as in the paper and a part of that distance stays in the price, a bid at distance d earns money exactly when that part is less than kd / (1 + kd), and at the distance that is best for the paper's dealer who holds no shares at the end of a session, one half is already too much. (`what_stays_decides`)

**What decided the outcome**, [`MarketMakingOutcome.lean`](../papers/market-making/MarketMakingOutcome.lean), in the words of [the report](../papers/market-making/README.md#what-lean-proves):

- Any dealer's profit is what the trades are worth when the step of the fill ends plus what the price does afterwards, and if the price has no drift the second part is zero, however long the shares are held. (`a_fair_price_decides_at_the_fill`)
- With the measured averages both parts were losses, two half-spreads within the second of the fill and one and a half after it, so the price did have a drift against the fills. The dealer would need a rebate of more than 3.5 half-spreads per trade, or more than 2 if every trade could be closed at the end of its second for nothing. (`lost_at_once_and_afterwards`)
- The average fills of 2019 would have lost more than six half-spreads each with the half-spread of 2026, an eighth of theirs, and those of 2026 less than a fifth of one with the half-spread of 2019. (`the_narrow_spread_multiplied_the_loss`)
- If the price has no drift over all moments and a fill is not more likely before a good move than before a bad one, a filled quote keeps at most its distance less the fee, so with 5.14 bp in the widest year and a fee of 10 bp no year could pay. (`no_year_pays_the_regular_fee`)

## Mechanical arbitrage

**The argument of the paper**, [`MechanicalArbitrage.lean`](../papers/mechanical-arbitrage/MechanicalArbitrage.lean), in the words of [the report](../papers/mechanical-arbitrage/README.md#what-lean-proves):

- Even when everybody sees the news at the same moment, exactly one spread balances the market, and it is above zero: investors pay for the races. (`public_news_costs_a_spread`)
- As long as the jumps of the price and the investors stay the same and competition leaves every firm only what its speed costs, faster technology or more firms change neither the spread nor the prize for being first, and investors pay all that is spent on speed. (`speed_does_not_shrink_the_prize`)
- A pair trade that is held until the distance is back at its usual value pays exactly when the gap exceeds what four orders cost in the order book and in fees; the gap is counted as a share of the price of the contract sold, times the growth of the market. (`gap_pays_iff`)

**What decided the outcome**, [`MechanicalArbitrageOutcome.lean`](../papers/mechanical-arbitrage/MechanicalArbitrageOutcome.lean), in the words of [the report](../papers/mechanical-arbitrage/README.md#what-lean-proves):

- If waiting makes no kind of gap better, a trader can earn money with some speed and some choice of gaps exactly when some gaps leave more than four fees without any delay. (`speed_helps_only_below_a_fee`)
- The best choice takes exactly the gaps that leave more than they cost, and a lower cost adds to its profit at most the saving on the gaps that pay at the lower cost. (`best_choice_and_a_lower_fee`)
- On a day with our average numbers, at most one gap in a hundred leaves more than four of the best public fees, apart from gaps that keep over 5 basis points more than they promised. (`a_public_fee_needs_a_rare_gap`)
- On a day with our average numbers, and if waiting does not make the average gap better, a trader who takes every gap with four orders at the market can earn something, at any speed, only if they pay less than a seventh of the best public fee. (`who_earns_pays_less_than_a_seventh`)

## Momentum

**The argument of the paper**, [`Momentum.lean`](../papers/momentum/Momentum.lean), in the words of [the report](../papers/momentum/README.md#what-lean-proves):

- In a one-factor market where no stock follows the factor or another stock with a delay, the expected profit has exactly three sources: differences in expected returns, a factor that repeats itself, and company news absorbed slowly. (`expected_profit`)
- If the first two are absent in such a market, a positive expected profit means that prices absorb company news slowly. (`profit_needs_slow_reaction`)

**What decided the outcome**, [`MomentumOutcome.lean`](../papers/momentum/MomentumOutcome.lean), in the words of [the report](../papers/momentum/README.md#what-lean-proves):

- If betas are fixed, and alphas and past company news are not related to them, the market part of the profit is a loss exactly when the market turns, and its size is the spread of the betas times the past move times the new one. (`market_part_loses_when_the_market_turns`)
- If no stock follows the market or another stock with a delay, somebody who knows the fixed betas and hedges them keeps, on average, only alphas and slow news; if beta explains all differences in expected returns, there is something to earn exactly when prices absorb company news slowly. (`hedge_leaves_slow_news`)
- For any distribution of returns, a strategy earns something on average exactly when the share of its crash months is below the calm average divided by the calm average plus the crash loss. (`pays_iff_crashes_are_rare`)
- If the other months keep their average, twelve crashes of about 37% in the 442 months after the sample would leave a gain before costs and thirteen would not; four came, and they push the t-value from 3.1 to 1.9 mostly through the average and only a little through the noise. (`months_after_the_sample`)

## Moving-average timing

**The argument of the paper**, [`MovingAverageTiming.lean`](../papers/moving-average-timing/MovingAverageTiming.lean), in the words of [the report](../papers/moving-average-timing/README.md#what-lean-proves):

- If the signal knows nothing about the next return, the Sharpe ratio of the rule is that of the market times the square root of the share of time invested, and slightly less. (`sharpe_of_an_empty_signal`)
- If stocks beat bills on average, by less than one standard deviation, such a rule looks calmer and has the lower Sharpe ratio. (`empty_signal_loses`)
- If the signal forecasts only volatility, the rule has the higher Sharpe ratio exactly when the variance in the months outside the market is larger than the variance inside times a factor, plus a little for the average return; the factor is one plus one divided by the share of time invested. (`volatility_signal_wins_iff`)

**What decided the outcome**, [`MovingAverageTimingOutcome.lean`](../papers/moving-average-timing/MovingAverageTimingOutcome.lean), in the words of [the report](../papers/moving-average-timing/README.md#what-lean-proves):

- If the rule and the market both earn something on average, leaving raises the Sharpe ratio exactly when the months outside raise the square of the average return by a smaller share than the average square of the returns. (`leaving_pays_iff`)
- Months outside that pay nothing or less on average are worth leaving whenever the rule earns something. (`unpaid_storms_are_worth_leaving`)
- Since 2006 the months outside earned 0.99% a month above bills, which left the rule on the paying side; with 1.4% buy and hold would have had the higher ratio. (`later_storms_were_nearly_paid_enough`)

## Equal weights against optimised ones

**The argument of the paper**, [`NaiveDiversification.lean`](../papers/naive-diversification/NaiveDiversification.lean), in the words of [the report](../papers/naive-diversification/README.md#what-lean-proves):

- The expected loss of any rule is the average squared distance, measured in risk, between its portfolio and the best one, times half of the investor's risk aversion. (`expected_loss_is_distance`)
- If past months are uncorrelated and alike, and the estimated covariances err as they do for normal returns, optimising on past data has a smaller expected loss than equal weights exactly when the following holds (the paper's Proposition 1): the squared Sharpe ratio of the best portfolio, times a factor k of at most one for errors in the covariances, is larger than the squared Sharpe ratio of equal weights plus an amount h for errors in the averages. (`proposition_one`)
- Under the same conditions, with the paper's Sharpe ratios for the US market, and if the investor does not shrink the estimated weights towards zero, optimising needs more than 3000 months to beat equal weights with 25 assets and more than 6000 with 50. (`thousands_of_months`)

**What decided the outcome**, [`NaiveDiversificationOutcome.lean`](../papers/naive-diversification/NaiveDiversificationOutcome.lean), in the words of [the report](../papers/naive-diversification/README.md#what-lean-proves):

- Suppose that the net sum of long and short weights falls into any range just above zero with a chance at least proportional to the length of the range, while the raw position and its gain or loss do not vanish too. Then weights divided by that sum, as in the paper, have no finite average position and no finite average return. (`net_scaling_has_no_average`)
- In that case more months do not help: the average position over the months grows without bound, if months a whole estimation window apart are independent and alike. (`more_months_do_not_help`)
- Weights divided by the sum of their absolute values never move more than the asset that moves most, and without short sales both ways of dividing are the same. (`gross_scaling_is_bounded`)
- Even if the variation were finite and constant, a true lead as large as the one in the paper's 31 years could be expected to stand out from luck only after more than 141 years. (`more_than_a_century`)

## Negative drift of limit orders

**The argument of the paper**, [`NegativeDrift.lean`](../papers/negative-drift/NegativeDrift.lean), in the words of [the report](../papers/negative-drift/README.md#what-lean-proves):

- If the price moves by one step at most, a move against a waiting order always fills it, and any other outcome fills it with one and the same chance below 1, then the average move at the fill is the paper's equation 3, and it goes against the order whenever both directions are equally likely. (`equation_three`)
- Without a trend, a test that fills orders without looking at the move shows the whole half-spread, less the fee, as profit; the true profit is lower, by an amount that depends on the chances and the size of the moves. (`blind_test_is_too_good`)
- Without a trend, a waiting order earns exactly when it is filled often enough while the price does not turn against it; if the fee is as large as the half-spread, no place in the queue helps. (`maker_earns_iff`)

**What decided the outcome**, [`NegativeDriftOutcome.lean`](../papers/negative-drift/NegativeDriftOutcome.lean), in the words of [the report](../papers/negative-drift/README.md#what-lean-proves):

- A maker who withdraws orders on a forecast earns exactly when the bad fills that remain lose less than the other fills bring, whatever the forecast. (`forecast_pays_iff`)
- If the other fills together do not lose, and those that the maker keeps bring no more than a given amount, a forecast that makes the maker earn must avoid more than a certain part of the losses in bad fills. This lower bound follows from three numbers and grows with the share of bad fills and with the average loss without a forecast. (`what_a_forecast_must_avoid`)
- With the averages measured here a forecast must avoid more than 56% of the losses in bad fills for the first in the queue and more than 92% for the last, if the other fills together do not lose and those that the maker keeps bring at most one price step each, before fees. (`how_good_the_forecast_must_be`)

## Side of the next trade

**The argument of the paper**, [`NextTradeSign.lean`](../papers/next-trade-sign/NextTradeSign.lean), in the words of [the report](../papers/next-trade-sign/README.md#what-lean-proves):

- If the orders follow the model, no parameters have a higher likelihood on average than the true ones, for any number of order kinds and signals and any activity of the market; if no signal repeats what the others say, only parameters that give the same ratios reach the same average. (`truth_wins`)
- If the price is fair, the moves after hits and after misses cancel, so that a follower of the forecast earns nothing before costs, however often they are right. So if the forecast is right more often than wrong and the price goes with the order after a hit, it goes further with the order after a miss. (`fair_price_charges_misses`)
- The follower gains exactly when their share of hits, times the sum of the moves after a hit and after a miss, exceeds the move after a miss plus the cost of the round trip. (`taker_gains_iff`)

**What decided the outcome**, [`NextTradeSignOutcome.lean`](../papers/next-trade-sign/NextTradeSignOutcome.lean), in the words of [the report](../papers/next-trade-sign/README.md#what-lean-proves):

- If a miss does not bring more than a hit, whoever trades with the forecast loses at least the cost minus the move after a hit, however often they are right and for any distribution of the moves. (`always_right_still_loses`)
- Take somebody who has to trade anyway and waits only when the forecast names the other side. The cost drops out if it is the same now and later: what they save compared with always trading at once, plus what they save compared with always waiting, is what a follower of the forecast earns before costs. (`cost_drops_out`)
- If the quotes that stay are filled as before, withdrawing the others on a forecast can earn a maker money exactly when one of the classes that it tells apart earns on average. (`some_class_must_earn`)
- In any market with our averages, following the surest forecasts loses more than 19.7 basis points per round trip whatever the share of hits, and a maker loses at least 0.69 per fill before fees, whichever side they withdraw. (`three_traders`)

## Order flow imbalance

**The argument of the paper**, [`OrderFlowImbalance.lean`](../papers/order-flow-imbalance/OrderFlowImbalance.lean), in the words of [the report](../papers/order-flow-imbalance/README.md#what-lean-proves):

- In the stylised book, if the queue at the best bid is full at the start, the bid moves by the net number of shares added there, divided by the depth and rounded up, whether orders take one level or sweep through several. (`bid_change`)
- In the stylised book the mid-price changes by the order flow imbalance plus the shares that sweeps took behind the first queue, those of buyers less those of sellers, all divided by twice the depth, with an error below one tick. (`price_change`)
- The fewer shares sweeps take behind the first queue and the more the price moves, the better a regression on data from such a book must at least fit, with a slope near one over twice the depth. (`regression_finds_the_depth`)

**What decided the outcome**, [`OrderFlowImbalanceOutcome.lean`](../papers/order-flow-imbalance/OrderFlowImbalanceOutcome.lean), in the words of [the report](../papers/order-flow-imbalance/README.md#what-lean-proves):

- The correlation of the present flow with the next price change equals that of the law times that of one flow with the next, exactly when the present flow predicts nothing of what the law leaves unexplained; otherwise it differs from this product by at most what these two leave open. (`forecast_is_law_times_repetition`)
- Where the next flow is balanced and independent of the present flow, no rule that trades on the present flow gains anything on average, even if the law is exact. (`an_exact_law_can_forecast_nothing`)
- Following gains on average exactly when the slope of the law times the flow that the trader catches, plus what the trader predicts of the rest, exceeds the costs; 24 times the 0.41 basis points that we measured would still not pay two fees of 5. (`following_does_not_pay`)
- If each kind of fill loses what we measured, a resting order loses at any rebate up to 0.43 basis points, and also at the highest rebate, 0.5, unless less than a fifth of the filled value came from trades in the direction of the flow; in the whole market it was 56%. (`resting_needs_a_rebate`)

## Residuals of common factors

**The argument of the paper**, [`ResidualArbitrage.lean`](../papers/pca-statistical-arbitrage/ResidualArbitrage.lean), in the words of [the report](../papers/pca-statistical-arbitrage/README.md#what-lean-proves):

- If the residual is pulled back to a middle that is known, buying pays on average exactly when the score is further below zero than the cost divided by the product of the standard deviation and the part of the distance that comes back. (`buying_pays_iff`)
- The running sum of the residuals begins and ends at zero. For every such path that moves in between, the slope over all steps shows a pull back to the middle, whether there is one or not. (`a_pinned_path_always_returns`)
- Take the price of a contract after the common moves are removed. Because the regression has a constant, the score measures how far the midpoint between the first and the last such price of the window is from their average, up to 1/120 of the move over a window of sixty steps: the price of sixty days ago counts as much as that of today. (`half_of_the_score_is_old`)

**What decided the outcome**, [`ResidualArbitrageOutcome.lean`](../papers/pca-statistical-arbitrage/ResidualArbitrageOutcome.lean), in the words of [the report](../papers/pca-statistical-arbitrage/README.md#what-lean-proves):

- On every path, whoever bets on a return and holds one unit for each unit of distance from a middle earns half of this sum: the squared steps plus the squared distance at the start, less the squared distance at the end. After costs there is a gain exactly when this exceeds the costs. (`a_bet_on_a_return_pays_iff`)
- If neither the distance at the first such bet nor any step between two decisions is larger than the cost of a round trip, no path leaves a profit; above that size some path does. (`small_moves_never_pay`)
- A version that trades k times as much, at no lower price and without gaining more, ends the year behind the slow one by at least k - 1 times the slow one's costs. (`faster_without_more_gain_pays_more`)
- From 2021 to 2026 neither the daily rule nor the one in steps of four hours gained anything before costs on average, and the second traded five and a half times as much, which alone puts it at least 18 percentage points a year behind. (`neither_speed_earned_its_costs`)

## Perpetual against spot

**The argument of the paper**, [`PerpetualArbitrage.lean`](../papers/perpetual-arbitrage/PerpetualArbitrage.lean), in the words of [the report](../papers/perpetual-arbitrage/README.md#what-lean-proves):

- Suppose that buyers pay more funding than the interest on a loan whenever the perpetual is above its fair price. Whoever sells it when it is above that price by more than the cost of a round trip, holds the coin with borrowed money and closes when it is no longer above it has earned more than this cost on every path of the prices. (`pays_when_prices_meet`)
- Under the same terms, if the perpetual is sold and the coin bought when the gap to the fair price is larger than the cost of a round trip, and the price and the gap stay within bounds, there is a last day, known at the start, by which every path has offered a moment to close with a profit, even if the prices never meet. (`random_maturity_arbitrage`)
- For every sum of money there is a path on which the trade first loses more than that sum and pays only afterwards. (`can_ruin_before_it_pays`)

**What decided the outcome**, [`PerpetualArbitrageOutcome.lean`](../papers/perpetual-arbitrage/PerpetualArbitrageOutcome.lean), in the words of [the report](../papers/perpetual-arbitrage/README.md#what-lean-proves):

- If every gain shrinks to the share k and fees stay the same, the best possible plan earns k times what it would have earned at fees 1/k times as high: at most the share k is left after costs, exactly k without them. (`smaller_gaps_are_higher_fees`)
- Somebody can still earn something exactly when at least one round trip, shrunk to the share k, brings more than it costs; and while gaps shrink, such opportunities can only disappear. (`something_left_iff`)
- Whatever the fees, there is a market in which a backtest without costs earns any sum you name and nobody can earn anything after them. (`noise_alone`)
- The rule opened less than a seventeenth as often as in the sample, while an opening held for a week still brought over three quarters as much; in 2026 Bitcoin showed over 40% a year without costs and not one trade after them. (`the_occasions_went`)

## Pre-FOMC drift

**The argument of the paper**, [`PreFomcDrift.lean`](../papers/pre-fomc-drift/PreFomcDrift.lean), in the words of [the report](../papers/pre-fomc-drift/README.md#what-lean-proves):

- If returns of different days are uncorrelated and the market earns something, holding only chosen days has a better Sharpe ratio than holding always exactly when their share of the premium exceeds the square root of their share of the variance. (`calendar_beats_always_iff`)
- There is exactly one case in which no timetable fixed in advance beats holding always: the market earns no less than bills, and every day pays in proportion to the risk that it adds. So if the market earns more than bills, a calendar that wins shows that some day pays more than its share of the risk. (`no_timetable_beats_always_iff`)
- If a high premium comes only from investors who step aside, the share of the capacity to bear risk that is absent is one minus the ordinary premium per unit of variance divided by that of the day. (`absent_share`)

**What decided the outcome**, [`PreFomcDriftOutcome.lean`](../papers/pre-fomc-drift/PreFomcDriftOutcome.lean), in the words of [the report](../papers/pre-fomc-drift/README.md#what-lean-proves):

- If returns of different days are uncorrelated and the market earns something, holding only chosen days beats holding always after costs exactly when these days earn more than a bar that rises with what all other days pay. (`replacing_pays_iff`)
- Under the same conditions, holding a little more on the chosen days helps exactly when their share of the premium after costs exceeds their share of the variance, which is a much lower bar than its square root. (`holding_more_pays_iff`)
- With the measured averages, the bar rose from about 0.10% to 0.35% per meeting while the gain fell from 0.36% to 0.13%; either change alone would have left the calendar just ahead before costs. Holding a little more on these days would have helped before costs but not after them. (`what_went_wrong`)

## How far the book sees

**The argument of the paper**, [`PredictableHorizon.lean`](../papers/predictable-horizon/PredictableHorizon.lean), in the words of [the report](../papers/predictable-horizon/README.md#what-lean-proves):

- Once the book says nothing about later steps, the share of the squared move that it foresees falls like one over the horizon, but the forecast itself is as good as before. (`foreseen_share`)
- For a forecast that is a direction of fixed size, the last horizon at which a test can be expected to reject "no change" grows with the number of windows, so it depends on the amount of data as well as on the market. (`last_horizon`)
- Beyond the reach of the book, market orders can earn money exactly when the known part of the move sometimes exceeds the cost of a round trip, however much longer the position is held. (`profit_possible_iff`)

**What decided the outcome**, [`PredictableHorizonOutcome.lean`](../papers/predictable-horizon/PredictableHorizonOutcome.lean), in the words of [the report](../papers/predictable-horizon/README.md#what-lean-proves):

- Whoever trades the same amount with market orders in a share q of all moments can only gain if the share of the move that is foreseen, times the average squared move, exceeds q times the squared cost of a round trip. (`share_needed`)
- With the measured share and cost, a rule that trades the same amount in at least a tenth of all moments could only gain if the typical move of ten seconds were above 38 basis points. (`move_needed`)
- A better forecast of the same shape pays exactly when it foresees more than the present share times the square of the ratio of cost to gain. (`better_forecast_pays_iff`)
- Even a book that foresaw the whole move of ten seconds, with a forecast of the same shape, would bring less than 6 basis points per round trip against a cost above 22, and for Bitcoin less than 4 against more than 11. (`even_the_whole_move_is_too_small`)

## Pre-holiday returns

**The argument of the paper**, [`PreholidayReturns.lean`](../papers/preholiday-returns/PreholidayReturns.lean), in the words of [the report](../papers/preholiday-returns/README.md#what-lean-proves):

- If the gains of different days are not correlated and stocks earn more than bills over the year, holding stocks only on a few days known in advance has a higher Sharpe ratio than holding them always exactly when these days' share of the gain, after costs, is above the square root of their share of the risk. (`rule_beats_holding_iff`)
- Under the same conditions (uncorrelated days, stocks that earn more than bills), no calendar fixed in advance has a higher Sharpe ratio than holding always if and only if every day pays the same price for its risk; so a calendar that does have one shows that days are paid differently for the same risk. (`no_calendar_beats_holding_iff`)
- If the gains of different days are not correlated, then to measure a premium before holidays with a given t-value on average, one needs at least a number of holidays that grows with the risk of these days and falls with the square of the premium. This holds for every weighting of the days that is right on average; more other days do not replace holidays. (`holidays_needed`)

**What decided the outcome**, [`PreholidayReturnsOutcome.lean`](../papers/preholiday-returns/PreholidayReturnsOutcome.lean), in the words of [the report](../papers/preholiday-returns/README.md#what-lean-proves):

- If the gains of different days are not correlated and stocks earn more than bills over the year, holding stocks only on chosen days has a higher Sharpe ratio than holding them always exactly when a chosen day earns, on average, more than a bar: its trading cost plus the product of the square root of the days' share of the risk and the gain of the whole year per chosen day. (`rule_wins_iff`)
- Under the same conditions (uncorrelated days, stocks that earn more than bills), somebody who stays in the market all year improves the Sharpe ratio with some extra money on the chosen days exactly when these days pass a lower bar, with their share of the risk in place of its square root. (`tilt_helps_iff`)
- If stocks close at least as near to the asking price on the second day as on the first, a trader who buys at the asking price and sells at the bid earns less than closing prices show, and at least the whole spread is missing. (`closing_prices_hide_the_spread`)
- With the measured averages and swings taken as true, the days before holidays passed the bar for replacing the market until 1982 and have missed it since, even if trading were free. With our cost of 0.10% per round trip, the smaller gain alone would have been enough to miss it. (`after_the_sample`)

## Fading impact of trades

**The argument of the paper**, [`PropagatorResponse.lean`](../papers/propagator-response/PropagatorResponse.lean), in the words of [the report](../papers/propagator-response/README.md#what-lean-proves):

- However persistent the orders are: if the old trades give back exactly what the expected next order brings, nobody who knows the past can forecast the next price change, the response to a trade is the same after one trade and after any number of them, and the variances of the price changes add up as in a random walk. (`balanced_impact_hides_persistence`)
- When the impact of a trade and the correlation of the signs fade as power laws, the variance of the price grows in proportion to time exactly when 2β + γ = 1; below 1 it grows faster (prices trend), above 1 more slowly (prices turn back). (`diffusive_iff`)
- Some rule that knows the past earns money after costs exactly when the best forecast of the price move is sometimes larger than the cost of a round trip; how well the side of the next order is forecast does not enter. (`following_pays_iff`)

**What decided the outcome**, [`PropagatorResponseOutcome.lean`](../papers/propagator-response/PropagatorResponseOutcome.lean), in the words of [the report](../papers/propagator-response/README.md#what-lean-proves):

- Whoever trades in the direction of every order, starting just before the next trade, earns exactly the later growth of the response, less the cost; so if nobody who knows the past can earn at some cost, the response grows by no more than that cost, over any number of trades and however persistent the orders are. (`growth_is_the_prize`)
- If nobody who knows the past can earn, what old trades give back must equal what the later trades on the same side bring, up to the cost of a round trip: when the orders change, the fading has to change with them. (`fading_must_follow_persistence`)
- If impact stayed, a follower would earn exactly when the later trades on the same side move the price by more than a round trip costs, while the waiting side loses as soon as the whole move exceeds half of the spread. (`who_would_notice`)
- In any market with our averages, following every order for 100 trades loses even without fees; if impact stayed it would earn more than 4 basis points without fees, a regular client would still lose more than 10, and the waiting side would lose more than 5.7 an order instead of about 0.8. In Bitcoin the growth exceeds the spread, but not the fees. (`our_market`)

## Decay of published stock signals

**The argument of the paper**, [`PublicationDecay.lean`](../papers/publication-decay/PublicationDecay.lean), in the words of [the report](../papers/publication-decay/README.md#what-lean-proves):

- If luck is independent of the true effect and only estimates above a bar are published, later data show less on average with no trader involved, exactly when luck decides for some of the signals. (`selection_alone_lowers_later_returns`)
- The fall before publication is at least the average luck of the published signals, exactly when traders and the calendar together did not raise the return in those months. (`first_fall_bounds_the_bias`)
- The extra fall after publication contains no luck, but it is the work of readers only if the calendar had taken just as much before publication as after it; comparing with signals still inside their samples in the same months removes a calendar that hit both groups alike, but not the luck in the fall since the sample. (`extra_fall_is_learned_iff`)

**What decided the outcome**, [`PublicationDecayOutcome.lean`](../papers/publication-decay/PublicationDecayOutcome.lean), in the words of [the report](../papers/publication-decay/README.md#what-lean-proves):

- When equal traders compete for a return that was worth its cost, more of them leave less, down to their cost and never below it. (`what_is_left_covers_the_cost`)
- If the average return after publication is what such a competition has left, trading one of these signals costs the competitors at most 0.31% a month. (`their_cost_is_at_most`)
- Of two returns that were worth their cost, the one that keeps a larger part of itself loses a larger part to trading costs or has fewer competitors; with equally many traders the cost alone decides. (`more_is_left_where_dearer_or_less_crowded`)
- The short side keeps 54% of its in-sample return and the long side 33%: if both are what such a competition has left, and luck inflated both alike, trading takes a larger part of the original return on the short side, or fewer compete there; the gap between the two shares is within its error, so it may be chance. (`short_side_is_dearer_or_less_crowded`)

## Term structure of realized spreads

**The argument of the paper**, [`RealizedSpreadTerm.lean`](../papers/realized-spread-term/RealizedSpreadTerm.lean), in the words of [the report](../papers/realized-spread-term/README.md#what-lean-proves):

- Suppose that some traders know where the price will go, that the quotes learn it after a random time (exponential law), large news as fast as small news, and that nothing else moves the price for or against the trade on average. Then the expected realized spread is the half-spread minus an impact, and it falls all the time if the news costs the passive side anything on average. (`expected_realized_spread`)
- In this model, if the news takes more in the end than the half-spread, the passive side has a profit on average before one moment and a loss after it, and quotes that learn twice as fast halve that time. (`zero_profit_horizon`)
- In the same model, if the news does not help the passive side on average, a waiting order earns after costs exactly when the half-spread exceeds all costs and either the news takes no more than the difference or the order is closed in time; if the costs reach the half-spread, no speed helps. (`waiting_order_earns_iff`)

**What decided the outcome**, [`RealizedSpreadTermOutcome.lean`](../papers/realized-spread-term/RealizedSpreadTermOutcome.lean), in the words of [the report](../papers/realized-spread-term/README.md#what-lean-proves):

- Resting orders earn money on average exactly when what they earn at the fill plus the rebate exceeds the average move of the price against them, however the two are distributed. (`resting_pays_iff`)
- With the averages that we measured the price moved half as much again as the passive side had earned, so only a rebate above 0.63 basis points would turn the loss into a profit, and that is more than the exchange pays anyone in its most traded contracts. (`the_average_dollar_loses`)
- Somebody who must buy pays less by waiting first exactly when the expected rise is smaller than the chance of a fill times what a filled order saves; if no rise is expected, exactly when the loss per fill and the maker's fee are less than the half-spread and the taker's fee. (`waiting_is_cheaper_iff`)
- An average buyer who is filled as often as our simulated orders, and loses as much on a fill, should hurry only when expecting a rise of more than 2.1 basis points (3.3 with coarse price steps), over three times the 0.63 that our signal predicts on average; without a view this buyer pays 70% to 80% of what a market order costs. (`waiting_was_cheaper`)

## Short-term reversal

**The argument of the paper**, [`ShortTermReversal.lean`](../papers/short-term-reversal/ShortTermReversal.lean), in the words of [the report](../papers/short-term-reversal/README.md#what-lean-proves):

- If it is pure chance whether a price is recorded at the bid or at the ask, the average measured profit has exactly three parts: a quarter of the squared bid-ask spread (times 1 − 1/n for n stocks), the reversal of true prices, and, against it, the differences between expected returns. (`recorded_profit`)
- In this model, an average profit that is still there when the last day of the past month is left out comes from true prices, in one of two ways: some stock comes back itself, or some stock follows another one a month later; the profit alone does not say which. (`profit_without_last_day_has_two_sources`)
- In this model, if true prices neither come back nor follow each other, nobody who pays the spread or a part of it gains on average, however large the average measured profit is. (`spread_is_not_a_profit`)

**What decided the outcome**, [`ShortTermReversalOutcome.lean`](../papers/short-term-reversal/ShortTermReversalOutcome.lean), in the words of [the report](../papers/short-term-reversal/README.md#what-lean-proves):

- In the model, a trader who pays the same part of every spread gains on average exactly when this costs less than the average measured profit without its bounce between bid and ask. (`pays_iff`)
- In a market of the model with the profit and the cost that we measured, whoever pays 74% of the spreads or more in the sample, 44% or more in 1988–2017, or 65% or more in 2001–2017 does not gain on average. (`the_spread_decided`)
- Closed after the 1st, 5th, 10th or last trading day, the bet since 1988 does not earn what buying and selling again costs, even at the lower cost of 2001–2017; on another day it could do so only at a peak that we did not measure, more than 0.81% above the measured days before and after it. (`closing_early_needs_a_hidden_peak`)

## Spread, impact and volatility

**The argument of the paper**, [`SpreadImpact.lean`](../papers/spread-impact-volatility/SpreadImpact.lean), in the words of [the report](../papers/spread-impact-volatility/README.md#what-lean-proves):

- Take all rules that deal at the prices of trades and know only the past: none of them earns on average if the price of the next trade cannot be forecast, and some rule earns if this price can be forecast. (`nobody_earns_iff`)
- Where none of these rules earns, the average spread equals 2 R/(1-C) for the next trade and for every later one, whatever the sizes of the trades and also when the spread changes. R is the average move of the mid-price in the direction of a trade up to the later trade, and C is the correlation between the sides of the two. So R always stays in proportion to 1 - C. (`spread_on_the_line`)
- With a constant spread the paper's fast market maker earns exactly when this spread is wider than two fees plus 2 R/(1-C) of one trade, whatever moves the prices. (`earns_after_fee_iff`)

**What decided the outcome**, [`SpreadImpactOutcome.lean`](../papers/spread-impact-volatility/SpreadImpactOutcome.lean), in the words of [the report](../papers/spread-impact-volatility/README.md#what-lean-proves):

- Somebody who has to trade and does not know where the price goes waits exactly when the loss of a filled order plus the maker's fee is less than the cost of a market order with its fee, whatever the chance of a fill. (`who_must_trade_waits_iff`)
- Suppose that the spread is constant and that the price moves against a filled order by the average move of the paper. Then there are two lines: market making earns only above the paper's line plus two maker's fees, but whoever must trade, without a view of the next move, goes on waiting until the spread falls to half of that line less the difference between the two fees. (`two_lines`)
- When the spread is at 26% of its line, as we measured, the paper's fast market maker earns nothing, with or without a fee, but at the fees of a regular client whoever must trade without a view of the next move still waits if the line is not above 14.8 basis points. (`at_a_quarter_of_the_line`)
- With the average losses per fill that we measured, waiting is cheaper than a market order for somebody who must trade without a view of the next move, in all eight contracts at the fees of a regular client; if both fees were equal, a small order would be better off as a market order in seven of them. (`fees_keep_them_waiting`)

## Trend following

**The argument of the paper**, [`TimeSeriesMomentum.lean`](../papers/time-series-momentum/TimeSeriesMomentum.lean), in the words of [the report](../papers/time-series-momentum/README.md#what-lean-proves):

- If the average return of each market stays the same, trend following in proportion to the past return earns the average covariance of each market with its own past year (how strongly the two move together), plus a part that needs no trend: twelve times the average squared expected return. (`trend_following_earns`)
- If the average return of each market stays the same, relative momentum earns the average covariance of each market with its own past year, less the sum of all covariances, between and within markets, divided by the square of the number of markets, plus twelve times the variance of expected returns across markets. (`relative_momentum_earns`)
- If no market earns anything on average, trend following earns something on average exactly when markets, on average over all of them, continue their own past year: the average covariance of a market with its own past is above zero. (`gain_needs_continuation`)

**What decided the outcome**, [`TimeSeriesMomentumOutcome.lean`](../papers/time-series-momentum/TimeSeriesMomentumOutcome.lean), in the words of [the report](../papers/time-series-momentum/README.md#what-lean-proves):

- The rule that was traded, which looks only at the direction of the past year, earns the share of a past move that continues, times the size of the moves, plus a part that needs no trend; it pays exactly when the first part exceeds the costs minus the second. (`traded_rule_pays_iff`)
- Before costs its gain in the same markets can fall for three reasons only: a smaller share of a move continues, markets move less relative to their volatility, or the part that needs no trend shrinks. (`three_causes_of_a_loss`)
- If the measured gains are the true averages and the part that needs no trend stayed the same and is not negative, trends pay at most 31% of what they paid before 2010, and alone they cover the costs only if that part is below 0.19% a month. (`what_is_left_of_the_trends`)
- If the gain after costs is what the later years show, it takes more than 96 years until a t-value of two can be expected. (`a_century_to_tell`)

## 32 rules from 151 Trading Strategies

**The argument of the paper**, [`TradingStrategies.lean`](../papers/trading-strategies-151/TradingStrategies.lean), in the words of [the report](../papers/trading-strategies-151/README.md#what-lean-proves):

- Betting against the past return earns what the average of all contracts carries over to the next period, less what each contract carries over by itself, less how far contracts with a high average return before still have one after; if the averages do not change, this last part is the variance of the average returns across contracts. (`three_sources`)
- If no return says anything about a later one and every contract keeps its own average, betting against the past still loses, before costs, the variance of these averages across contracts, and following the past earns as much. (`without_memory`)
- Of a rule and its opposite at most one earns after costs, and both lose exactly when the gain or loss before costs is smaller than the cost. (`rule_and_its_opposite`)

**What decided the outcome**, [`TradingStrategiesOutcome.lean`](../papers/trading-strategies-151/TradingStrategiesOutcome.lean), in the words of [the report](../papers/trading-strategies-151/README.md#what-lean-proves):

- If n rules are worth nothing, the chance that at least one of them shows a p-value of a or less is at most n times a, however they move together. (`luck_of_the_best`)
- After costs, the best of the 32 rules has a p-value above 0.05 / 32, the limit for 32 tries, so it is not shown to be a winner; the two worst rules pass the same kind of limit as losers. (`no_winner_but_two_losers`)
- A rule pays exactly when it earns more per dollar traded than a dollar traded costs. (`pays_iff`)
- Reversal and momentum paid the same for a traded dollar, 0.07 to 0.08 cents; before costs, reversal earned less than 0.01 cents per dollar traded and momentum more than one cent. (`same_cost_two_sides`)

## Triple momentum

**The argument of the paper**, [`TripleMomentum.lean`](../papers/triple-momentum/TripleMomentum.lean), in the words of [the report](../papers/triple-momentum/README.md#what-lean-proves):

- The stocks that are best in all three signals beat those that are worst in all three by exactly the sum of three parts, one for each signal, measured among the best and the worst of the other two; this holds for any returns, so the size of the gain never shows a joint mistake. (`the_triple_is_the_sum`)
- If each signal adds its own part and each part rises with its signal, returns rise with each signal at every level of the others; so this pattern does not show that investors misjudge the signals together. (`returns_rise_with_every_signal`)
- Signals act jointly exactly when what one of them earns depends on the level of another; a gap between the crossed return and the sum of the averaged parts shows it too, but there can be a joint effect without a gap. (`what_shows_a_joint_mistake`)

**What decided the outcome**, [`TripleMomentumOutcome.lean`](../papers/triple-momentum/TripleMomentumOutcome.lean), in the words of [the report](../papers/triple-momentum/README.md#what-lean-proves):

- Strategies held side by side pay exactly when the share of the trading costs that they save is larger than the share that their average gain leaves uncovered. (`pays_iff_enough_is_saved`)
- Some division of the capital pays exactly when one strategy alone, held the right way round, would pay with the same share of the costs saved: mixing itself makes no profit. (`a_mix_pays_iff_a_part_pays`)
- One more signal lowers the average return of an equal mix exactly when it earns less than the average of the signals that are there already. (`one_more_signal_lowers_iff`)
- With the averages after 2009, stocks weighted by size and the historical costs, no division of the capital would have paid unless more than 54.7% of the costs had fallen away; equal parts would have needed about two thirds. (`the_version_by_size`)

## Turn of the month

**The argument of the paper**, [`TurnOfTheMonth.lean`](../papers/turn-of-the-month/TurnOfTheMonth.lean), in the words of [the report](../papers/turn-of-the-month/README.md#what-lean-proves):

- If the true average of every rule stays the same and the new data do not depend on the old, the rule that was best in the data that were searched earns, on average, no more in new data than it showed there, and less if no rule was sure to win. (`chosen_rule_disappoints`)
- The rest of the month loses exactly when payments push the price up around its turn by more than value rises on all other days. (`rest_loses_iff`)
- People who must sell before a date and buy back after it never gain from their timing, and lose whenever their trades move the price. (`payers_lose`)

**What decided the outcome**, [`TurnOfTheMonthOutcome.lean`](../papers/turn-of-the-month/TurnOfTheMonthOutcome.lean), in the words of [the report](../papers/turn-of-the-month/README.md#what-lean-proves):

- If the market earns more than bills on average, then for any distribution of returns and any choice of days, a rule that holds the market only on some days has a higher Sharpe ratio after costs than holding always exactly when it keeps a larger share of the premium than of the swings. (`rule_wins_iff`)
- If a rule that holds the market only on some days earns more than bills on average, some money in the market on the other days raises its Sharpe ratio exactly when these days earn more than a hurdle set by their covariance with the chosen days, that is, by how closely the two move together. If the two are unrelated, it is enough that the other days earn anything. (`other_days_worth_holding_iff`)
- If trades for payment dates move to other days of the month, the other days gain exactly what the chosen days lose; whatever they gain beyond that is matched by a higher rise of the market's value over the month. (`rest_gains_what_the_window_loses`)
- The other days get back in full the pressure that leaves the chosen days, whether it moved or only became smaller. This pressure is what the chosen days lost plus the extra rise of the market's value on them, so in a market that rises faster than before the loss alone shows too little of the move. (`what_moved`)
- If value rises by the same amount on every day of the month, the gain of the chosen days minus that of the same number of average days is exactly the pressure of the payment trades on them. (`excess_is_pressure`)
- With the measured averages and volatilities taken as true, the rule kept more of the premium than of the swings in the sample and, after costs, no longer does; the other days were not worth holding then and are now; what the four days lost is a little more than a third of what the others gained, and the pressure that left them, if value rises evenly over the month, a little less than half. (`the_other_days_pay_again`)

## Value and size

**The argument of the paper**, [`ValueAndSize.lean`](../papers/value-and-size/ValueAndSize.lean), in the words of [the report](../papers/value-and-size/README.md#what-lean-proves):

- If one value of a dollar prices every stock and company news can be diversified away, the squares of the premiums that common risks do not explain add up to no more than a fixed number, however many stocks there are. (`unexplained_premiums_are_bounded`)
- Under the same assumptions, if two separate groups of equally many companies with equal weights differ in expected return, and the groups are large enough for the size of this gap, then they differ in their average sensitivity to a common risk. (`value_premium_needs_shared_risk`)
- If the factors can be bought and no mix of them is free of risk, they explain every expected return exactly when all intercepts of the regressions are zero. (`zero_intercepts_iff_priced`)

**What decided the outcome**, [`ValueAndSizeOutcome.lean`](../papers/value-and-size/ValueAndSizeOutcome.lean), in the words of [the report](../papers/value-and-size/README.md#what-lean-proves):

- If one value of a dollar prices every stock and the returns of different months are not correlated, no strategy with weights fixed in advance, of however many stocks, is expected to reach a t-value of z in fewer months than z² divided by the square of the best monthly return per unit of risk that this value allows. (`fair_premium_is_slow_to_see`)
- Such a strategy can be expected to stand out from luck in the 418 later months only if fair prices allow a yearly Sharpe ratio above 0.33, and to reach the t-value that value had in the 342 months of the sample only if they allow one above 0.44. (`fair_pay_needed`)
- With the premium and the variation of the years after the sample, it takes more than 127 years before the premium is expected to stand out from luck. (`more_than_a_century`)
- Even the whole premium of the sample would be expected to come to a t-value of only 1.7 in the 35 later years. (`the_whole_premium_would_not_show`)
<!-- /proofs -->
