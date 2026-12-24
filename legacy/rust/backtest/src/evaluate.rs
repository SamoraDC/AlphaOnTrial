//! Evaluation of the tradable ETF strategies.

use crate::engine::{simulate, Costs, Run};
use crate::market::Market;
use crate::papers::parse_month;
use crate::protocol::{Hypothesis, Protocol, StrategySpec};
use crate::stats::basic::{
    annual_growth, holm, max_drawdown, mean, mean_test, normal_quantile, power, variance, Test,
};
use crate::stats::bootstrap;
use crate::stats::regression::regress;
use crate::stats::sharpe::{
    deflated_sharpe, expected_maximum, minimum_track_record, sharpe, sharpe_difference_test,
};
use anyhow::{ensure, Context, Result};
use serde::Serialize;

pub const YEAR: f64 = 252.0;

#[derive(Debug, Clone, Serialize)]
pub struct Performance {
    pub annual_return: f64,
    pub annual_excess: f64,
    pub volatility: f64,
    pub sharpe: f64,
    pub max_drawdown: f64,
}

/// Outcome of the decision rule in the protocol.
#[derive(Debug, Clone, Serialize)]
pub struct Verdict {
    pub holm_p: f64,
    pub deflated_sharpe: f64,
    pub approved: bool,
    /// Chance of approval if the published effect were real.
    pub power: Option<f64>,
    /// The same if only half of it were real.
    pub power_half: Option<f64>,
}

#[derive(Debug, Clone, Serialize)]
pub struct StrategyResult {
    pub id: String,
    pub rule: String,
    pub citation: Option<String>,
    pub hypothesis: Hypothesis,
    pub benchmark: Option<String>,
    pub from: String,
    pub to: String,
    pub sessions: usize,
    /// No costs, all cash at the T-bill rate: comparable with the paper.
    pub gross: Performance,
    /// After trading costs, borrow fees and retail financing.
    pub net: Performance,
    /// Every cost doubled.
    pub stressed: Performance,
    /// No short pays less than the stress borrow fee.
    pub expensive_borrow: Performance,
    pub benchmark_net: Option<Performance>,
    /// 95 percent stationary-bootstrap interval of the net Sharpe ratio.
    pub sharpe_interval: (f64, f64),
    /// Test of the hypothesis, per session, net of costs.
    pub test: Test,
    pub gross_test: Test,
    /// Only for the out-of-sample period.
    pub verdict: Option<Verdict>,
    /// Years needed for this Sharpe ratio to be significant on its own.
    pub years_needed: Option<f64>,
    pub market_beta: f64,
    pub market_alpha_year: Test,
    pub turnover_year: f64,
    pub trading_cost_year: f64,
    pub average_gross_exposure: f64,
    pub maximum_gross_exposure: f64,
    #[serde(skip)]
    evidence: Evidence,
}

/// What the decision rule needs to know about one strategy.
#[derive(Debug, Clone)]
pub struct Evidence {
    pub test: Test,
    /// The series behind the test.
    pub series: Vec<f64>,
    /// Mean return above T-bills per session.
    pub excess: f64,
    /// How much costs lowered the tested estimate.
    pub drag: f64,
}

/// Daily returns of one strategy and its benchmark under every cost scenario.
pub struct Simulated {
    pub gross: Run,
    pub net: Run,
    pub stressed: Run,
    pub expensive_borrow: Run,
    pub benchmark_gross: Option<Run>,
    pub benchmark_net: Option<Run>,
}

pub fn run_strategy(
    market: &Market,
    protocol: &Protocol,
    spec: &StrategySpec,
) -> Result<Simulated> {
    let strategy = protocol.build(market, &spec.id)?;
    let free = Costs::none(market.assets());
    let retail = protocol.retail_costs(market)?;
    let stressed = retail.scaled(protocol.costs.stress_multiplier);
    let expensive = retail.with_minimum_borrow(protocol.costs.borrow_stress_pct_year / 100.0);
    let run = |costs: &Costs| simulate(market, strategy.as_ref(), costs);
    // A benchmark runs on its own from the first month end when it can be bought.
    let benchmark = match &spec.benchmark {
        None => None,
        Some(id) => Some(protocol.build_benchmark(market, id)?),
    };
    let run_benchmark = |costs: &Costs| {
        benchmark
            .as_ref()
            .map(|rule| simulate(market, rule.as_ref(), costs))
            .transpose()
    };
    Ok(Simulated {
        gross: run(&free)?,
        net: run(&retail)?,
        stressed: run(&stressed)?,
        expensive_borrow: run(&expensive)?,
        benchmark_gross: run_benchmark(&free)?,
        benchmark_net: run_benchmark(&retail)?,
    })
}

