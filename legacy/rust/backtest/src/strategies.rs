//! Simple long/short and long-only rules taken from published papers.
//!
//! Every rule is a pure function of a [`View`]: no state, no fitted parameters.

use crate::calendar;
use crate::market::View;

pub trait Strategy: Send + Sync {
    /// Target weights as fractions of equity, one per asset, decided at the close
    /// of the view's session. `None` keeps the current holdings.
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>>;
}

/// Scale weights down so that the sum of absolute values respects the limit.
fn cap_gross(mut weights: Vec<f64>, limit: f64) -> Vec<f64> {
    let gross: f64 = weights.iter().map(|w| w.abs()).sum();
    if gross > limit {
        weights.iter_mut().for_each(|w| *w *= limit / gross);
    }
    weights
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Direction {
    /// Long past winners, short past losers (momentum).
    Winners,
    /// Long past losers, short past winners (mean reversion).
    Losers,
}

/// Rank a fixed universe on past returns; long one tail, short the other.
///
/// Jegadeesh-Titman style overlapping cohorts: the target is the average of the
/// portfolios formed at the last `holding` month ends.
pub struct CrossSectional {
    pub assets: Vec<usize>,
    pub formation: usize,
    pub holding: usize,
    pub per_side: usize,
    pub direction: Direction,
}

/// Indices ordered from the best to the worst score; ties keep their order.
pub fn rank_descending(scores: &[f64]) -> Vec<usize> {
    let mut order: Vec<usize> = (0..scores.len()).collect();
    order.sort_by(|&a, &b| scores[b].total_cmp(&scores[a]));
    order
}

impl Strategy for CrossSectional {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        if !view.is_month_end() {
            return None;
        }
        let ends = view.month_ends();
        let last = ends.len() - 1;
        last.checked_sub(self.formation + self.holding - 1)?;
        let mut weights = vec![0.0; view.assets()];
        let unit = 1.0 / (self.per_side * self.holding) as f64;
        for age in 0..self.holding {
            let (from, to) = (ends[last - age - self.formation], ends[last - age]);
            let growth: Vec<f64> = self
                .assets
                .iter()
                .map(|&asset| view.growth(asset, from, to))
                .collect::<Option<_>>()?;
            let order = rank_descending(&growth);
            let sign = match self.direction {
                Direction::Winners => 1.0,
                Direction::Losers => -1.0,
            };
            for k in 0..self.per_side {
                weights[self.assets[order[k]]] += sign * unit;
                weights[self.assets[order[order.len() - 1 - k]]] -= sign * unit;
            }
        }
        Some(weights)
    }
}

/// Long each asset with a positive past excess return, short the others, sized
/// by the inverse of its volatility.
pub struct TimeSeriesMomentum {
    pub assets: Vec<usize>,
    pub lookback: usize,
    pub asset_volatility: f64,
    pub center_of_mass: f64,
    pub window: usize,
    pub minimum_assets: usize,
    pub max_gross: f64,
}

/// Exponentially weighted volatility, annualised with 252 sessions.
pub fn ewma_volatility(returns: &[f64], center_of_mass: f64) -> f64 {
    let decay = center_of_mass / (1.0 + center_of_mass);
    let (mut weight, mut total, mut mean) = (1.0, 0.0, 0.0);
    for r in returns.iter().rev() {
        mean += weight * r;
        total += weight;
        weight *= decay;
    }
    mean /= total;
    let (mut weight, mut variance) = (1.0, 0.0);
    for r in returns.iter().rev() {
        variance += weight * (r - mean).powi(2);
        weight *= decay;
    }
    (variance / total * 252.0).sqrt()
}

impl Strategy for TimeSeriesMomentum {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        if !view.is_month_end() {
            return None;
        }
        let ends = view.month_ends();
        let last = ends.len() - 1;
        let (from, to) = (ends[last.checked_sub(self.lookback)?], ends[last]);
        let bills = view.bill_growth(from, to)?;
        let bets: Vec<(usize, f64)> = self
            .assets
            .iter()
            .filter_map(|&asset| {
                let excess = view.growth(asset, from, to)? - bills;
                let volatility =
                    ewma_volatility(view.returns(asset, self.window)?, self.center_of_mass);
                let sign = if excess > 0.0 { 1.0 } else { -1.0 };
                Some((asset, sign * self.asset_volatility / volatility))
            })
            .collect();
        if bets.len() < self.minimum_assets {
            return None;
        }
        let mut weights = vec![0.0; view.assets()];
        for &(asset, bet) in &bets {
            weights[asset] = bet / bets.len() as f64;
        }
        Some(cap_gross(weights, self.max_gross))
    }
}

/// Constant weights, rebalanced at every month end.
pub struct FixedWeights {
    pub weights: Vec<(usize, f64)>,
}

