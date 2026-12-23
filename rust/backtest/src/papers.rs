//! Replication of published results, inside and outside the original sample.

use crate::monthly::{self, month_number, Series};
use crate::protocol::{Paper, Protocol};
use crate::stats::basic::{holm, max_drawdown, mean, mean_test, simple_t, Test};
use crate::stats::regression::regress;
use crate::stats::sharpe::{sharpe, sharpe_difference_test};
use crate::table::Table;
use anyhow::{ensure, Context, Result};
use serde::Serialize;
use std::collections::BTreeMap;
use std::path::Path;

/// Months needed before a window is reported at all.
const MINIMUM_MONTHS: usize = 60;

pub struct FrenchData {
    pub monthly: Table,
    pub industries: Table,
    pub daily: Table,
}

impl FrenchData {
    pub fn load(folder: &Path) -> Result<Self> {
        let read = |name: &str| Table::read(&folder.join(format!("{name}.csv")));
        Ok(Self {
            monthly: read("monthly")?,
            industries: read("industries_monthly")?,
            daily: read("market_daily")?,
        })
    }

    fn months(&self) -> Vec<i32> {
        self.monthly
            .dates
            .iter()
            .map(|&d| month_number(d))
            .collect()
    }

    /// Long minus short portfolio, or a factor that is already a spread.
    fn spread(&self, long: &str, short: Option<&str>) -> Result<Series> {
        let long = self.monthly.column(long)?;
        let values = match short {
            None => long.to_vec(),
            Some(name) => long
                .iter()
                .zip(self.monthly.column(name)?)
                .map(|(a, b)| a - b)
                .collect(),
        };
        Ok(Series {
            months: self.months(),
            values,
        })
    }
}

#[derive(Debug, Clone, Serialize)]
pub struct Window {
    pub from: String,
    pub to: String,
    pub test: Test,
    /// Without the autocorrelation correction, as most papers report it.
    pub simple_t: Option<f64>,
}

#[derive(Debug, Clone, Serialize)]
pub struct PaperResult {
    pub id: String,
    pub family: String,
    pub citation: String,
    pub rule: String,
    pub unit: &'static str,
    pub published: Option<f64>,
    pub published_t: Option<f64>,
    pub construction: String,
    pub source: String,
    pub in_sample: Window,
    pub before_sample: Option<Window>,
    pub after_sample: Option<Window>,
    /// Value-weighted version after the sample, net of trading costs.
    pub after_sample_net: Option<f64>,
    pub holm_p: Option<f64>,
    pub survives: Option<bool>,
    pub details: BTreeMap<String, f64>,
}

/// "1963-07" to a month number.
pub fn parse_month(text: &str) -> Result<i32> {
    let (year, month) = text.split_once('-').context("month must be YYYY-MM")?;
    let (year, month): (i32, i32) = (year.parse()?, month.parse()?);
    ensure!((1..=12).contains(&month), "bad month {text}");
    Ok(year * 12 + month - 1)
}

fn month_label(month: i32) -> String {
    format!("{}-{:02}", month.div_euclid(12), month.rem_euclid(12) + 1)
}

/// The three windows around a paper's sample.
struct Windows {
    sample: (i32, i32),
    end: i32,
    /// Compute anything after the sample?
    reveal: bool,
}

impl Windows {
    fn new(sample: &[String; 2], protocol: &Protocol, reveal: bool) -> Result<Self> {
        Ok(Self {
            sample: (parse_month(&sample[0])?, parse_month(&sample[1])?),
            end: parse_month(&protocol.data.french_end)?,
            reveal,
        })
    }

