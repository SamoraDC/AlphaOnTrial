//! Command line for the research protocol. It reads data and prints results; it
//! has no broker connection and cannot place orders.

use anyhow::{bail, Context, Result};
use backtest::evaluate::{self, Period};
use backtest::market::Market;
use backtest::papers::{self, FrenchData};
use backtest::protocol::Protocol;
use backtest::provenance::{fingerprint, Project};
use backtest::stats::{basic, bootstrap, overfitting, regression, sharpe};
use backtest::{report, robustness, validate};
use serde::Deserialize;
use serde_json::{json, Map, Value};
use std::path::PathBuf;

const USAGE: &str = "\
Usage: quant [--root DIR] COMMAND

  check                      verify data hashes and the exchange calendar
  papers [--final]           replicate the papers; --final adds the data after each sample
  strategies [--final]       ETF strategies; --final evaluates the out-of-sample period
  validate [--simulations N] false-discovery rate on data without predictability
  robustness                 nearby parameters and probability of overfitting, after a final run
  targets                    target weights decided at the last session of the data
  series FILE                write return series without estimates, for the independent implementation
  statistics FILE            apply the statistics to the series in a JSON file (for tests)

Final runs need a clean commit and a binary built from it. They are recorded in
data/research/ledger.jsonl before anything is shown.";

/// Names of the final runs in the ledger.
const PAPERS: &str = "papers --final";
const STRATEGIES: &str = "strategies --final";

struct Arguments {
    root: PathBuf,
    command: String,
    rest: Vec<String>,
}

fn arguments() -> Result<Arguments> {
    let mut rest: Vec<String> = std::env::args().skip(1).collect();
    let mut root = PathBuf::from(".");
    if rest.first().is_some_and(|a| a == "--root") {
        root = rest.get(1).context("--root needs a folder")?.into();
        rest.drain(..2);
    }
    if rest.is_empty() {
        bail!("{USAGE}");
    }
    let command = rest.remove(0);
    Ok(Arguments {
        root,
        command,
        rest,
    })
}

fn main() -> Result<()> {
    let args = arguments()?;
    if args.command == "statistics" {
        return statistics(args.rest.first().context("missing FILE")?);
    }
    let project = Project { root: args.root };
    let protocol = Protocol::read(&project.protocol())?;
    project.verify_panels()?;
    let last = args.rest.iter().any(|a| a == "--final");
    match args.command.as_str() {
        "check" => check(&project, &protocol),
        "papers" => run_papers(&project, &protocol, last),
        "strategies" => run_strategies(&project, &protocol, last),
        "validate" => {
            let count = match args.rest.iter().position(|a| a == "--simulations") {
                None => 1000,
                Some(k) => args.rest.get(k + 1).context("missing number")?.parse()?,
            };
            let market = load(&project, &protocol)?;
            let result = validate::calibrate(&market, &protocol, count)?;
            print!("{}", report::calibration(&result));
            project.save("calibration", &result)?;
            if !result.passed() {
                bail!("the pipeline finds signals that do not exist");
            }
            Ok(())
        }
        "robustness" => run_robustness(&project, &protocol),
        "targets" => targets(&project, &protocol),
        "series" => series(
            &project,
            &protocol,
            args.rest.first().context("missing FILE")?,
        ),
        _ => bail!("{USAGE}"),
    }
}

/// The ETF history that the protocol evaluates.
fn load(project: &Project, protocol: &Protocol) -> Result<Market> {
    Market::load(&project.panels(), Some(protocol.data.etf_end))
}

fn check(project: &Project, protocol: &Protocol) -> Result<()> {
    println!("{} panels match the manifest", project.verify_panels()?);
    let market = load(project, protocol)?;
    let (unexpected, closed) = project.calendar_exceptions(&market);
    println!(
        "{} sessions, {} ETFs, {} to {}",
        market.sessions(),
        market.assets(),
        market.dates()[0],
        market.dates()[market.sessions() - 1]
    );
    println!("sessions the calendar rules did not expect: {unexpected:?}");
    println!("scheduled sessions without trading: {closed:?}");
    if !unexpected.is_empty() {
        bail!("the calendar rules are wrong");
    }
    Ok(())
}