impl Strategy for FixedWeights {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        let listed = self
            .weights
            .iter()
            .all(|&(asset, _)| view.returns(asset, 1).is_some());
        if !view.is_month_end() || !listed {
            return None;
        }
        let mut target = vec![0.0; view.assets()];
        for &(asset, weight) in &self.weights {
            target[asset] = weight;
        }
        Some(target)
    }
}

/// Hold each asset while its total-return index is above its own average of the
/// last `months` month ends, today included; otherwise hold cash.
pub struct MovingAverage {
    pub assets: Vec<usize>,
    pub months: usize,
}

impl Strategy for MovingAverage {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        if !view.is_month_end() {
            return None;
        }
        let ends = view.month_ends();
        let recent = &ends[ends.len().checked_sub(self.months)?..];
        let mut weights = vec![0.0; view.assets()];
        for &asset in &self.assets {
            let levels: Vec<f64> = recent
                .iter()
                .map(|&end| view.growth(asset, recent[0], end))
                .collect::<Option<_>>()?;
            let average = levels.iter().sum::<f64>() / levels.len() as f64;
            if levels[levels.len() - 1] > average {
                weights[asset] = 1.0 / self.assets.len() as f64;
            }
        }
        Some(weights)
    }
}

/// Reduce exposure after volatile months, increase it after calm ones.
pub struct VolatilityManaged {
    pub asset: usize,
    pub minimum_months: usize,
    pub max_exposure: f64,
}

/// Sum of squared deviations from the mean.
pub fn realised_variance(returns: &[f64]) -> f64 {
    let mean = returns.iter().sum::<f64>() / returns.len() as f64;
    returns.iter().map(|r| (r - mean).powi(2)).sum()
}

impl Strategy for VolatilityManaged {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        if !view.is_month_end() {
            return None;
        }
        let variances: Vec<f64> = view
            .month_ends()
            .windows(2)
            .filter_map(|month| {
                let returns = view.returns_between(self.asset, month[0], month[1])?;
                let bills = view.bills_between(month[0], month[1])?;
                let excess: Vec<f64> = returns.iter().zip(bills).map(|(r, b)| r - b).collect();
                Some(realised_variance(&excess))
            })
            .collect();
        if variances.len() < self.minimum_months {
            return None;
        }
        let average = variances.iter().sum::<f64>() / variances.len() as f64;
        let mut weights = vec![0.0; view.assets()];
        weights[self.asset] = (average / variances[variances.len() - 1]).min(self.max_exposure);
        Some(weights)
    }
}

/// Hold one asset from the open of the last session of a month to the open that
/// follows the `days_after`-th session of the next month.
pub struct TurnOfMonth {
    pub asset: usize,
    pub days_after: u32,
}

impl TurnOfMonth {
    fn in_window(&self, date: chrono::NaiveDate) -> bool {
        calendar::is_last_session_of_month(date)
            || calendar::session_of_month(date) <= self.days_after
    }
}

impl Strategy for TurnOfMonth {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        let tomorrow = self.in_window(calendar::next_session(view.date()));
        if tomorrow == self.in_window(view.date()) {
            return None;
        }
        let mut weights = vec![0.0; view.assets()];
        weights[self.asset] = if tomorrow { 1.0 } else { 0.0 };
        Some(weights)
    }
}

/// Equal-weighted average of several strategies, traded as one portfolio. Starts
/// when every member is active.
pub struct Average {
    pub members: Vec<Box<dyn Strategy>>,
    pub max_gross: f64,
}

impl Strategy for Average {
    fn decide(&self, view: &View<'_>) -> Option<Vec<f64>> {
        let mut average = vec![0.0; view.assets()];
        for member in &self.members {
            for (sum, weight) in average.iter_mut().zip(member.decide(view)?) {
                *sum += weight / self.members.len() as f64;
            }
        }
        Some(cap_gross(average, self.max_gross))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn ranks_and_breaks_ties_by_position() {
        assert_eq!(rank_descending(&[1.0, 3.0, 2.0, 3.0]), [1, 3, 2, 0]);
    }

    #[test]
    fn gross_cap_only_shrinks() {
        assert_eq!(cap_gross(vec![0.5, -0.5], 2.0), [0.5, -0.5]);
        assert_eq!(cap_gross(vec![3.0, -1.0], 2.0), [1.5, -0.5]);
    }

    #[test]
    fn volatility_of_a_constant_magnitude_series() {
        // Alternating +1%/-1% has a daily standard deviation of about 1%.
        let returns: Vec<f64> = (0..252)
            .map(|i| if i % 2 == 0 { 0.01 } else { -0.01 })
            .collect();
        let expected = 0.01 * 252f64.sqrt();
        assert!((ewma_volatility(&returns, 60.0) / expected - 1.0).abs() < 1e-3);
    }

    #[test]
    fn realised_variance_is_demeaned() {
        assert!(realised_variance(&[0.01; 5]).abs() < 1e-18);
        assert!((realised_variance(&[0.01, -0.01]) - 2e-4).abs() < 1e-18);
    }
}