/// Sessions from the first one where strategy and benchmark are both invested,
/// or the start of the period, whichever is later.
fn window(
    market: &Market,
    simulated: &Simulated,
    from: i32,
    until: Option<i32>,
) -> std::ops::Range<usize> {
    let month = |s: usize| crate::monthly::month_number(market.dates()[s]);
    let invested = simulated
        .benchmark_net
        .iter()
        .map(|run| run.start)
        .fold(simulated.net.start, usize::max);
    let start = (invested..market.sessions())
        .find(|&s| month(s) >= from)
        .unwrap_or(market.sessions());
    let end = until.map_or(market.sessions(), |last| {
        (start..market.sessions())
            .find(|&s| month(s) > last)
            .unwrap_or(market.sessions())
    });
    start..end
}

fn excess(market: &Market, run: &Run, range: &std::ops::Range<usize>) -> Vec<f64> {
    range
        .clone()
        .map(|s| run.returns[s] - market.bill(s))
        .collect()
}

fn performance(market: &Market, run: &Run, range: &std::ops::Range<usize>) -> Performance {
    let returns = &run.returns[range.clone()];
    let excess = excess(market, run, range);
    Performance {
        annual_return: annual_growth(returns, YEAR),
        annual_excess: mean(&excess) * YEAR,
        volatility: (variance(&excess) * YEAR).sqrt(),
        sharpe: sharpe(&excess) * YEAR.sqrt(),
        max_drawdown: max_drawdown(returns),
    }
}

/// The hypothesis test for given strategy and benchmark returns.
fn hypothesis_test(
    market: &Market,
    hypothesis: Hypothesis,
    run: &Run,
    benchmark: Option<&Run>,
    range: &std::ops::Range<usize>,
) -> Result<Evidence> {
    let own = excess(market, run, range);
    let other = || -> Result<Vec<f64>> {
        let run = benchmark.context("this hypothesis needs a benchmark")?;
        Ok(excess(market, run, range))
    };
    let level = mean(&own);
    let (test, series) = match hypothesis {
        Hypothesis::MeanExcessPositive => (mean_test(&own), own),
        Hypothesis::MeanAboveBenchmark => {
            let active: Vec<f64> = own.iter().zip(other()?).map(|(a, b)| a - b).collect();
            (mean_test(&active), active)
        }
        Hypothesis::SharpeAboveBenchmark => {
            let other = other()?;
            let (sa, sb) = (variance(&own).sqrt(), variance(&other).sqrt());
            let series = own
                .iter()
                .zip(&other)
                .map(|(a, b)| a / sa - b / sb)
                .collect();
            (sharpe_difference_test(&own, &other), series)
        }
    };
    Ok(Evidence {
        test,
        series,
        excess: level,
        drag: 0.0,
    })
}

/// Every strategy's hypothesis test without costs, for calibration.
pub fn gross_tests(market: &Market, protocol: &Protocol) -> Result<Vec<Evidence>> {
    let free = Costs::none(market.assets());
    protocol
        .strategy
        .iter()
        .map(|spec| {
            let run = simulate(market, protocol.build(market, &spec.id)?.as_ref(), &free)?;
            let benchmark = match &spec.benchmark {
                None => None,
                Some(id) => {
                    let rule = protocol.build_benchmark(market, id)?;
                    Some(simulate(market, rule.as_ref(), &free)?)
                }
            };
            let start = benchmark
                .iter()
                .map(|b| b.start)
                .fold(run.start, usize::max);
            let range = start..market.sessions();
            hypothesis_test(market, spec.hypothesis, &run, benchmark.as_ref(), &range)
        })
        .collect()
}

/// The effect claimed by the paper in the unit of the test, per session.
fn published_effect(spec: &StrategySpec, series: &[f64]) -> Option<f64> {
    let published = spec.published_effect?;
    Some(match spec.hypothesis {
        Hypothesis::MeanExcessPositive => published * variance(series).sqrt() / YEAR.sqrt(),
        Hypothesis::SharpeAboveBenchmark => published / YEAR.sqrt(),
        Hypothesis::MeanAboveBenchmark => published / 100.0 / YEAR,
    })
}

/// Standard errors above zero that a test needs for approval after this many
/// trials: the stricter of the two statistical conditions.
pub fn approval_hurdle(protocol: &Protocol, trials: usize) -> f64 {
    let level = protocol.statistics.significance;
    let minimum = protocol.decision.deflated_sharpe_minimum;
    normal_quantile(1.0 - level / trials as f64)
        .max(expected_maximum(trials) + normal_quantile(minimum))
}

