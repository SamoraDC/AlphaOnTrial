//! The simulator against hand arithmetic, and against attempts to cheat.

mod support;

use backtest::engine::{simulate, Costs};
use backtest::market::View;
use backtest::stats::basic::{mean_test, normal_quantile};
use backtest::strategies::Strategy;
use support::{market, noise, small_market};

/// Holds the given weights from one decision at the first session.
struct Once(Vec<f64>);

impl Strategy for Once {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        view.bills_between(0, 0)
            .filter(|_| view.returns(0, 2).is_none())
            .map(|_| self.0.clone())
    }
}

#[test]
fn matches_hand_arithmetic_with_a_long_and_a_short() {
    // Four consecutive days, T-bill 1 bp a day, 10 bp to trade, 1 bp a day to borrow.
    let market = small_market(
        [[0.0, 0.01, 0.0, 0.0], [0.0, -0.01, 0.02, 0.0]],
        [[0.0, 0.02, -0.01, 0.03], [0.0, 0.01, 0.0, -0.02]],
        [[1.0; 4], [1.0; 4]],
        [0.0, 1e-4, 1e-4, 1e-4],
    );
    let costs = Costs {
        one_way: vec![1e-3; 2],
        borrow: vec![0.0365; 2],
        cash_spread: 0.0,
        margin_spread: 0.0,
        short_proceeds_earn_interest: false,
    };
    let run = simulate(&market, &Once(vec![0.6, -0.4]), &costs).unwrap();
    let mut equity = 1.0;
    // Worked by hand; see the comments for the first day.
    //   cash 1.0001; buy 0.606 and sell 0.396 at the open, cost 0.001002
    //   close: long 0.61812, short 0.39996, cash 0.789098
    let expected = [1.0, 1.007258, 0.9930765178, 1.01959118365178];
    for (session, wanted) in expected.iter().enumerate() {
        equity *= 1.0 + run.returns[session];
        assert!((equity - wanted).abs() < 1e-12, "{session}: {equity}");
    }
    assert_eq!(run.start, 1);
    assert!((run.trading_cost[1] - 0.001002).abs() < 1e-15);
    assert!((run.turnover[1] - 1.002).abs() < 1e-12);
}

#[test]
fn an_order_waits_for_a_session_with_volume() {
    let market = small_market(
        [[0.0, 0.01, 0.01, 0.01], [0.0; 4]],
        [[0.0, 0.10, 0.10, 0.10], [0.0; 4]],
        [[1.0, 0.0, 1.0, 1.0], [1.0; 4]],
        [0.0; 4],
    );
    let run = simulate(&market, &Once(vec![1.0, 0.0]), &Costs::none(2)).unwrap();
    assert_eq!(run.returns[1], 0.0, "nothing traded without volume");
    assert_eq!(run.start, 2);
    // Shares were ordered at the first close: the position is worth more than the
    // cash by now, and earns only what follows the second open.
    let shares = 1.01 * 1.10 * 1.01;
    assert!((run.returns[2] - shares * 0.10).abs() < 1e-12);
}

#[test]
fn a_dollar_neutral_book_earns_bills_plus_the_spread_without_costs() {
    let market = market(400, 5);
    let run = simulate(
        &market,
        &Once(weights(&market)),
        &Costs::none(market.assets()),
    )
    .unwrap();
    // Rebuild the same path from raw returns, independently of the engine.
    let mut value = weights(&market);
    let mut cash = 1.0;
    let mut equity = 1.0;
    let mut path = 1.0;
    for s in 1..market.sessions() {
        cash *= 1.0 + support::bill(s);
        for (a, v) in value.iter_mut().enumerate() {
            *v *= 1.0 + support::overnight(5, a, s);
            if s == 1 {
                cash -= *v;
            }
            *v *= 1.0 + support::intraday(5, a, s);
        }
        let next = cash + value.iter().sum::<f64>();
        path *= 1.0 + run.returns[s];
        assert!((path / next - 1.0).abs() < 1e-10, "session {s}");
        assert!((run.returns[s] - (next / equity - 1.0)).abs() < 1e-12);
        equity = next;
    }
}

fn weights(market: &backtest::market::Market) -> Vec<f64> {
    (0..market.assets())
        .map(|a| if a % 2 == 0 { 0.1 } else { -0.1 })
        .collect()
}

#[test]
fn higher_costs_never_help() {
    let market = market(600, 6);
    let costs = Costs {
        one_way: vec![5e-4; market.assets()],
        borrow: vec![0.01; market.assets()],
        cash_spread: 0.005,
        margin_spread: 0.025,
        short_proceeds_earn_interest: false,
    };
    let last = |factor: f64| -> f64 {
        simulate(&market, &Momentum, &costs.scaled(factor))
            .unwrap()
            .returns
            .iter()
            .map(|r| r.ln_1p())
            .sum()
    };
    let levels: Vec<f64> = [0.0, 0.5, 1.0, 2.0, 4.0].map(last).to_vec();
    assert!(levels.windows(2).all(|w| w[1] < w[0]), "{levels:?}");
}

/// Buys what just rose and shorts what just fell, every day.
struct Momentum;

impl Strategy for Momentum {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        (0..view.assets())
            .map(|a| Some(view.returns(a, 1)?[0].signum() / view.assets() as f64))
            .collect()
    }
}

/// Knows tomorrow's return because it was handed the raw data from outside.
struct Oracle {
    shift: usize,
    seed: u64,
}

impl Strategy for Oracle {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        let session = support::session(view.date())? + self.shift;
        (0..view.assets())
            .map(|a| {
                let r = support::intraday(self.seed, a, session);
                Some(r.signum() / view.assets() as f64)
            })
            .collect()
    }
}

/// Today's return is known at today's close. If the simulator filled at that
/// close, or credited today's return, this strategy would look brilliant.
#[test]
fn trading_on_todays_return_earns_nothing_on_noise() {
    for seed in 1..=4 {
        let market = noise(2500, seed);
        let costs = Costs::none(market.assets());
        let honest = simulate(&market, &Momentum, &costs).unwrap();
        let t = mean_test(&honest.returns[2..]).t;
        assert!(t.abs() < normal_quantile(0.9999), "seed {seed}: t = {t}");
        // The same test has the power to see a one-session leak.
        let stale = simulate(&market, &Oracle { shift: 0, seed }, &costs).unwrap();
        assert!(mean_test(&stale.returns[2..]).t.abs() < 4.0);
        let cheat = simulate(&market, &Oracle { shift: 1, seed }, &costs).unwrap();
        assert!(mean_test(&cheat.returns[2..]).t > 20.0);
    }
}

#[test]
fn a_ruined_account_stops_the_simulation() {
    let market = small_market(
        [[0.0; 4], [0.0, 0.0, 1.5, 0.0]],
        [[0.0; 4], [0.0; 4]],
        [[1.0; 4], [1.0; 4]],
        [0.0; 4],
    );
    let error = simulate(&market, &Once(vec![0.0, -1.0]), &Costs::none(2)).unwrap_err();
    assert!(error.to_string().contains("ruined"));
}
