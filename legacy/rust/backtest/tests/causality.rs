//! No strategy of the protocol may react to anything that has not happened yet.

mod support;

use backtest::engine::{simulate, Run};
use backtest::market::Market;
use support::{protocol, protocol_market};

const SESSIONS: usize = 1900;

fn run(market: &Market, id: &str) -> Run {
    let protocol = protocol();
    let strategy = protocol.build(market, id).unwrap();
    let costs = protocol.retail_costs(market).unwrap();
    simulate(market, strategy.as_ref(), &costs).unwrap()
}

fn assert_same_past(id: &str, full: &Run, other: &Run, cut: usize) {
    for (name, a, b) in [
        ("returns", &full.returns, &other.returns),
        ("exposure", &full.gross, &other.gross),
    ] {
        // Exact equality: the past must not move by a single bit.
        let first = (0..=cut).find(|&s| a[s] != b[s]);
        assert_eq!(first, None, "{id}: {name} changed before session {cut}");
    }
    let known = |run: &Run| -> Vec<(usize, Vec<f64>)> {
        run.decisions
            .iter()
            .filter(|(s, _)| *s <= cut)
            .cloned()
            .collect()
    };
    let decisions = known(full);
    assert!(decisions == known(other), "{id}: a past decision changed");
    assert!(
        !decisions.is_empty(),
        "{id}: never decided, the test is empty"
    );
}

#[test]
fn replacing_the_future_changes_nothing_in_the_past() {
    let market = protocol_market(SESSIONS, 11);
    for cut in [1600, 1753, 1880] {
        // After the cut, every ETF repeats early sessions with the sign flipped.
        let rows: Vec<usize> = (0..SESSIONS)
            .map(|s| if s <= cut { s } else { s - cut })
            .collect();
        let changed = market.resample(&rows, |_, r| r).unwrap();
        for spec in protocol().strategy {
            let (full, other) = (run(&market, &spec.id), run(&changed, &spec.id));
            assert_same_past(&spec.id, &full, &other, cut);
        }
    }
}

#[test]
fn removing_the_future_changes_nothing_in_the_past() {
    let market = protocol_market(SESSIONS, 12);
    for sessions in [1601, 1754] {
        let rows: Vec<usize> = (0..sessions).collect();
        let short = market.resample(&rows, |_, r| r).unwrap();
        for spec in protocol().strategy {
            let (full, other) = (run(&market, &spec.id), run(&short, &spec.id));
            assert_same_past(&spec.id, &full, &other, sessions - 1);
        }
    }
}

#[test]
fn the_long_short_strategies_really_hold_both_sides() {
    let market = protocol_market(SESSIONS, 13);
    for id in [
        "trend",
        "sector_momentum",
        "country_reversal",
        "value_minus_growth",
        "style_mix",
    ] {
        let run = run(&market, id);
        let (_, weights) = run.decisions.last().unwrap();
        assert!(weights.iter().any(|w| *w > 0.01), "{id} has no long");
        assert!(weights.iter().any(|w| *w < -0.01), "{id} has no short");
        let gross: f64 = weights.iter().map(|w| w.abs()).sum();
        assert!(gross <= 2.0 + 1e-9, "{id} exceeds the exposure limit");
    }
}
