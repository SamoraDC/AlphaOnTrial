//! Each rule must take the side its paper takes. A sign error would survive every
//! causality test, so these markets have an obvious right answer.

mod support;

use backtest::calendar::{is_last_session_of_month, session_of_month};
use backtest::engine::{simulate, Costs, Run};
use backtest::market::Market;
use support::{drifting, protocol};

fn last_weights(market: &Market, id: &str) -> (Run, Vec<f64>) {
    let strategy = protocol().build(market, id).unwrap();
    let run = simulate(market, strategy.as_ref(), &Costs::none(market.assets())).unwrap();
    let weights = run.decisions.last().unwrap().1.clone();
    (run, weights)
}

fn weight(market: &Market, weights: &[f64], symbol: &str) -> f64 {
    weights[market.asset(symbol).unwrap()]
}

/// Later symbols of a group drift up more: the last three win, the first three lose.
fn ranked(symbol: &str, group: &[String]) -> f64 {
    let place = group.iter().position(|s| s == symbol);
    place.map_or(0.0, |k| (k as f64 - group.len() as f64 / 2.0) * 1e-4)
}

#[test]
fn sector_momentum_buys_winners_and_shorts_losers() {
    let sectors = protocol().universe.sectors;
    let market = drifting(400, |s, _| ranked(s, &sectors));
    let (run, weights) = last_weights(&market, "sector_momentum");
    for (k, symbol) in sectors.iter().enumerate() {
        let expected = match k {
            0..=2 => -1.0 / 3.0,
            6..=8 => 1.0 / 3.0,
            _ => 0.0,
        };
        assert!(
            (weight(&market, &weights, symbol) - expected).abs() < 1e-12,
            "{symbol}"
        );
    }
    assert!(
        run.returns.iter().sum::<f64>() > 0.0,
        "a persistent trend pays"
    );
}

#[test]
fn country_reversal_buys_losers_and_shorts_winners() {
    let countries = protocol().universe.countries;
    let market = drifting(1700, |s, _| ranked(s, &countries));
    let (_, weights) = last_weights(&market, "country_reversal");
    for (k, symbol) in countries.iter().enumerate() {
        let expected = match k {
            0..=2 => 1.0 / 3.0,
            14..=16 => -1.0 / 3.0,
            _ => 0.0,
        };
        assert!(
            (weight(&market, &weights, symbol) - expected).abs() < 1e-12,
            "{symbol}"
        );
    }
}

#[test]
fn trend_follows_the_sign_and_sizes_by_inverse_volatility() {
    // Bonds rise and alternate by 0.2%, equities fall and alternate by 2%.
    let market = drifting(400, |s, day| {
        let wave = if day % 2 == 0 { 1.0 } else { -1.0 };
        match s {
            "IEF" => 5e-4 + 0.002 * wave,
            "SPY" => -5e-4 + 0.02 * wave,
            _ => 5e-4 + 0.01 * wave,
        }
    });
    let (_, weights) = last_weights(&market, "trend");
    let (bond, stock) = (
        weight(&market, &weights, "IEF"),
        weight(&market, &weights, "SPY"),
    );
    assert!(bond > 0.0 && stock < 0.0);
    assert!(
        (bond / -stock / 10.0 - 1.0).abs() < 0.02,
        "ten times calmer, ten times larger"
    );
    let gross: f64 = weights.iter().map(|w| w.abs()).sum();
    assert!((gross - 2.0).abs() < 1e-9, "the exposure limit binds here");
}

#[test]
fn moving_average_leaves_falling_assets() {
    let market = drifting(300, |s, _| if s == "SPY" { -1e-3 } else { 1e-3 });
    let (_, weights) = last_weights(&market, "moving_average");
    assert_eq!(weight(&market, &weights, "SPY"), 0.0);
    for symbol in ["EFA", "IEF", "DBC", "VNQ"] {
        assert_eq!(weight(&market, &weights, symbol), 0.2);
    }
}

#[test]
fn volatility_managed_steps_back_after_a_turbulent_month() {
    // Same wave every day, five times larger in the last 25 sessions.
    let turbulent = |from: usize| {
        drifting(700, move |s, day| {
            let size = if day >= from { 0.05 } else { 0.01 };
            let wave = if day % 2 == 0 { size } else { -size };
            if s == "SPY" {
                wave
            } else {
                0.0
            }
        })
    };
    let calm = turbulent(usize::MAX);
    let (_, normal) = last_weights(&calm, "volatility_managed");
    let storm = turbulent(660);
    let (_, reduced) = last_weights(&storm, "volatility_managed");
    assert!((weight(&calm, &normal, "SPY") - 1.0).abs() < 0.2);
    assert!(weight(&storm, &reduced, "SPY") < 0.2);
}

#[test]
fn turn_of_month_is_invested_only_in_its_window() {
    let market = drifting(200, |_, _| 0.0);
    let (run, _) = last_weights(&market, "turn_of_month");
    for s in run.start..market.sessions() {
        let date = market.dates()[s];
        // Exposure is measured at the close; the exit fills at the next open.
        let expected = is_last_session_of_month(date) || session_of_month(date) <= 3;
        assert_eq!(run.gross[s] > 0.5, expected, "{date}");
    }
}

#[test]
fn value_minus_growth_and_the_mix() {
    let market = drifting(1700, |_, _| 1e-4);
    let (_, weights) = last_weights(&market, "value_minus_growth");
    assert_eq!(weight(&market, &weights, "IWD"), 1.0);
    assert_eq!(weight(&market, &weights, "IWF"), -1.0);
    let (_, mix) = last_weights(&market, "style_mix");
    let parts = [
        "trend",
        "sector_momentum",
        "country_reversal",
        "value_minus_growth",
    ]
    .map(|id| last_weights(&market, id).1);
    for (asset, w) in mix.iter().enumerate() {
        let mean = parts.iter().map(|p| p[asset]).sum::<f64>() / 4.0;
        assert!((w - mean).abs() < 1e-12);
    }
}