    fn apply(
        &self,
        months: &[i32],
        evaluate: impl Fn(i32, i32) -> (Test, Option<f64>),
    ) -> [Option<Window>; 3] {
        let first = months.first().copied().unwrap_or(0);
        let (start, stop) = self.sample;
        let window = |from: i32, to: i32| {
            let count = months.iter().filter(|m| (from..=to).contains(*m)).count();
            (count >= MINIMUM_MONTHS).then(|| {
                let (test, simple_t) = evaluate(from, to);
                Window {
                    from: month_label(from.max(first)),
                    to: month_label(to),
                    test,
                    simple_t,
                }
            })
        };
        [
            window(start, stop),
            window(first, start - 1),
            self.reveal.then(|| window(stop + 1, self.end)).flatten(),
        ]
    }
}

fn percent_mean(series: &Series) -> impl Fn(i32, i32) -> (Test, Option<f64>) + '_ {
    |from, to| {
        let x = series.between(from, to);
        (mean_test(&x).scaled(100.0), Some(simple_t(&x)))
    }
}

/// Evaluate every paper. Nothing after a paper's own sample is computed unless
/// `reveal` is set.
pub fn evaluate(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<Vec<PaperResult>> {
    let mut results = Vec::new();
    for paper in &protocol.paper {
        results.push(portfolio_paper(data, protocol, paper, reveal)?);
    }
    results.push(industry_momentum(data, protocol, reveal)?);
    results.push(volatility_managed(data, protocol, reveal)?);
    results.push(moving_average(data, protocol, reveal)?);
    results.push(turn_of_month(data, protocol, reveal)?);

    if reveal {
        let p: Vec<f64> = results
            .iter()
            .map(|r| r.after_sample.as_ref().map_or(1.0, |w| w.test.p_one_sided))
            .collect();
        for (result, adjusted) in results.iter_mut().zip(holm(&p)) {
            result.holm_p = Some(adjusted);
            result.survives = Some(adjusted < protocol.statistics.significance);
        }
    }
    Ok(results)
}

fn portfolio_paper(
    data: &FrenchData,
    protocol: &Protocol,
    paper: &Paper,
    reveal: bool,
) -> Result<PaperResult> {
    let series = data.spread(&paper.long, paper.short.as_deref())?;
    let known: Vec<i32> = series
        .months
        .iter()
        .zip(&series.values)
        .filter(|(_, v)| v.is_finite())
        .map(|(m, _)| *m)
        .collect();
    let windows = Windows::new(&paper.in_sample, protocol, reveal)?;
    let [inside, before, after] = windows.apply(&known, percent_mean(&series));

    let mut details = BTreeMap::new();
    let mut net = None;
    if after.is_some() {
        let long = paper.investable_long.as_deref().unwrap_or(&paper.long);
        let short = paper.investable_short.as_deref().or(paper.short.as_deref());
        let investable = data
            .spread(long, short)?
            .between(windows.sample.1 + 1, windows.end);
        let gross = mean(&investable) * 100.0;
        details.insert("value_weighted_after_sample".into(), gross);
        if let Some(cost) = paper.cost_pct_month {
            details.insert("cost_pct_month".into(), cost);
            net = Some(gross - cost);
        }
    }
    Ok(PaperResult {
        id: paper.id.clone(),
        family: paper.family.clone(),
        citation: paper.citation.clone(),
        rule: paper.rule.clone(),
        unit: "% per month",
        published: Some(paper.published_mean_pct),
        published_t: paper.published_t,
        construction: paper.construction.clone(),
        source: paper.source.clone(),
        in_sample: inside.context("no data in the paper's sample")?,
        before_sample: before,
        after_sample: after,
        after_sample_net: net,
        holm_p: None,
        survives: None,
        details,
    })
}

fn industry_momentum(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<PaperResult> {
    let spec = &protocol.industry_momentum;
    let (series, turnover) = monthly::industry_momentum(
        &data.industries,
        spec.formation_months,
        spec.holding_months,
        spec.names_per_side,
    )?;
    let windows = Windows::new(&spec.in_sample, protocol, reveal)?;
    let [inside, before, after] = windows.apply(&series.months, percent_mean(&series));
    let mut details = BTreeMap::new();
    let mut net = None;
    if let Some(window) = &after {
        let traded = mean(&turnover.between(windows.sample.1 + 1, windows.end));
        let cost = traded * spec.cost_bps_one_way / 100.0;
        details.insert("turnover_per_month".into(), traded);
        details.insert("cost_pct_month".into(), cost);
        net = Some(window.test.estimate - cost);
    }
    Ok(PaperResult {
        id: "industry_momentum".into(),
        family: "momentum".into(),
        citation: spec.citation.clone(),
        rule: spec.rule.clone(),
        unit: "% per month",
        published: Some(spec.published_mean_pct),
        published_t: Some(spec.published_t),
        construction: spec.construction.clone(),
        source: spec.source.clone(),
        in_sample: inside.context("no industry data in the sample")?,
        before_sample: before,
        after_sample: after,
        after_sample_net: net,
        holm_p: None,
        survives: None,
        details,
    })
}

fn volatility_managed(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<PaperResult> {
    let spec = &protocol.volatility_managed;
    let market = data.spread("mkt_rf", None)?;
    let months: Vec<i32> = market.months.clone();
    let raw = monthly::inverse_variance_returns(
        &months,
        &market.values,
        &data.daily.dates,
        data.daily.column("mkt_rf")?,
    );
    let windows = Windows::new(&spec.in_sample, protocol, reveal)?;
    let (start, stop) = windows.sample;
    // Fixed once, on the paper's own sample.
    let first = raw.months.first().copied().context("no daily data")?;
    let scale = monthly::volatility_scale(
        &market.between(first.max(start), stop),
        &raw.between(start, stop),
    );
    let [inside, before, after] = windows.apply(&raw.months, |from, to| {
        let managed: Vec<f64> = raw.between(from, to).iter().map(|r| r * scale).collect();
        let fit = regress(&managed, &market.between(from.max(first), to));
        (fit.intercept.scaled(1200.0), None)
    });
    let mut details = BTreeMap::new();
    let mut compare = |label: &str, from: i32, to: i32| {
        let managed = raw.between(from, to);
        let market = market.between(from.max(first), to);
        details.insert(
            format!("{label}_sharpe_market"),
            sharpe(&market) * 12f64.sqrt(),
        );
        details.insert(
            format!("{label}_sharpe_managed"),
            sharpe(&managed) * 12f64.sqrt(),
        );
    };
    compare("in_sample", start, stop);
    if after.is_some() {
        compare("after_sample", stop + 1, windows.end);
    }
    Ok(PaperResult {
        id: "volatility_managed_market".into(),
        family: "timing".into(),
        citation: spec.citation.clone(),
        rule: spec.rule.clone(),
        unit: "% alpha per year",
        published: Some(spec.published_alpha_pct_year),
        published_t: Some(spec.published_alpha_pct_year / spec.published_se),
        construction: spec.construction.clone(),
        source: spec.source.clone(),
        in_sample: inside.context("no market data in the sample")?,
        before_sample: before,
        after_sample: after,
        after_sample_net: None,
        holm_p: None,
        survives: None,
        details,
    })
}

fn moving_average(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<PaperResult> {
    let spec = &protocol.moving_average_timing;
    // The factor table starts in 1926-07; earlier rows of the panel are blank.
    let market = data.spread("mkt_rf", None)?;
    let bills = data.spread("rf", None)?;
    let skip = market.values.iter().take_while(|v| !v.is_finite()).count();
    let months = &market.months[skip..];
    let timed = monthly::moving_average_timing(
        months,
        &market.values[skip..],
        &bills.values[skip..],
        spec.months,
    );
    let windows = Windows::new(&spec.in_sample, protocol, reveal)?;
    let year = 12f64.sqrt();
    let first = timed.months.first().copied().context("no timing data")?;
    let [inside, before, after] = windows.apply(&timed.months, |from, to| {
        let test = sharpe_difference_test(
            &timed.between(from, to),
            &market.between(from.max(first), to),
        );
        (test.scaled(year), None)
    });
    let mut details = BTreeMap::new();
    let mut compare = |label: &str, from: i32, to: i32| {
        let pairs = [
            ("market", market.between(from.max(first), to)),
            ("timing", timed.between(from, to)),
        ];
        let cash = bills.between(from.max(first), to);
        for (name, excess) in pairs {
            let total: Vec<f64> = excess.iter().zip(&cash).map(|(e, b)| e + b).collect();
            details.insert(format!("{label}_sharpe_{name}"), sharpe(&excess) * year);
            details.insert(
                format!("{label}_max_drawdown_pct_{name}"),
                max_drawdown(&total) * 100.0,
            );
        }
    };
    compare("in_sample", windows.sample.0, windows.sample.1);
    if after.is_some() {
        compare("after_sample", windows.sample.1 + 1, windows.end);
    }
    Ok(PaperResult {
        id: "moving_average_timing".into(),
        family: "timing".into(),
        citation: spec.citation.clone(),
        rule: spec.rule.clone(),
        unit: "Sharpe gain over buy and hold",
        published: Some(spec.published_sharpe[1] - spec.published_sharpe[0]),
        published_t: None,
        construction: spec.construction.clone(),
        source: spec.source.clone(),
        in_sample: inside.context("no market data in the sample")?,
        before_sample: before,
        after_sample: after,
        after_sample_net: None,
        holm_p: None,
        survives: None,
        details,
    })
}

fn turn_of_month(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<PaperResult> {
    let spec = &protocol.turn_of_month;
    let days = &data.daily.dates;
    let excess = data.daily.column("mkt_rf")?;
    let bills = data.daily.column("rf")?;
    let dummy = monthly::turn_of_month_dummy(days, spec.days_before, spec.days_after);
    let day_months: Vec<i32> = days.iter().map(|&d| month_number(d)).collect();
    let mut months = day_months.clone();
    months.dedup();
    let select = |values: &[f64], from: i32, to: i32| -> Vec<f64> {
        day_months
            .iter()
            .zip(values)
            .filter(|(m, _)| (from..=to).contains(*m))
            .map(|(_, v)| *v)
            .collect()
    };
    let windows = Windows::new(&spec.in_sample, protocol, reveal)?;
    let [inside, before, after] = windows.apply(&months, |from, to| {
        let fit = regress(&select(excess, from, to), &select(&dummy, from, to));
        (fit.slope.scaled(100.0), None)
    });
    let mut details = BTreeMap::new();
    let mut compare = |label: &str, from: i32, to: i32| {
        let count = months.iter().filter(|m| (from..=to).contains(*m)).count() as f64;
        let (e, b, d) = (
            select(excess, from, to),
            select(bills, from, to),
            select(&dummy, from, to),
        );
        let (mut window, mut month) = (0.0, 0.0);
        for i in 0..e.len() {
            month += e[i] + b[i];
            window += (e[i] + b[i]) * d[i];
        }
        details.insert(format!("{label}_window_return_pct"), window / count * 100.0);
        details.insert(format!("{label}_month_return_pct"), month / count * 100.0);
    };
    compare("in_sample", windows.sample.0, windows.sample.1);
    if after.is_some() {
        compare("after_sample", windows.sample.1 + 1, windows.end);
    }
    Ok(PaperResult {
        id: "turn_of_month_market".into(),
        family: "timing".into(),
        citation: spec.citation.clone(),
        rule: spec.rule.clone(),
        unit: "% per day above other days",
        published: None,
        published_t: None,
        construction: spec.construction.clone(),
        source: spec.source.clone(),
        in_sample: inside.context("no daily data in the sample")?,
        before_sample: before,
        after_sample: after,
        after_sample_net: None,
        holm_p: None,
        survives: None,
        details,
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn months_round_trip() {
        for text in ["1926-07", "1999-12", "2026-01"] {
            assert_eq!(month_label(parse_month(text).unwrap()), text);
        }
        assert!(parse_month("2020-13").is_err());
        assert!(parse_month("2020").is_err());
    }
}
