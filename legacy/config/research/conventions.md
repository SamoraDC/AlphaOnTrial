# Conventions of the research protocol

Parameters, universes, costs, samples and hypotheses are in `protocol.toml`. This file fixes what the protocol leaves
open, so that two independent implementations can agree on every number. Everything uses double precision.

## Data (`data/research/panels/*.csv`, first column `date`, blank = missing)

- `monthly.csv`: monthly decimal returns; `mkt_rf`, `rf`, factors and portfolios by column name.
- `industries_monthly.csv`: 17 industry portfolios, no gaps, 1926-07 onwards.
- `market_daily.csv`: `mkt_rf`, `rf` per day.
- `etf_overnight.csv`, `etf_intraday.csv`: per ETF, previous close to open (dividends included) and open to close.
  Total return = (1 + overnight)(1 + intraday) - 1. Blank before the ETF's first return, no gaps after.
- `etf_volume.csv`: a session with volume 0 cannot be traded.
- `bills_daily.csv`: `rf` = T-bill return earned since the previous session. The first session has none; it counts as 0.

The ETF rows are the trading sessions. Rows after `etf_end` are dropped, and the last remaining row must be `etf_end`. A
session is a *month end* when the next scheduled NYSE session falls in another month. In this data that is the same as
the last row of each month.

## Paper replications (monthly)

Windows: the paper's `in_sample`; everything before it (only if at least 60 months); everything after it up to
`french_end`.

The paper's own version, before costs:

- Portfolio papers: series = `long` - `short` (or just `long`). Estimate = mean, in percent.
- `industry_momentum`: for month t, average the 6 cohorts formed at the ends of months t-1 ... t-6. A cohort ranks the 17
  industries on compounded returns over its last 6 months (formation month included), long the top 3 and short the
  bottom 3 with weight 1/3 each. Ties: the earlier column ranks higher. The first month needs 6 + 6 - 1 = 11 earlier
  months. Return of month t = sum of weight * return. Estimate = mean, in percent.
- `volatility_managed`: RV(t) = sum over the days of month t of (daily mkt_rf - its mean in that month)^2.
  managed(t+1) = w(t+1) * mkt_rf(t+1) with w(t+1) = c / RV(t). c = std(mkt_rf) / std(mkt_rf / RV) over the paper's sample
  (from 1926-08), then fixed. Estimate = intercept of managed on mkt_rf, times 12, in percent.
- `moving_average_timing`: index = cumulative product of 1 + mkt_rf + rf from 1926-07. Hold the market in month t if the
  index at the end of t-1 is strictly above the mean of its last 10 month-end values (t-10 ... t-1); else excess return 0.
  Estimate = Sharpe(timing excess) - Sharpe(market excess), annualised with sqrt(12).
- `turn_of_month`: dummy = 1 on the last session of each month and the first 3 of each month, using the dates in
  `market_daily.csv`; the last row of the file is the last session of its month. Estimate = slope of daily mkt_rf on the
  dummy, in percent.

The tradable version, after trading costs (c1 = `cost_bps_one_way` / 10,000):

- Portfolio papers: `investable_long` - `investable_short` where given, else the same series; minus `cost_pct_month` every
  month.
- `industry_momentum`: turnover of month t = sum |new weight - drifted weight|, where the drifted weight is
  old weight * (1 + r_i) / (1 + portfolio return), starting from 0. Net return = return - turnover * c1.
- `volatility_managed`: net managed(t) = managed(t) - |w(t) - w(t-1)| * c1, with c unchanged and w = 0 before the first
  month of the series. Same regression.
- `moving_average_timing`: net timing(t) = timing(t) - |x(t) - x(t-1)| * c1, where x(t) is 1 when holding the market in
  month t, else 0, and 0 before the first month of the series. Same difference of Sharpe ratios, against the market
  without costs.
- `turn_of_month`: slope - 2 * c1 / ((days_before + days_after) * (1 - s)), where s is the mean of the dummy over the
  window. Holding the market only on the dummy days instead of the fraction s of it on all days earns s * (1 - s) * slope a
  day more and pays one round trip per window; this is the slope at which the two are equal.

Details reported with each window:

- Portfolio papers: `value_weighted_pct` = mean of the tradable series before its cost, `cost_pct_month`.
- `industry_momentum`: `turnover_per_month` = mean turnover, `cost_pct_month` = 100 * c1 * mean turnover.
- `volatility_managed`: `sharpe_market`, `sharpe_managed`, annualised with sqrt(12), before costs.
- `moving_average_timing`: `sharpe_market`, `sharpe_timing` likewise; `max_drawdown_pct_market`, `max_drawdown_pct_timing`
  on excess return + rf, before costs.
- `turn_of_month`: with total = mkt_rf + rf, `window_return_pct` and `month_return_pct` = 100 * sum of total over the days
  in the dummy, and over all days, divided by the number of months.

## ETF strategies

Decisions are taken at the close of session t from data up to t. All rules decide only at month ends, except
`turn_of_month`.