fn run_papers(project: &Project, protocol: &Protocol, last: bool) -> Result<()> {
    let commit = last.then(|| project.require_committed()).transpose()?;
    let data = FrenchData::load(&project.panels())?;
    let mut results = papers::evaluate(&data, protocol, last)?;
    let Some(commit) = commit else {
        project.save("papers_in_sample", &results)?;
        print!("{}", report::papers(&results));
        return Ok(());
    };
    let after = results
        .iter()
        .filter_map(|r| Some((&r.id[..], r.after_sample.as_ref()?)));
    let tests = after.flat_map(|(id, w)| [(id, w.test), (id, w.tradable)]);
    let print = fingerprint(protocol, tests);
    let earlier = project.earlier_tests(PAPERS, &print)?;
    papers::decide(&mut results, protocol, earlier)?;
    let summary: Map<String, Value> = results
        .iter()
        .map(|r| {
            let after = r.after_sample.as_ref();
            let value = json!({
                "effect": after.map(|w| w.test.estimate),
                "tradable": after.map(|w| w.tradable.estimate),
                "verdict": r.verdict,
            });
            (r.id.clone(), value)
        })
        .collect();
    let run = project.log(PAPERS, &commit, &print, results.len(), summary.into())?;
    project.save("papers", &results)?;
    print!("{}", report::papers(&results));
    println!("\nRecorded as run {run} in data/research/ledger.jsonl. Commit that file now.");
    Ok(())
}

fn run_strategies(project: &Project, protocol: &Protocol, last: bool) -> Result<()> {
    if !last {
        let market = load(project, protocol)?;
        let results = evaluate::evaluate(&market, protocol, Period::InSample)?;
        project.save("strategies_in_sample", &results)?;
        println!("Only dates that the papers already covered. Use --final for the rest.");
        print!("{}", report::strategies(&results));
        return Ok(());
    }
    let commit = project.require_committed()?;
    let market = load(project, protocol)?;
    let mut results = evaluate::evaluate(&market, protocol, Period::OutOfSample)?;
    let print = fingerprint(protocol, results.iter().map(|r| (&r.id[..], r.test)));
    let earlier = project.earlier_tests(STRATEGIES, &print)?;
    evaluate::decide(&mut results, protocol, earlier)?;
    let summary: Map<String, Value> = results
        .iter()
        .map(|r| {
            let value = json!({"net_sharpe": r.net.sharpe, "verdict": r.verdict});
            (r.id.clone(), value)
        })
        .collect();
    let run = project.log(STRATEGIES, &commit, &print, results.len(), summary.into())?;
    project.save("strategies", &results)?;
    print!("{}", report::strategies(&results));
    println!("\nRecorded as run {run} in data/research/ledger.jsonl. Commit that file now.");
    Ok(())
}

/// Out-of-sample results of parameters that nobody registered: only after the
/// registered ones are on record, and on record itself.
fn run_robustness(project: &Project, protocol: &Protocol) -> Result<()> {
    let commit = project.require_committed()?;
    project.require_logged(STRATEGIES)?;
    let result = robustness::neighbourhoods(&load(project, protocol)?, protocol)?;
    let variants = result.iter().map(|r| r.variants.len()).sum();
    project.log("robustness", &commit, "", variants, Value::Null)?;
    project.save("robustness", &result)?;
    print!("{}", report::robustness(&result));
    Ok(())
}

