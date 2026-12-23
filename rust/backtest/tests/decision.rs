//! The decision rule: which run, which dates and which conditions lead to a verdict.

mod support;

use backtest::evaluate::{
    decide, evaluate, judge, run_strategy, Evidence, Period, StrategyResult, Verdict,
};
use backtest::market::Market;
use backtest::papers::{self, FrenchData};
use backtest::protocol::Protocol;
use backtest::stats::basic::{mean, mean_test, Test};
use backtest::table::Table;
use support::{bill, protocol, protocol_market};

/// Five years of synthetic sessions from 2024 on, long enough for every rule.
fn setup(from: &str) -> (Market, Protocol) {
    let mut protocol = protocol();
    protocol.statistics.bootstrap_samples = 50;
    for spec in &mut protocol.strategy {
        spec.out_of_sample_from = from.into();
    }
    (protocol_market(2600, 21), protocol)
}

fn find<'a>(results: &'a [StrategyResult], id: &str) -> &'a StrategyResult {
    results.iter().find(|r| r.id == id).unwrap()
}

#[test]
fn verdicts_use_net_returns_from_the_first_out_of_sample_session_on() {
    let (market, protocol) = setup("2030-11");
    let results = evaluate(&market, &protocol, Period::OutOfSample).unwrap();
    assert_eq!(results.len(), protocol.strategy.len());
    for (result, spec) in results.iter().zip(&protocol.strategy) {
        assert_eq!(result.from, "2030-11-01", "{}", spec.id);
        assert_eq!(result.to, market.dates().last().unwrap().to_string());
    }
    let start = market
        .dates()
        .iter()
        .position(|d| d.to_string() == "2030-11-01")
        .unwrap();
    let spec = &protocol.strategy[1];
    let runs = run_strategy(&market, &protocol, spec).unwrap();
    let excess = |returns: &[f64]| -> Vec<f64> {
        (start..market.sessions())
            .map(|s| returns[s] - bill(s))
            .collect()
    };
    let result = find(&results, &spec.id);
    let (net, gross) = (
        mean_test(&excess(&runs.net.returns)),
        mean_test(&excess(&runs.gross.returns)),
    );
    assert_eq!(result.test.estimate, net.estimate);
    assert_eq!(result.test.t, net.t);
    assert_eq!(result.gross_test.estimate, gross.estimate);
    assert!(net.estimate < gross.estimate, "costs must hurt");
    assert!(result.verdict.is_none(), "evaluating is not deciding");
}

#[test]
fn the_in_sample_period_ends_where_the_other_begins() {
    let (market, protocol) = setup("2030-11");
    let results = evaluate(&market, &protocol, Period::InSample).unwrap();
    assert!(!results.is_empty());
    for result in &results {
        assert_eq!(result.to, "2030-10-31");
        assert!(result.verdict.is_none());
    }
}

#[test]
fn costs_are_ordered_and_only_shorts_feel_the_borrow_fee() {
    let (market, protocol) = setup("2030-11");
    let results = evaluate(&market, &protocol, Period::OutOfSample).unwrap();
    // The index fund is bought once, before this period, and pays nothing in it.
    for r in results.iter().filter(|r| r.id != "fundamental_index") {
        assert!(r.net.annual_excess < r.gross.annual_excess, "{}", r.id);
        assert!(r.stressed.annual_excess < r.net.annual_excess, "{}", r.id);
    }
    // Sector funds normally cost less to borrow than the stress fee.
    let sectors = find(&results, "sector_momentum");
    assert!(sectors.expensive_borrow.annual_excess < sectors.net.annual_excess);
    // Country funds already pay it, and the others are never short.
    for id in ["country_reversal", "moving_average", "turn_of_month"] {
        let r = find(&results, id);
        assert_eq!(
            r.expensive_borrow.annual_excess, r.net.annual_excess,
            "{id}"
        );
    }
}

/// A series with the wanted t-statistic, up to the autocorrelation correction.
fn series(t: f64) -> Vec<f64> {
    let n = 2500;
    let noise: Vec<f64> = (0..n)
        .map(|i| (i as f64 * 1.3).sin() + (i as f64 * 0.37).cos())
        .collect();
    let level = mean(&noise);
    noise
        .iter()
        .map(|x| x - level + t / (n as f64).sqrt())
        .collect()
}

/// Nothing to see in any strategy except the first one.
fn verdict(p: f64, t: f64, excess: f64, drag: f64, earlier: usize) -> Verdict {
    let protocol = protocol();
    let mut evidence: Vec<Evidence> = protocol
        .strategy
        .iter()
        .map(|_| Evidence {
            test: Test::new(0.0, 1.0, 2500),
            series: series(0.0),
            excess: 0.0,
            drag: 0.0,
        })
        .collect();
    evidence[0] = Evidence {
        test: Test {
            p_one_sided: p,
            ..Test::new(t, 1.0, 2500)
        },
        series: series(t),
        excess,
        drag,
    };
    judge(&protocol, &evidence, earlier).remove(0)
}