- `cross_sectional` (J = formation, K = holding, N = names per side): needs J + K month ends including today. For each of
  the last K month ends m: rank the universe on growth from month end m-J to m; +1/N for the best N and -1/N for the worst
  N (reversed for `losers`); target = average over the K cohorts. Ties as above. Growth needs the ETF to have a valid
  return on the session after month end m-J.
- `time_series_momentum`: needs 13 month ends. An ETF is eligible if it has valid returns on every session after the month
  end 12 months ago and at least 252 returns up to today. Sign = +1 if its growth over the 12 months exceeds the growth of
  T-bills over the same sessions, else -1. Volatility: last 252 daily total returns, weights d^k for age k = 0, 1, ... with
  d = 60/61, normalised to sum to 1; weighted mean; weighted variance around it; times 252; square root.
  Weight = sign * 0.40 / volatility / number of eligible ETFs. No decision with fewer than 10 eligible ETFs. If the sum of
  |weights| exceeds 2, scale all weights so that it equals 2.
- `fixed_weights` and benchmarks: at every month end once every ETF involved has a valid return today, set the weights.
- `average`: at a month end when every member gives a target, the mean of the members' targets (each already capped);
  then the same cap at 2.
- `moving_average`: needs 10 month ends with every ETF listed at the first of them (valid return on the next session).
  Weight 1/5 for each ETF whose total-return index today is strictly above the mean of its last 10 month-end values, today
  included.
- `volatility_managed`: for each pair of consecutive month ends with SPY returns on every session in between, RV = sum of
  squared deviations from their mean of the daily (SPY total return - rf). Needs 24 values. Weight = min(1.5, mean of all
  RVs so far / latest RV).
- `turn_of_month`: a session is "in the window" if it is the last scheduled session of its month or among the first 3
  scheduled sessions of its month. At the close of t, compare today with the next scheduled session: if only tomorrow is in
  the window, target 100% SPY; if only today is, target 0; otherwise no order. Scheduled means by the exchange's holiday
  rules; do not count unscheduled closures (for example 2007-01-02 or 2001-09-11) as holidays.

## Simulator

Start with cash 1 and nothing held. For each session:

1. (not on the first session) cash += interest - borrow fees, computed on the balances at the previous close.
   days = calendar days since the previous session; years = days / 365; rf = this session's T-bill return.
   gross scenario: interest = cash * rf, no fees. (cash includes short-sale proceeds and may be negative)
   net scenario: free = cash - value of shorts (positive number); if free >= 0 the rate is max(rf - 0.005 * years, min(rf, 0)),
   otherwise rf + 0.025 * years; interest = free * rate; fee = sum over shorts of |value| * borrow rate * years.
2. Move holdings to the open with the overnight return. Then fill waiting orders: an order is a target VALUE fixed at the
   decision close as weight * equity, which itself drifts with the ETF's returns until filled (it is a number of shares).
   If volume is 0 today the order keeps waiting. Trade = target value - held value; cash -= trade; then
   cash -= |trade| * one-way cost.
3. Move holdings (and orders still waiting) to the close with the intraday return. Equity = cash + sum of holdings.
   Return of the session = equity / previous equity - 1.
4. Ask the strategy for a decision. A new decision replaces all waiting orders; an ETF with target 0 that is not held needs
   none.

Scenarios:

- gross: no trading cost and the gross interest rule.
- net: costs in `[costs]`, looked up by symbol, then by group (countries, commodities, currencies), then default.
- stressed: net with one-way costs, borrow rates and both cash spreads doubled.
- expensive_borrow: net with every borrow rate raised to at least `borrow_stress_pct_year`.

A benchmark is simulated on its own from its first possible month end.

## Evaluation of the strategies

- Window: from the later of the two first fills (strategy and benchmark, net runs), and not before the first session of
  `out_of_sample_from`, to the end of the data. The in-sample window ends before `out_of_sample_from`; it is skipped if it
  has fewer than 252 sessions. Every strategy must have an out-of-sample window of at least 252 sessions.
- Excess return = return - rf. Per year means times 252 for means and sqrt(252) for volatilities and Sharpe ratios.
- For each scenario: `annual_return` = compound growth = (product of 1 + return)^(252 / n) - 1; `annual_excess` = mean
  excess; `volatility` and `sharpe` of excess returns; `max_drawdown` of compounded returns, a negative fraction, with the
  peak starting at the initial capital.
- `test` and `gross_test`: the hypothesis on the net and on the gross runs (against the net and the gross benchmark), per
  session. `market_beta` and `market_alpha_year`: net excess return on the total return of SPY minus rf, same window.
- `turnover_year`, `trading_cost_year`: sum over the window of |trades| / previous equity and of cost / previous equity,
  divided by n / 252. Gross exposure = sum of |holdings| / equity at each close; mean and maximum over the window.

## Statistics