/// The decision rule, for one piece of evidence per strategy of the protocol, in
/// order. `earlier` counts the tests of earlier final results.
pub fn judge(protocol: &Protocol, evidence: &[Evidence], earlier: usize) -> Vec<Verdict> {
    let level = protocol.statistics.significance;
    let minimum = protocol.decision.deflated_sharpe_minimum;
    let trials = evidence.len() + earlier;
    let hurdle = approval_hurdle(protocol, trials);
    let p: Vec<f64> = evidence.iter().map(|e| e.test.p_one_sided).collect();
    let verdicts = protocol
        .strategy
        .iter()
        .zip(evidence)
        .zip(holm(&p, earlier));
    verdicts
        .map(|((spec, e), holm_p)| {
            let deflated = deflated_sharpe(&e.series, trials);
            // Papers report effects before costs; the test is after costs.
            let chance = |share: f64| {
                published_effect(spec, &e.series)
                    .map(|effect| power(share * effect - e.drag, e.test.std_error, hurdle))
            };
            Verdict {
                holm_p,
                deflated_sharpe: deflated,
                approved: holm_p < level && deflated > minimum && e.excess > 0.0,
                power: chance(1.0),
                power_half: chance(0.5),
            }
        })
        .collect()
}

/// Give every out-of-sample result its verdict.
pub fn decide(results: &mut [StrategyResult], protocol: &Protocol, earlier: usize) -> Result<()> {
    ensure!(
        results
            .iter()
            .map(|r| &r.id)
            .eq(protocol.strategy.iter().map(|s| &s.id)),
        "a strategy has too little out-of-sample data"
    );
    let evidence: Vec<Evidence> = results.iter().map(|r| r.evidence.clone()).collect();
    let verdicts = judge(protocol, &evidence, earlier);
    for (result, verdict) in results.iter_mut().zip(verdicts) {
        result.verdict = Some(verdict);
    }
    Ok(())
}

/// Which part of each strategy's history to evaluate.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Period {
    /// Before `out_of_sample_from`: the period the paper already covered.
    InSample,
    OutOfSample,
}

/// Evaluate every strategy with enough data in the period. Verdicts are left to
/// [`decide`].
pub fn evaluate(
    market: &Market,
    protocol: &Protocol,
    period: Period,
) -> Result<Vec<StrategyResult>> {
    let spy = market.asset("SPY")?;
    let mut results = Vec::new();
    for spec in &protocol.strategy {
        let simulated = run_strategy(market, protocol, spec)?;
        let boundary = parse_month(&spec.out_of_sample_from)?;
        let range = match period {
            Period::InSample => window(market, &simulated, 0, Some(boundary - 1)),
            Period::OutOfSample => window(market, &simulated, boundary, None),
        };
        if range.len() < 252 {
            continue;
        }
        let benchmark = simulated.benchmark_net.as_ref();
        let mut evidence =
            hypothesis_test(market, spec.hypothesis, &simulated.net, benchmark, &range)?;
        let gross = hypothesis_test(
            market,
            spec.hypothesis,
            &simulated.gross,
            simulated.benchmark_gross.as_ref(),
            &range,
        )?;
        evidence.drag = gross.test.estimate - evidence.test.estimate;
        let net = excess(market, &simulated.net, &range);
        let spy_excess: Vec<f64> = range
            .clone()
            .map(|s| {
                (1.0 + market.overnight(spy, s)) * (1.0 + market.intraday(spy, s))
                    - 1.0
                    - market.bill(s)
            })
            .collect();
        let fit = regress(&net, &spy_excess);
        let years = range.len() as f64 / YEAR;
        let slice = |values: &[f64]| values[range.clone()].to_vec();
        let level = protocol.statistics.significance;
        let needed = minimum_track_record(&evidence.series, level) / YEAR;
        results.push(StrategyResult {
            id: spec.id.clone(),
            rule: spec.rule.clone(),
            citation: spec.citation.clone(),
            hypothesis: spec.hypothesis,
            benchmark: spec.benchmark.clone(),
            from: market.dates()[range.start].to_string(),
            to: market.dates()[range.end - 1].to_string(),
            sessions: range.len(),
            gross: performance(market, &simulated.gross, &range),
            net: performance(market, &simulated.net, &range),
            stressed: performance(market, &simulated.stressed, &range),
            expensive_borrow: performance(market, &simulated.expensive_borrow, &range),
            benchmark_net: benchmark.map(|run| performance(market, run, &range)),
            sharpe_interval: bootstrap::interval(
                &net,
                |x| sharpe(x) * YEAR.sqrt(),
                protocol.statistics.bootstrap_block_days,
                protocol.statistics.bootstrap_samples,
                protocol.statistics.seed,
                0.95,
            ),
            test: evidence.test,
            gross_test: gross.test,
            verdict: None,
            years_needed: needed.is_finite().then_some(needed),
            market_beta: fit.slope.estimate,
            market_alpha_year: fit.intercept.scaled(YEAR),
            turnover_year: slice(&simulated.net.turnover).iter().sum::<f64>() / years,
            trading_cost_year: slice(&simulated.net.trading_cost).iter().sum::<f64>() / years,
            average_gross_exposure: mean(&slice(&simulated.net.gross)),
            maximum_gross_exposure: slice(&simulated.net.gross).into_iter().fold(0.0, f64::max),
            evidence,
        });
    }
    Ok(results)
}