#[test]
fn approval_needs_all_three_conditions() {
    let good = verdict(1e-6, 6.0, 1e-4, 0.0, 0);
    assert!(good.approved && good.holm_p < 1e-5 && good.deflated_sharpe > 0.99);
    let weak_sharpe = verdict(1e-6, 2.0, 1e-4, 0.0, 0);
    assert!(weak_sharpe.holm_p < 0.05 && !weak_sharpe.approved);
    let weak_test = verdict(0.02, 6.0, 1e-4, 0.0, 0);
    assert!(weak_test.deflated_sharpe > 0.95 && !weak_test.approved);
    // Beating a benchmark that did even worse is not enough.
    let loses_to_cash = verdict(1e-6, 6.0, -1e-6, 0.0, 0);
    assert!(loses_to_cash.deflated_sharpe > 0.99 && !loses_to_cash.approved);
}

#[test]
fn earlier_tests_make_the_same_evidence_worth_less() {
    let first = verdict(1e-6, 6.0, 1e-4, 0.0, 0);
    let again = verdict(1e-6, 6.0, 1e-4, 0.0, 18);
    assert!((again.holm_p / first.holm_p - 3.0).abs() < 1e-9);
    assert!(again.deflated_sharpe < first.deflated_sharpe);
    assert!(again.power < first.power);
}

#[test]
fn costs_lower_the_power() {
    let free = verdict(0.5, 0.0, 0.0, 0.0, 0);
    let costly = verdict(0.5, 0.0, 0.0, 0.5, 0);
    assert!(costly.power < free.power && costly.power_half < free.power_half);
    // The cost is subtracted in full, the published effect is halved.
    let normal = |x: f64| backtest::stats::basic::normal_quantile(x);
    let shift = |v: &Verdict, w: &Verdict, pick: fn(&Verdict) -> Option<f64>| {
        normal(pick(v).unwrap()) - normal(pick(w).unwrap())
    };
    assert!((shift(&free, &costly, |v| v.power) - 0.5).abs() < 1e-6);
    assert!((shift(&free, &costly, |v| v.power_half) - 0.5).abs() < 1e-6);
}

#[test]
fn power_answers_for_the_published_effect() {
    let (market, protocol) = setup("2030-11");
    let mut results = evaluate(&market, &protocol, Period::OutOfSample).unwrap();
    decide(&mut results, &protocol, 0).unwrap();
    let power = |id: &str| find(&results, id).verdict.as_ref().unwrap().power;
    // Under four years of data: a Sharpe ratio of 0.32 is hopeless, 1.0 is better.
    assert!(power("country_reversal").unwrap() < power("trend").unwrap());
    assert_eq!(power("style_mix"), None);
    for r in &results {
        let v = r.verdict.as_ref().unwrap();
        assert!(v.power_half <= v.power, "{}", r.id);
    }
    results.pop();
    assert!(
        decide(&mut results, &protocol, 0).is_err(),
        "a missing strategy"
    );
}

/// Monthly and daily tables from 1926 to 2026 in which every portfolio earns a
/// constant spread plus a small wave.
fn french() -> FrenchData {
    let protocol = protocol();
    let mut names = vec!["mkt_rf".to_string(), "rf".to_string()];
    for paper in &protocol.paper {
        names.push(paper.long.clone());
        names.extend(
            [
                &paper.short,
                &paper.investable_long,
                &paper.investable_short,
            ]
            .into_iter()
            .flatten()
            .cloned(),
        );
    }
    names.sort();
    names.dedup();
    let mut monthly = format!("date,{}\n", names.join(","));
    let mut industries = String::from("date");
    let mut daily = String::from("date,mkt_rf,rf\n");
    (0..17).for_each(|k| industries += &format!(",i{k}"));
    industries += "\n";
    let mut day = chrono::NaiveDate::from_ymd_opt(1926, 7, 1).unwrap();
    let end = chrono::NaiveDate::from_ymd_opt(2026, 10, 31).unwrap();
    let mut k = 0.0f64;
    while day <= end {
        let next = backtest::calendar::next_session(day);
        k += 1.0;
        daily += &format!("{day},{},0.0001\n", 0.0004 + 0.01 * (k * 1.1).sin());
        if backtest::calendar::is_last_session_of_month(day) {
            monthly += &day.to_string();
            for (c, name) in names.iter().enumerate() {
                let (level, wave) = match name.as_str() {
                    "rf" => (0.002, 0.0),
                    "mkt_rf" => (0.003, 0.05), // crosses its moving average often
                    _ => (0.001 * c as f64, 0.02),
                };
                let phase = k * (1.0 + c as f64 / 7.0);
                monthly += &format!(",{}", level + wave * phase.sin());
            }
            monthly += "\n";
            industries += &day.to_string();
            (0..17).for_each(|c| {
                industries += &format!(",{}", 0.03 * (k * (1.0 + c as f64 / 5.0)).cos());
            });
            industries += "\n";
        }
        day = next;
    }
    FrenchData {
        monthly: Table::parse(&monthly).unwrap(),
        industries: Table::parse(&industries).unwrap(),
        daily: Table::parse(&daily).unwrap(),
    }
}