fn targets(project: &Project, protocol: &Protocol) -> Result<()> {
    // Decisions for tomorrow need every session there is, not only the evaluated ones.
    let market = Market::load(&project.panels(), None)?;
    println!(
        "Research output, not advice: only strategies marked APPROVED passed the protocol.\nData up to {}",
        market.dates()[market.sessions() - 1]
    );
    for spec in &protocol.strategy {
        let run = evaluate::run_strategy(&market, protocol, spec)?.net;
        let Some((session, weights)) = run.decisions.last() else {
            continue;
        };
        let positions: Vec<String> = weights
            .iter()
            .zip(market.symbols())
            .filter(|(w, _)| w.abs() > 5e-5)
            .map(|(w, s)| format!("{s} {:+.1}%", w * 100.0))
            .collect();
        let text = if positions.is_empty() {
            "all in T-bills".to_string()
        } else {
            positions.join("  ")
        };
        println!(
            "\n{} (decided {})\n  {text}",
            spec.id,
            market.dates()[*session]
        );
    }
    Ok(())
}

/// Series only, without a single estimate: the independent implementation is
/// compared on these before anyone sees an out-of-sample result.
fn series(project: &Project, protocol: &Protocol, file: &str) -> Result<()> {
    let market = load(project, protocol)?;
    let mut out = Map::new();
    let dates: Vec<String> = market.dates().iter().map(|d| d.to_string()).collect();
    out.insert("dates".into(), json!(dates));
    for spec in &protocol.strategy {
        let runs = evaluate::run_strategy(&market, protocol, spec)?;
        let decisions: Vec<Value> = runs
            .net
            .decisions
            .iter()
            .map(|(s, w)| json!([dates[*s], w]))
            .collect();
        out.insert(
            spec.id.clone(),
            json!({
                "start": runs.net.start,
                "gross": runs.gross.returns,
                "net": runs.net.returns,
                "stressed": runs.stressed.returns,
                "expensive_borrow": runs.expensive_borrow.returns,
                "benchmark_gross": runs.benchmark_gross.map(|r| r.returns),
                "benchmark_net": runs.benchmark_net.map(|r| r.returns),
                "decisions": decisions,
            }),
        );
    }
    let data = FrenchData::load(&project.panels())?;
    out.insert("papers".into(), papers::computed_series(&data, protocol)?);
    std::fs::write(file, serde_json::to_string(&out)?)?;
    println!("wrote {file}");
    Ok(())
}

#[derive(Deserialize)]
struct Sample {
    a: Vec<f64>,
    b: Vec<f64>,
    p_values: Vec<f64>,
    trials: Vec<Vec<f64>>,
    blocks: usize,
    bootstrap_block: f64,
    bootstrap_samples: usize,
}

/// Every statistic on given data, so that tests can compare them with
/// statsmodels, scipy and arch.
fn statistics(file: &str) -> Result<()> {
    let x: Sample = serde_json::from_str(&std::fs::read_to_string(file)?)?;
    let trials = x.trials.len();
    let (skewness, kurtosis) = basic::skewness_kurtosis(&x.a);
    let interval = bootstrap::interval(
        &x.a,
        sharpe::sharpe,
        x.bootstrap_block,
        x.bootstrap_samples,
        1,
        0.95,
    );
    println!(
        "{}",
        json!({
            "mean": basic::mean_test(&x.a),
            "simple_t": basic::simple_t(&x.a),
            "skewness": skewness,
            "kurtosis": kurtosis,
            "sharpe": sharpe::sharpe_test(&x.a),
            "sharpe_difference": sharpe::sharpe_difference_test(&x.a, &x.b),
            "regression": regression::regress(&x.a, &x.b),
            "holm": basic::holm(&x.p_values, 0),
            "max_drawdown": basic::max_drawdown(&x.a),
            "annual_growth": basic::annual_growth(&x.a, 252.0),
            "probabilistic_sharpe": sharpe::probabilistic_sharpe(&x.a, 0.01),
            "expected_maximum": sharpe::expected_maximum(trials),
            "deflated_sharpe": sharpe::deflated_sharpe(&x.a, trials),
            "minimum_track_record": sharpe::minimum_track_record(&x.a, 0.05),
            "bootstrap_interval": interval,
            "overfitting": overfitting::overfitting_probability(&x.trials, x.blocks),
        })
    );
    Ok(())
}