- Newey-West with Bartlett weights, lag = floor(4 (n/100)^(2/9)), covariances divided by n, no small-sample correction.
- Sharpe = mean / standard deviation (n - 1). Its standard error: delta method on the first two moments (mean of x, mean of
  x^2) with the long-run covariance above. Difference of two Sharpe ratios: the same with four moments.
- p-values are one-sided normal. `simple_t` is the textbook t-statistic without autocorrelation correction.
- Z(p) is the standard normal quantile and F its distribution function.
- E(N), the expected maximum of N independent standard normal values = (1 - g) Z(1 - 1/N) + g Z(1 - 1/(N e)), with
  g = 0.5772156649015329 and e = 2.718281828459045.
- Shape of a series with Sharpe ratio S per session: V = 1 - skewness * S + (kurtosis - 1) / 4 * S^2, population moments,
  kurtosis not in excess.
- `years_needed` = (1 + V * (Z(0.95) / S)^2) / 252 for the test series; none if S <= 0. 0.95 is 1 - `significance`.

## Verdicts

Only final runs have verdicts. m = number of papers (14) or strategies (9). a = `significance`. K = number of tests in all
earlier final results in the ledger for the same command that differ from this one and from each other (0 for the first
run); each result counts its own m. Two results are the same if they use the same `significance` and
`deflated_sharpe_minimum` and hold the same list of tests: id, n, and estimate and t-statistic both rounded to seven
significant digits. The tests are `after_sample` and its `tradable` version for papers and `test` for strategies.
N = m + K.

- Holm p-values: sort the m one-sided p-values; the smallest is multiplied by N, the next by N - 1, and so on; each is at
  least the one before and at most 1. A p-value that is not a number counts as 1.
- Papers: `effect_persists` if the Holm p-value of `after_sample` is below a; `survives_costs` if the Holm p-value of
  `tradable_after_sample` is below a. The two families are corrected separately.
- Strategies: with n sessions and Sharpe ratio S of the test series,
  deflated Sharpe = F((S - S0) * sqrt(n - 1) / sqrt(V)), S0 = E(N) / sqrt(n - 1).
  `approved` if the Holm p-value is below a, the deflated Sharpe is above `deflated_sharpe_minimum` and the mean net excess
  return is above 0.
- `power`: chance of a positive verdict if the effect were real = F(effect / standard error - hurdle), and `power_half`
  the same with half the effect.
  - Papers (`survives_costs`): effect = estimate of `tradable_in_sample`; standard error of `tradable_after_sample`;
    hurdle = Z(1 - a / N).
  - Strategies: standard error of `test`; hurdle = the larger of Z(1 - a / N) and E(N) + Z(`deflated_sharpe_minimum`);
    effect per session from `published_effect` P: P * std(test series) / sqrt(252) for `mean_excess_positive`,
    P / sqrt(252) for `sharpe_above_benchmark`, P / 100 / 252 for `mean_above_benchmark`; then minus the costs of the run,
    (estimate of `gross_test` - estimate of `test`). For `power_half` the published effect is halved, not the costs. None
    without `published_effect`.
  The effect comes from outside the tested period, so this is not the usual "observed power".

## Result files (`data/research/results/*.json`)

Lists in protocol order; papers first, then `industry_momentum`, `volatility_managed_market`, `moving_average_timing`,
`turn_of_month_market`. A test is `{estimate, std_error, t, p_one_sided, n}`.

- `papers.json` (`papers_in_sample.json` without `--final`): `id`; `in_sample`, `before_sample`, `after_sample`, each null or
  `{from, to, test, simple_t, tradable, details}` with `test` the paper's own version, `tradable` the other one and
  `simple_t` null for the last three, which are not means; `verdict`, null or
  `{effect_p, effect_persists, tradable_p, survives_costs, power, power_half}`.
- `strategies.json` (`strategies_in_sample.json`): `id`, `from`, `to`, `sessions`; `gross`, `net`, `stressed`,
  `expensive_borrow` and `benchmark_net` (null without benchmark), each `{annual_return, annual_excess, volatility, sharpe,
  max_drawdown}`; `sharpe_interval` = 95 percent percentile interval of the annual net Sharpe ratio from a stationary
  bootstrap (random, so two implementations agree within about 6 percent of its width); `test`, `gross_test`; `verdict`,
  null or
  `{holm_p, deflated_sharpe, approved, power, power_half}`; `years_needed`; `market_beta`; `market_alpha_year` (a test);
  `turnover_year`, `trading_cost_year`, `average_gross_exposure`, `maximum_gross_exposure`.

Both also carry descriptive fields copied from the protocol.

`quant series FILE` writes no estimate: `dates`; per strategy `gross`, `net`, `stressed`, `expensive_borrow`,
`benchmark_gross` and `benchmark_net` returns per session, `start` = session number of the first net fill, `decisions` =
[date, target weights in panel order]; under `papers`, `industry_momentum_return`, `industry_momentum_turnover`,
`inverse_variance` = 1 / RV(t-1), `moving_average_position` and `turn_of_month` = the dummy.