#[test]
fn papers_survive_on_the_tradable_version_after_costs() {
    let (data, protocol) = (french(), protocol());
    let hidden = papers::evaluate(&data, &protocol, false).unwrap();
    assert_eq!(hidden.len(), protocol.paper.len() + 4);
    assert!(hidden.iter().all(|r| r.after_sample.is_none()));
    let mut results = papers::evaluate(&data, &protocol, true).unwrap();
    papers::decide(&mut results, &protocol, 0).unwrap();

    for (result, paper) in results.iter().zip(&protocol.paper) {
        let after = result.after_sample.as_ref().unwrap();
        let from = papers::parse_month(&paper.in_sample[1]).unwrap() + 1;
        let long = paper.investable_long.as_ref().unwrap_or(&paper.long);
        let short = paper.investable_short.as_ref().or(paper.short.as_ref());
        let net: Vec<f64> = (0..data.monthly.dates.len())
            .filter(|&i| backtest::monthly::month_number(data.monthly.dates[i]) >= from)
            .map(|i| {
                let leg = |name: &String| data.monthly.column(name).unwrap()[i];
                leg(long) - short.map_or(0.0, leg) - paper.cost_pct_month / 100.0
            })
            .collect();
        let expected = mean_test(&net);
        let tested = after.tradable;
        assert!((tested.estimate - expected.estimate * 100.0).abs() < 1e-12);
        assert!((tested.t - expected.t).abs() < 1e-9, "{}", paper.id);
        let verdict = result.verdict.as_ref().unwrap();
        assert_eq!(verdict.survives_costs, verdict.tradable_p < 0.05);
        assert!(verdict.tradable_p >= tested.p_one_sided);
        assert!(verdict.effect_p >= after.test.p_one_sided);
    }
    // Every rule of our own pays for its trades, in and after the sample.
    for result in &results[protocol.paper.len()..] {
        let after = result.after_sample.as_ref().unwrap();
        for window in [&result.in_sample, after] {
            assert!(
                window.tradable.estimate < window.test.estimate,
                "{} trades for free",
                result.id
            );
        }
    }
}

#[test]
fn earlier_papers_raise_both_adjusted_p_values_and_lower_the_power() {
    let (data, protocol) = (french(), protocol());
    let verdicts = |earlier: usize| -> Vec<papers::Verdict> {
        let mut results = papers::evaluate(&data, &protocol, true).unwrap();
        papers::decide(&mut results, &protocol, earlier).unwrap();
        results.into_iter().map(|r| r.verdict.unwrap()).collect()
    };
    let (first, second) = (verdicts(0), verdicts(14));
    let smallest = |pick: fn(&papers::Verdict) -> f64, from: &[papers::Verdict]| {
        from.iter().map(pick).fold(1.0, f64::min)
    };
    // Fourteen papers now and fourteen before: the best p-value counts double.
    let effect: fn(&papers::Verdict) -> f64 = |v| v.effect_p;
    for pick in [effect, |v| v.tradable_p] {
        let (now, later) = (smallest(pick, &first), smallest(pick, &second));
        assert!(
            now > 0.0 && (later / now - 2.0).abs() < 1e-9,
            "{now} {later}"
        );
    }
    assert!(first.iter().zip(&second).all(|(a, b)| b.power <= a.power));
    assert!(first.iter().zip(&second).any(|(a, b)| b.power < a.power));
}

#[test]
fn turn_of_month_pays_one_round_trip_per_window() {
    let (data, protocol) = (french(), protocol());
    let results = papers::evaluate(&data, &protocol, false).unwrap();
    let window = &results.last().unwrap().in_sample;
    // About 4 of 21 sessions: 10 basis points over 4 days, divided by 1 - 4/21.
    let paid = window.test.estimate - window.tradable.estimate;
    assert!((paid - 0.0309).abs() < 0.0003, "{paid}");
    assert_eq!(window.test.std_error, window.tradable.std_error);
}
