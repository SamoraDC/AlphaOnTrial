//! The four paper rules that need code rather than a published portfolio.

use crate::calendar;
use crate::stats::basic::variance;
use crate::strategies::{rank_descending, realised_variance};
use crate::table::Table;
use anyhow::{ensure, Result};
use chrono::{Datelike, NaiveDate};

/// Months since year zero, for comparing months.
pub fn month_number(date: NaiveDate) -> i32 {
    date.year() * 12 + date.month0() as i32
}

/// Monthly series with its months.
#[derive(Debug, Clone, Default)]
pub struct Series {
    pub months: Vec<i32>,
    pub values: Vec<f64>,
}

impl Series {
    pub fn map(&self, change: impl Fn(f64) -> f64) -> Self {
        Self {
            months: self.months.clone(),
            values: self.values.iter().map(|&v| change(v)).collect(),
        }
    }

    pub fn between(&self, from: i32, to: i32) -> Vec<f64> {
        self.months
            .iter()
            .zip(&self.values)
            .filter(|(month, value)| (from..=to).contains(*month) && value.is_finite())
            .map(|(_, value)| *value)
            .collect()
    }
}

/// Winner-minus-loser industry returns and the turnover needed to earn them.
/// The weights applied to month `t` use returns up to month `t - 1` only.
pub fn industry_momentum(
    table: &Table,
    formation: usize,
    holding: usize,
    per_side: usize,
) -> Result<(Series, Series)> {
    let columns: Vec<&[f64]> = table
        .columns
        .iter()
        .map(|name| table.column(name))
        .collect::<Result<_>>()?;
    ensure!(
        columns.iter().all(|c| c.iter().all(|r| r.is_finite())),
        "missing industry return"
    );
    let unit = 1.0 / (per_side * holding) as f64;
    let mut drifted = vec![0.0; columns.len()];
    let (mut returns, mut turnover) = (Series::default(), Series::default());
    for month in formation + holding - 1..table.dates.len() {
        let mut weights = vec![0.0; columns.len()];
        for age in 1..=holding {
            // Formed at the end of month `month - age`.
            let past = month + 1 - age - formation..month + 1 - age;
            let growth: Vec<f64> = columns
                .iter()
                .map(|c| c[past.clone()].iter().map(|r| 1.0 + r).product())
                .collect();
            let order = rank_descending(&growth);
            for k in 0..per_side {
                weights[order[k]] += unit;
                weights[order[order.len() - 1 - k]] -= unit;
            }
        }
        let traded: f64 = weights
            .iter()
            .zip(&drifted)
            .map(|(w, d)| (w - d).abs())
            .sum();
        let earned: f64 = weights
            .iter()
            .zip(&columns)
            .map(|(w, c)| w * c[month])
            .sum();
        for (asset, held) in drifted.iter_mut().enumerate() {
            *held = weights[asset] * (1.0 + columns[asset][month]) / (1.0 + earned);
        }
        let label = month_number(table.dates[month]);
        returns.months.push(label);
        returns.values.push(earned);
        turnover.months.push(label);
        turnover.values.push(traded);
    }
    Ok((returns, turnover))
}

/// Returns after paying `cost` per unit of position traded, starting from none.
pub fn after_trading(returns: &Series, position: &Series, cost: f64) -> Series {
    let mut previous = 0.0;
    let values = returns
        .values
        .iter()
        .zip(&position.values)
        .map(|(r, &held)| {
            let traded: f64 = held - previous;
            previous = held;
            r - traded.abs() * cost
        })
        .collect();
    Series {
        months: returns.months.clone(),
        values,
    }
}

/// Holding the market only while its total-return index is above the average of
/// its last `length` month-end values: excess return and position (1 or 0).
pub fn moving_average_timing(
    months: &[i32],
    excess: &[f64],
    bills: &[f64],
    length: usize,
) -> (Series, Series) {
    let mut level = 1.0;
    let index: Vec<f64> = excess
        .iter()
        .zip(bills)
        .map(|(e, b)| {
            level *= 1.0 + e + b;
            level
        })
        .collect();
    let (mut returns, mut position) = (Series::default(), Series::default());
    for month in length..index.len() {
        let known = &index[month - length..month];
        let average = known.iter().sum::<f64>() / length as f64;
        let held = if known[length - 1] > average {
            1.0
        } else {
            0.0
        };
        returns.months.push(months[month]);
        returns.values.push(held * excess[month]);
        position.months.push(months[month]);
        position.values.push(held);
    }
    (returns, position)
}

/// Holding 1 / (realised variance of month t) of the market in month t + 1:
/// excess return and position. Multiply both by [`volatility_scale`] to get the
/// paper's portfolio.
pub fn inverse_variance_timing(
    months: &[i32],
    excess: &[f64],
    days: &[NaiveDate],
    daily_excess: &[f64],
) -> (Series, Series) {
    let mut by_month: std::collections::BTreeMap<i32, Vec<f64>> = Default::default();
    for (day, r) in days.iter().zip(daily_excess) {
        by_month.entry(month_number(*day)).or_default().push(*r);
    }
    let (mut returns, mut position) = (Series::default(), Series::default());
    for (month, r) in months.iter().zip(excess) {
        if let Some(previous) = by_month.get(&(month - 1)) {
            let held = 1.0 / realised_variance(previous);
            returns.months.push(*month);
            returns.values.push(r * held);
            position.months.push(*month);
            position.values.push(held);
        }
    }
    (returns, position)
}

