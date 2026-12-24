//! Synthetic markets whose every return is a known function of (seed, asset, session).
#![allow(dead_code)]

use backtest::calendar::next_session;
use backtest::market::Market;
use backtest::protocol::Protocol;
use chrono::NaiveDate;
use rand::{Rng, SeedableRng};
use rand_chacha::ChaCha8Rng;
use std::path::Path;

pub fn first_day() -> NaiveDate {
    NaiveDate::from_ymd_opt(2024, 1, 2).unwrap()
}

pub fn dates(n: usize) -> Vec<NaiveDate> {
    std::iter::successors(Some(first_day()), |d| Some(next_session(*d)))
        .take(n)
        .collect()
}

/// Position of a date in a synthetic market.
pub fn session(date: NaiveDate) -> Option<usize> {
    let mut day = first_day();
    for k in 0..20_000 {
        if day == date {
            return Some(k);
        }
        day = next_session(day);
    }
    None
}

fn draw(seed: u64, asset: usize, session: usize, leg: u64) -> f64 {
    let key = seed << 48 ^ (asset as u64) << 32 ^ (session as u64) << 2 ^ leg;
    let mut rng = ChaCha8Rng::seed_from_u64(key);
    // Sum of uniforms: bell-shaped, bounded, mean zero.
    (0..6).map(|_| rng.random::<f64>() - 0.5).sum::<f64>() / 0.5f64.sqrt()
}

pub fn overnight(seed: u64, asset: usize, session: usize) -> f64 {
    if session == 0 {
        0.0
    } else {
        0.004 * draw(seed, asset, session, 0)
    }
}

pub fn intraday(seed: u64, asset: usize, session: usize) -> f64 {
    if session == 0 {
        0.0
    } else {
        0.008 * draw(seed, asset, session, 1)
    }
}

pub fn bill(session: usize) -> f64 {
    if session == 0 {
        0.0
    } else {
        1e-4
    }
}

fn build(n: usize, symbols: Vec<String>, seed: u64, bills: impl Fn(usize) -> f64) -> Market {
    let column = |f: fn(u64, usize, usize) -> f64| -> Vec<Vec<f64>> {
        (0..symbols.len())
            .map(|a| (0..n).map(|s| f(seed, a, s)).collect())
            .collect()
    };
    let volume = vec![vec![1.0; n]; symbols.len()];
    Market::new(
        dates(n),
        symbols.clone(),
        column(overnight),
        column(intraday),
        volume,
        (0..n).map(bills).collect(),
    )
    .unwrap()
}

pub fn market(n: usize, seed: u64) -> Market {
    build(n, (0..6).map(|a| format!("A{a}")).collect(), seed, bill)
}

/// No drift and no T-bill return: any profit is luck or a leak.
pub fn noise(n: usize, seed: u64) -> Market {
    build(n, (0..6).map(|a| format!("A{a}")).collect(), seed, |_| 0.0)
}

pub fn protocol() -> Protocol {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../config/research/protocol.toml");
    Protocol::read(&path).unwrap()
}

/// A synthetic market with every ETF of the protocol.
pub fn protocol_market(n: usize, seed: u64) -> Market {
    let u = protocol().universe;
    let mut symbols: Vec<String> = [u.macro_, u.sectors, u.countries].concat();
    symbols.extend(["IWD", "IWF", "IWB", "PRF"].map(String::from));
    build(n, symbols, seed, bill)
}

/// A protocol market where each ETF moves by a chosen amount every session, plus
/// noise far too small to change any ranking.
pub fn drifting(n: usize, drift: impl Fn(&str, usize) -> f64) -> Market {
    let reference = protocol_market(n, 1);
    let symbols = reference.symbols().to_vec();
    let intraday = symbols
        .iter()
        .enumerate()
        .map(|(a, symbol)| {
            (0..n)
                .map(|s| drift(symbol, s) + 1e-3 * intraday(1, a, s))
                .collect()
        })
        .collect();
    Market::new(
        dates(n),
        symbols.clone(),
        vec![vec![0.0; n]; symbols.len()],
        intraday,
        vec![vec![1.0; n]; symbols.len()],
        (0..n).map(bill).collect(),
    )
    .unwrap()
}

pub fn small_market(
    overnight: [[f64; 4]; 2],
    intraday: [[f64; 4]; 2],
    volume: [[f64; 4]; 2],
    bills: [f64; 4],
) -> Market {
    let columns = |x: [[f64; 4]; 2]| x.iter().map(|c| c.to_vec()).collect::<Vec<_>>();
    Market::new(
        dates(4),
        vec!["LONG".into(), "SHORT".into()],
        columns(overnight),
        columns(intraday),
        columns(volume),
        bills.to_vec(),
    )
    .unwrap()
}
