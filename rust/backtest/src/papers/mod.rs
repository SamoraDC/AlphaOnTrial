//! Replication of published results, inside and outside the original sample.

mod rules;

use crate::monthly::{month_number, Series};
use crate::protocol::Protocol;
use crate::stats::basic::{holm, normal_quantile, power, Test};
use crate::table::Table;
use anyhow::{ensure, Context, Result};
use serde::Serialize;
use std::collections::BTreeMap;
use std::path::Path;

pub use rules::computed_series;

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
        let months = self.monthly.dates.iter().map(|&d| month_number(d));
        Ok(Series {
            months: months.collect(),
            values,
        })
    }
}

/// Everything estimated on one range of months.
struct Estimates {
    /// The paper's own version, before costs.
    paper: Test,
    /// For plain means, the t-statistic without autocorrelation correction.
    simple_t: Option<f64>,
    /// The version an investor could trade, after trading costs.
    tradable: Test,
    details: BTreeMap<&'static str, f64>,
}

/// One paper and how to estimate it on any range of months.
struct Study<'a> {
    id: &'a str,
    family: &'a str,
    citation: &'a str,
    rule: &'a str,
    unit: &'static str,
    published: Option<f64>,
    published_t: Option<f64>,
    construction: &'a str,
    source: &'a str,
    cost_is_assumption: bool,
    in_sample: &'a [String; 2],
    /// Months with data, in order.
    months: Vec<i32>,
    estimate: Box<dyn Fn(i32, i32) -> Estimates + 'a>,
}

#[derive(Debug, Clone, Serialize)]
pub struct Window {
    pub from: String,
    pub to: String,
    /// The paper's own version, before costs.
    pub test: Test,
    /// Without the autocorrelation correction, as most papers report it.
    pub simple_t: Option<f64>,
    /// The version an investor could trade, after trading costs.
    pub tradable: Test,
    pub details: BTreeMap<&'static str, f64>,
}

/// Outcome of the decision rule in the protocol.
#[derive(Debug, Clone, Serialize)]
pub struct Verdict {
    /// Holm-adjusted p-value of the paper's own version, before costs.
    pub effect_p: f64,
    pub effect_persists: bool,
    /// Holm-adjusted p-value of the tradable version, after costs.
    pub tradable_p: f64,
    pub survives_costs: bool,
    /// Chance of surviving costs if the effect inside the sample were real.
    pub power: f64,
    /// The same if only half of it were real.
    pub power_half: f64,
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
    pub cost_is_assumption: bool,
    pub in_sample: Window,
    pub before_sample: Option<Window>,
    pub after_sample: Option<Window>,
    pub verdict: Option<Verdict>,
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

impl Study<'_> {
    /// Nothing after the paper's own sample is computed unless `reveal` is set.
    fn run(self, end: i32, reveal: bool) -> Result<PaperResult> {
        let start = parse_month(&self.in_sample[0])?;
        let stop = parse_month(&self.in_sample[1])?;
        let first = self.months.first().copied().context("no data")?;
        let window = |from: i32, to: i32| {
            let inside = self.months.iter().filter(|m| (from..=to).contains(*m));
            (inside.count() >= MINIMUM_MONTHS).then(|| {
                let estimates = (self.estimate)(from, to);
                Window {
                    from: month_label(from.max(first)),
                    to: month_label(to),
                    test: estimates.paper,
                    simple_t: estimates.simple_t,
                    tradable: estimates.tradable,
                    details: estimates.details,
                }
            })
        };
        Ok(PaperResult {
            in_sample: window(start, stop)
                .with_context(|| format!("{}: too little data in its sample", self.id))?,
            before_sample: window(first, start - 1),
            after_sample: reveal.then(|| window(stop + 1, end)).flatten(),
            verdict: None,
            id: self.id.into(),
            family: self.family.into(),
            citation: self.citation.into(),
            rule: self.rule.into(),
            unit: self.unit,
            published: self.published,
            published_t: self.published_t,
            construction: self.construction.into(),
            source: self.source.into(),
            cost_is_assumption: self.cost_is_assumption,
        })
    }
}

/// Replicate every paper. Nothing after a paper's own sample is computed unless
/// `reveal` is set.
pub fn evaluate(data: &FrenchData, protocol: &Protocol, reveal: bool) -> Result<Vec<PaperResult>> {
    let end = parse_month(&protocol.data.french_end)?;
    rules::studies(data, protocol)?
        .into_iter()
        .map(|study| study.run(end, reveal))
        .collect()
}

/// Apply the decision rule. `rounds` counts the distinct final results so far,
/// this one included.
pub fn decide(results: &mut [PaperResult], protocol: &Protocol, rounds: usize) -> Result<()> {
    let level = protocol.statistics.significance;
    let hurdle = normal_quantile(1.0 - level / (results.len() * rounds) as f64);
    let (mut effect, mut tradable) = (Vec::new(), Vec::new());
    for result in results.iter() {
        let after = result.after_sample.as_ref();
        let after = after.with_context(|| format!("{}: too little later data", result.id))?;
        effect.push(after.test.p_one_sided);
        tradable.push(after.tradable);
    }
    let effect = holm(&effect, rounds);
    let net: Vec<f64> = tradable.iter().map(|test| test.p_one_sided).collect();
    let net = holm(&net, rounds);
    for (k, result) in results.iter_mut().enumerate() {
        let real = result.in_sample.tradable.estimate;
        let error = tradable[k].std_error;
        result.verdict = Some(Verdict {
            effect_p: effect[k],
            effect_persists: effect[k] < level,
            tradable_p: net[k],
            survives_costs: net[k] < level,
            power: power(real, error, hurdle),
            power_half: power(real / 2.0, error, hurdle),
        });
    }
    Ok(())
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
