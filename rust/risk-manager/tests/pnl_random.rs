//! Randomised comparison of the tracker with an independent cash ledger:
//! `equity change = realized + unrealized - fees`.

mod support;

use common::types::{Price, Side};
use risk_manager::PnLTracker;
use std::collections::HashMap;
use support::trade;

/// xorshift64*: deterministic, so any failure is reproducible from its seed.
struct Rng(u64);

impl Rng {
    fn below(&mut self, n: u64) -> u64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) % n
    }
}

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() <= 1e-6 * (1.0 + a.abs().max(b.abs()))
}

#[test]
fn random_fill_sequences_match_an_independent_ledger() {
    const SYMBOLS: [&str; 3] = ["A", "B", "C"];
    for seed in 1..=500_u64 {
        let mut rng = Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15));
        let mut tracker = PnLTracker::new();
        // Ledger: cash, fees and holdings in integer tenths of a share.
        let (mut cash, mut fees) = (0.0_f64, 0.0_f64);
        let mut tenths = [0_i64; 3];
        let mut marks: HashMap<String, Price> = SYMBOLS
            .iter()
            .map(|s| (s.to_string(), Price(100.0)))
            .collect();

        for step in 0..200 {
            let i = rng.below(3) as usize;
            let price = 50.0 + rng.below(10_000) as f64 / 100.0;
            // Often trade exactly the holding, to exercise full closes.
            let (delta, side) = if tenths[i] != 0 && rng.below(5) == 0 {
                let side = if tenths[i] > 0 { Side::Ask } else { Side::Bid };
                (-tenths[i], side)
            } else {
                let size = 1 + rng.below(50) as i64;
                if rng.below(2) == 0 {
                    (size, Side::Bid)
                } else {
                    (-size, Side::Ask)
                }
            };
            let qty = delta.abs() as f64 / 10.0;
            let fee = rng.below(100) as f64 / 100.0;
            tenths[i] += delta;
            cash -= delta as f64 / 10.0 * price;
            fees += fee;
            marks.insert(SYMBOLS[i].to_string(), Price(price));
            let fill = trade(SYMBOLS[i], side, qty, price);
            assert!(tracker
                .update_with_trade_and_fee(SYMBOLS[i], &fill, fee)
                .is_ok());

            let mut equity = cash - fees;
            for (symbol, &held) in SYMBOLS.iter().zip(&tenths) {
                equity += held as f64 / 10.0 * marks[*symbol].0;
                let tracked = tracker.get_position(symbol).map_or(0.0, |p| {
                    let sign = if p.side == Side::Bid { 1.0 } else { -1.0 };
                    sign * p.quantity.0
                });
                assert!(
                    close(tracked, held as f64 / 10.0),
                    "seed {seed} step {step}: {symbol} holds {tracked}, ledger {held}/10"
                );
                assert_eq!(held == 0, tracker.get_position(symbol).is_none());
            }
            let model = tracker.get_realized_pnl() + tracker.get_unrealized_pnl(&marks)
                - tracker.get_total_fees();
            assert!(
                close(equity, model),
                "seed {seed} step {step}: equity {equity} != {model}"
            );
            assert!(close(tracker.get_total_fees(), fees));
        }
    }
}

#[test]
fn realized_pnl_alone_equals_equity_once_flat() {
    let mut tracker = PnLTracker::new();
    let fills = [
        (Side::Ask, 3.0, 50.0),
        (Side::Ask, 1.0, 70.0),
        (Side::Bid, 6.0, 40.0),
        (Side::Ask, 2.0, 45.0),
    ];
    let mut cash = 0.0;
    for (side, qty, price) in fills {
        cash += if side == Side::Ask {
            qty * price
        } else {
            -qty * price
        };
        assert!(tracker
            .update_with_trade("X", &trade("X", side, qty, price))
            .is_ok());
    }
    assert!(tracker.get_position("X").is_none());
    assert!(close(tracker.get_realized_pnl(), cash));
}