/// Constant that gives the managed series the volatility of the original one.
pub fn volatility_scale(original: &[f64], managed: &[f64]) -> f64 {
    (variance(original) / variance(managed)).sqrt()
}

/// 1.0 for the last `before` sessions of a month and the first `after` of the
/// next, else 0.0. Uses the dates actually traded, because the exchange opened on
/// Saturdays until 1952.
pub fn turn_of_month_dummy(days: &[NaiveDate], before: usize, after: usize) -> Vec<f64> {
    let n = days.len();
    let same = |a: usize, b: usize| month_number(days[a]) == month_number(days[b]);
    let complete = calendar::is_last_session_of_month(days[n - 1]);
    (0..n)
        .map(|i| {
            let early = i < after || !same(i, i - after);
            let known_end = if i + before < n {
                !same(i, i + before)
            } else {
                complete
            };
            // The first month of the file starts on its first session.
            if early || known_end {
                1.0
            } else {
                0.0
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn table(rows: usize) -> Table {
        let mut text = String::from("date,a,b,c,d\n");
        for i in 0..rows {
            let day = NaiveDate::from_ymd_opt(2000 + i as i32 / 12, i as u32 % 12 + 1, 28).unwrap();
            let r = |k: f64| (i as f64 * k).sin() / 20.0;
            text += &format!("{day},{},{},{},{}\n", r(1.0), r(1.7), r(2.3), r(0.4));
        }
        Table::parse(&text).unwrap()
    }

    #[test]
    fn industry_weights_never_use_the_month_they_earn() {
        let full = table(40);
        let (series, _) = industry_momentum(&full, 6, 6, 1).unwrap();
        for cut in [15, 25, 39] {
            let mut text = String::from("date,a,b,c,d\n");
            for i in 0..cut {
                text += &format!("{}", full.dates[i]);
                for name in &full.columns {
                    text += &format!(",{}", full.column(name).unwrap()[i]);
                }
                text += "\n";
            }
            let (short, _) = industry_momentum(&Table::parse(&text).unwrap(), 6, 6, 1).unwrap();
            assert_eq!(short.values, series.values[..short.values.len()]);
        }
        assert_eq!(series.values.len(), 40 - 11);
    }

    /// Cutting the future cannot reveal weights that use the very month they
    /// earn, so this example has a known answer: the winner of the first month
    /// loses in the second.
    #[test]
    fn industry_winners_are_picked_before_the_month_they_earn() {
        let text = "date,a,b,c\n2000-01-31,0.10,0.0,-0.10\n2000-02-29,-0.05,0.0,0.03\n";
        let (returns, turnover) = industry_momentum(&Table::parse(text).unwrap(), 1, 1, 1).unwrap();
        assert_eq!(returns.values.len(), 1);
        assert!((returns.values[0] - (-0.05 - 0.03)).abs() < 1e-15);
        assert!((turnover.values[0] - 2.0).abs() < 1e-15);
    }

    #[test]
    fn timing_uses_the_signal_of_the_previous_month() {
        // Rising for three months, then a crash: the crash month is still held.
        let months = [0, 1, 2, 3, 4];
        let excess = [0.1, 0.1, 0.1, -0.5, 0.2];
        let (returns, position) = moving_average_timing(&months, &excess, &[0.0; 5], 2);
        assert_eq!(returns.months, [2, 3, 4]);
        assert_eq!(returns.values, [0.1, -0.5, 0.0]);
        assert_eq!(position.values, [1.0, 1.0, 0.0]);
        // Buying costs 1 percent, holding nothing, selling 1 percent.
        let net = after_trading(&returns, &position, 0.01);
        assert_eq!(net.values, [0.1 - 0.01, -0.5, -0.01]);
    }

    #[test]
    fn volatility_timing_divides_by_the_variance_of_the_previous_month() {
        let day = |m, d| NaiveDate::from_ymd_opt(2024, m, d).unwrap();
        let days = [day(1, 2), day(1, 3), day(2, 1), day(2, 2)];
        // January: deviations of 0.01 around its mean, so a variance of 0.0002.
        let daily = [0.03, 0.01, 0.0, 0.5];
        let january = month_number(days[0]);
        let (returns, position) =
            inverse_variance_timing(&[january, january + 1], &[0.9, 0.02], &days, &daily);
        assert_eq!(returns.months, [january + 1]);
        assert!((position.values[0] - 5000.0).abs() < 1e-6);
        assert!((returns.values[0] - 100.0).abs() < 1e-8);
    }

    #[test]
    fn turn_of_month_marks_the_right_sessions() {
        let days: Vec<NaiveDate> = [
            (2024, 1, 29),
            (2024, 1, 30),
            (2024, 1, 31),
            (2024, 2, 1),
            (2024, 2, 2),
            (2024, 2, 5),
            (2024, 2, 6),
        ]
        .iter()
        .map(|&(y, m, d)| NaiveDate::from_ymd_opt(y, m, d).unwrap())
        .collect();
        let dummy = turn_of_month_dummy(&days, 1, 3);
        assert_eq!(dummy[2..], [1.0, 1.0, 1.0, 1.0, 0.0]);
    }
}
