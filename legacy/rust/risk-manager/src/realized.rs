//! Turns cumulative per-position realized P&L into increments.

use std::collections::HashMap;

#[derive(Default)]
pub(crate) struct RealizedBaselines {
    /// (last cumulative value, position still open)
    seen: HashMap<String, (f64, bool)>,
}

impl RealizedBaselines {
    /// Record the latest cumulative value and return what has not been booked
    /// yet. A position opened after a flat one starts again from zero.
    pub(crate) fn delta(&mut self, symbol: &str, realized: f64, open: bool) -> f64 {
        let baseline = match self.seen.get(symbol) {
            Some(&(_, false)) if open => 0.0,
            Some(&(value, _)) => value,
            None => 0.0,
        };
        self.seen.insert(symbol.to_string(), (realized, open));
        realized - baseline
    }
}
