//! Command line for the research protocol. It reads data and prints results; it
//! has no broker connection and cannot place orders.

use anyhow::{bail, Context, Result};
use backtest::evaluate::{self, Period};
use backtest::market::Market;
use backtest::papers::{self, FrenchData};
use backtest::protocol::Protocol;
use backtest::provenance::Project;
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
  robustness                 nearby parameters and probability of overfitting (after --final)
  targets                    target weights decided at the last session of the data
  series FILE                write every return series, for the independent implementation
  statistics FILE            apply the statistics to the series in a JSON file (for tests)

Final runs need a clean commit and are recorded in data/research/ledger.jsonl.";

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
        "check" => check(&project),
        "papers" => run_papers(&project, &protocol, last),
        "strategies" => run_strategies(&project, &protocol, last),
        "validate" => {
            let count = match args.rest.iter().position(|a| a == "--simulations") {
                None => 1000,
                Some(k) => args.rest.get(k + 1).context("missing number")?.parse()?,
            };
            let market = Market::load(&project.panels())?;
            let result = validate::calibrate(&market, &protocol, count)?;
            print!("{}", report::calibration(&result));
            project.save("calibration", &result)?;
            if !result.passed() {
                bail!("the pipeline finds signals that do not exist");
            }
            Ok(())
        }
        "robustness" => {
            if !project
                .root
                .join("data/research/results/strategies.json")
                .exists()
            {
                bail!("run `quant strategies --final` first: nearby parameters must not influence the choice");
            }
            let market = Market::load(&project.panels())?;
            let result = robustness::neighbourhoods(&market, &protocol)?;
            print!("{}", report::robustness(&result));
            project.save("robustness", &result)?;
            Ok(())
        }
        "targets" => targets(&project, &protocol),
        "series" => series(
            &project,
            &protocol,
            args.rest.first().context("missing FILE")?,
        ),
        _ => bail!("{USAGE}"),
    }
}

fn check(project: &Project) -> Result<()> {
    println!("{} panels match the manifest", project.verify_panels()?);
    let market = Market::load(&project.panels())?;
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
    let commit = if last {
        Some(project.require_committed()?)
    } else {
        None
    };
    let data = FrenchData::load(&project.panels())?;
    let results = papers::evaluate(&data, protocol, last)?;
    print!("{}", report::papers(&results, last));
    if let Some(commit) = commit {
        let summary: Map<String, Value> = results
            .iter()
            .map(|r| {
                let after = r.after_sample.as_ref().map(|w| w.test);
                let value = json!({"estimate": after.map(|t| t.estimate), "t": after.map(|t| t.t), "survives": r.survives});
                (r.id.clone(), value)
            })
            .collect();
        project.save("papers", &results)?;
        let run = project.log("papers --final", &commit, summary.into())?;
        println!("\nRecorded as run {run} in data/research/ledger.jsonl");
    }
    Ok(())
}

fn run_strategies(project: &Project, protocol: &Protocol, last: bool) -> Result<()> {
    let market = Market::load(&project.panels())?;
    if !last {
        let results = evaluate::evaluate(&market, protocol, Period::InSample)?;
        println!(
            "In-sample period only (dates the paper already covered). Use --final for the rest."
        );
        print!("{}", report::strategies(&results));
        return Ok(());
    }
    let commit = project.require_committed()?;
    let results = evaluate::evaluate(&market, protocol, Period::OutOfSample)?;
    print!("{}", report::strategies(&results));
    let summary: Map<String, Value> = results
        .iter()
        .map(|r| {
            let value =
                json!({"net_sharpe": r.net.sharpe, "holm_p": r.holm_p, "approved": r.approved});
            (r.id.clone(), value)
        })
        .collect();
    project.save("strategies", &results)?;
    let run = project.log("strategies --final", &commit, summary.into())?;
    println!("\nRecorded as run {run} in data/research/ledger.jsonl");
    Ok(())
}

fn targets(project: &Project, protocol: &Protocol) -> Result<()> {
    let market = Market::load(&project.panels())?;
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

/// Raw series only, no performance: the independent implementation is compared
/// on these without anyone seeing an out-of-sample result.
fn series(project: &Project, protocol: &Protocol, file: &str) -> Result<()> {
    let market = Market::load(&project.panels())?;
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
                "benchmark_gross": runs.benchmark_gross.map(|r| r.returns),
                "benchmark_net": runs.benchmark_net.map(|r| r.returns),
                "decisions": decisions,
            }),
        );
    }
    let data = FrenchData::load(&project.panels())?;
    out.insert(
        "papers".into(),
        json!(papers::evaluate(&data, protocol, true)?),
    );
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
    let sharpes: Vec<f64> = x.trials.iter().map(|t| sharpe::sharpe(t)).collect();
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
            "holm": basic::holm(&x.p_values),
            "max_drawdown": basic::max_drawdown(&x.a),
            "annual_growth": basic::annual_growth(&x.a, 252.0),
            "probabilistic_sharpe": sharpe::probabilistic_sharpe(&x.a, 0.01),
            "expected_maximum_sharpe": sharpe::expected_maximum_sharpe(1.0, x.trials.len()),
            "deflated_sharpe": sharpe::deflated_sharpe(&x.a, &sharpes),
            "minimum_track_record": sharpe::minimum_track_record(&x.a, 0.05),
            "bootstrap_interval": interval,
            "overfitting": overfitting::overfitting_probability(&x.trials, x.blocks),
        })
    );
    Ok(())
}
