//! How each paper is estimated: its own version before costs and the version an
//! investor could trade after costs.

use super::{parse_month, Estimates, FrenchData, Study};
use crate::monthly::{self, month_number, Series};
use crate::protocol::{IndustryMomentum, ManagedMarket, MarketTiming, MonthTurn, Paper, Protocol};
use crate::stats::basic::{max_drawdown, mean, mean_test, simple_t, Test};
use crate::stats::regression::regress;
use crate::stats::sharpe::{sharpe, sharpe_difference_test};
use anyhow::{Context, Result};
use serde_json::{json, Value};

const BASIS_POINT: f64 = 1e-4;

pub(super) fn studies<'a>(data: &'a FrenchData, protocol: &'a Protocol) -> Result<Vec<Study<'a>>> {
    let mut studies = protocol
        .paper
        .iter()
        .map(|paper| portfolio(data, paper))
        .collect::<Result<Vec<_>>>()?;
    studies.push(industry_momentum(data, &protocol.industry_momentum)?);
    studies.push(volatility_managed(data, &protocol.volatility_managed)?);
    studies.push(moving_average(data, &protocol.moving_average_timing)?);
    studies.push(turn_of_month(data, &protocol.turn_of_month)?);
    Ok(studies)
}

/// Mean of a monthly return series, in percent.
fn percent_mean(x: &[f64]) -> Test {
    mean_test(x).scaled(100.0)
}

fn portfolio<'a>(data: &'a FrenchData, spec: &'a Paper) -> Result<Study<'a>> {
    let series = data.spread(&spec.long, spec.short.as_deref())?;
    let long = spec.investable_long.as_deref().unwrap_or(&spec.long);
    let short = spec.investable_short.as_deref().or(spec.short.as_deref());
    let investable = data.spread(long, short)?;
    let known = series.months.iter().zip(&series.values);
    Ok(Study {
        id: &spec.id,
        family: &spec.family,
        citation: &spec.citation,
        rule: &spec.rule,
        unit: "% per month",
        published: Some(spec.published_mean_pct),
        published_t: spec.published_t,
        construction: &spec.construction,
        source: &spec.source,
        cost_is_assumption: spec.cost_is_assumption,
        in_sample: &spec.in_sample,
        months: known
            .filter(|(_, value)| value.is_finite())
            .map(|(month, _)| *month)
            .collect(),
        estimate: Box::new(move |from, to| {
            let own = series.between(from, to);
            let traded = investable.between(from, to);
            let net: Vec<f64> = traded
                .iter()
                .map(|r| r - spec.cost_pct_month / 100.0)
                .collect();
            Estimates {
                paper: percent_mean(&own),
                simple_t: Some(simple_t(&own)),
                tradable: percent_mean(&net),
                details: [
                    ("value_weighted_pct", mean(&traded) * 100.0),
                    ("cost_pct_month", spec.cost_pct_month),
                ]
                .into(),
            }
        }),
    })
}

/// Monthly return and turnover of the industry portfolio.
fn industry_series(data: &FrenchData, spec: &IndustryMomentum) -> Result<(Series, Series)> {
    monthly::industry_momentum(
        &data.industries,
        spec.formation_months,
        spec.holding_months,
        spec.names_per_side,
    )
}

fn industry_momentum<'a>(data: &'a FrenchData, spec: &'a IndustryMomentum) -> Result<Study<'a>> {
    let (series, turnover) = industry_series(data, spec)?;
    let cost = spec.cost_bps_one_way * BASIS_POINT;
    Ok(Study {
        id: "industry_momentum",
        family: "momentum",
        citation: &spec.citation,
        rule: &spec.rule,
        unit: "% per month",
        published: Some(spec.published_mean_pct),
        published_t: Some(spec.published_t),
        construction: &spec.construction,
        source: &spec.source,
        cost_is_assumption: false,
        in_sample: &spec.in_sample,
        months: series.months.clone(),
        estimate: Box::new(move |from, to| {
            let own = series.between(from, to);
            let traded = turnover.between(from, to);
            let net: Vec<f64> = own.iter().zip(&traded).map(|(r, t)| r - t * cost).collect();
            Estimates {
                paper: percent_mean(&own),
                simple_t: Some(simple_t(&own)),
                tradable: percent_mean(&net),
                details: [
                    ("turnover_per_month", mean(&traded)),
                    ("cost_pct_month", mean(&traded) * cost * 100.0),
                ]
                .into(),
            }
        }),
    })
}

/// Return and position of the inverse-variance rule before scaling.
fn variance_series(data: &FrenchData) -> Result<(Series, Series)> {
    let market = data.spread("mkt_rf", None)?;
    Ok(monthly::inverse_variance_timing(
        &market.months,
        &market.values,
        &data.daily.dates,
        data.daily.column("mkt_rf")?,
    ))
}

fn volatility_managed<'a>(data: &'a FrenchData, spec: &'a ManagedMarket) -> Result<Study<'a>> {
    let market = data.spread("mkt_rf", None)?;
    let (raw, inverse) = variance_series(data)?;
    let first = raw.months.first().copied().context("no daily data")?;
    // The scale is fixed once, on the paper's own sample.
    let (start, stop) = (
        parse_month(&spec.in_sample[0])?,
        parse_month(&spec.in_sample[1])?,
    );
    let scale = monthly::volatility_scale(
        &market.between(first.max(start), stop),
        &raw.between(start, stop),
    );
    let managed = raw.map(|r| r * scale);
    let position = inverse.map(|w| w * scale);
    let net = monthly::after_trading(&managed, &position, spec.cost_bps_one_way * BASIS_POINT);
    Ok(Study {
        id: "volatility_managed_market",
        family: "timing",
        citation: &spec.citation,
        rule: &spec.rule,
        unit: "% alpha per year",
        published: Some(spec.published_alpha_pct_year),
        published_t: Some(spec.published_alpha_pct_year / spec.published_se),
        construction: &spec.construction,
        source: &spec.source,
        cost_is_assumption: false,
        in_sample: &spec.in_sample,
        months: raw.months,
        estimate: Box::new(move |from, to| {
            let hold = market.between(from.max(first), to);
            let own = managed.between(from, to);
            let alpha = |x: &[f64]| regress(x, &hold).intercept.scaled(1200.0);
            let year = 12f64.sqrt();
            Estimates {
                paper: alpha(&own),
                simple_t: None,
                tradable: alpha(&net.between(from, to)),
                details: [
                    ("sharpe_market", sharpe(&hold) * year),
                    ("sharpe_managed", sharpe(&own) * year),
                ]
                .into(),
            }
        }),
    })
}

/// Return and position of the moving-average rule.
fn timing_series(data: &FrenchData, spec: &MarketTiming) -> Result<(Series, Series)> {
    // The factor table starts in 1926-07; earlier rows of the panel are blank.
    let market = data.spread("mkt_rf", None)?;
    let bills = data.spread("rf", None)?;
    let skip = market.values.iter().take_while(|v| !v.is_finite()).count();
    Ok(monthly::moving_average_timing(
        &market.months[skip..],
        &market.values[skip..],
        &bills.values[skip..],
        spec.months,
    ))
}

fn moving_average<'a>(data: &'a FrenchData, spec: &'a MarketTiming) -> Result<Study<'a>> {
    let market = data.spread("mkt_rf", None)?;
    let bills = data.spread("rf", None)?;
    let (timed, position) = timing_series(data, spec)?;
    let net = monthly::after_trading(&timed, &position, spec.cost_bps_one_way * BASIS_POINT);
    let first = timed.months.first().copied().context("no timing data")?;
    Ok(Study {
        id: "moving_average_timing",
        family: "timing",
        citation: &spec.citation,
        rule: &spec.rule,
        unit: "Sharpe gain over buy and hold",
        published: Some(spec.published_sharpe[1] - spec.published_sharpe[0]),
        published_t: None,
        construction: &spec.construction,
        source: &spec.source,
        cost_is_assumption: false,
        in_sample: &spec.in_sample,
        months: timed.months.clone(),
        estimate: Box::new(move |from, to| {
            let hold = market.between(from.max(first), to);
            let cash = bills.between(from.max(first), to);
            let own = timed.between(from, to);
            let year = 12f64.sqrt();
            let gain = |x: &[f64]| sharpe_difference_test(x, &hold).scaled(year);
            let drawdown = |excess: &[f64]| {
                let total: Vec<f64> = excess.iter().zip(&cash).map(|(e, b)| e + b).collect();
                max_drawdown(&total) * 100.0
            };
            Estimates {
                paper: gain(&own),
                simple_t: None,
                tradable: gain(&net.between(from, to)),
                details: [
                    ("sharpe_market", sharpe(&hold) * year),
                    ("sharpe_timing", sharpe(&own) * year),
                    ("max_drawdown_pct_market", drawdown(&hold)),
                    ("max_drawdown_pct_timing", drawdown(&own)),
                ]
                .into(),
            }
        }),
    })
}

fn turn_of_month<'a>(data: &'a FrenchData, spec: &'a MonthTurn) -> Result<Study<'a>> {
    let excess = data.daily.column("mkt_rf")?;
    let bills = data.daily.column("rf")?;
    let dummy = monthly::turn_of_month_dummy(&data.daily.dates, spec.days_before, spec.days_after);
    let days: Vec<i32> = data.daily.dates.iter().map(|&d| month_number(d)).collect();
    let mut months = days.clone();
    months.dedup();
    let known = months.clone();
    let window_days = (spec.days_before + spec.days_after) as f64;
    let round_trip = 2.0 * spec.cost_bps_one_way * BASIS_POINT;
    Ok(Study {
        id: "turn_of_month_market",
        family: "timing",
        citation: &spec.citation,
        rule: &spec.rule,
        unit: "% per day above other days",
        published: None,
        published_t: None,
        construction: &spec.construction,
        source: &spec.source,
        cost_is_assumption: false,
        in_sample: &spec.in_sample,
        months,
        estimate: Box::new(move |from, to| {
            let select = |values: &[f64]| -> Vec<f64> {
                let rows = days.iter().zip(values);
                rows.filter(|(month, _)| (from..=to).contains(*month))
                    .map(|(_, value)| *value)
                    .collect()
            };
            let (market, cash, window) = (select(excess), select(bills), select(&dummy));
            let slope = regress(&market, &window).slope;
            // Against holding the average position all the time, one round trip per
            // window costs this much of the slope.
            let cost = round_trip / (window_days * (1.0 - mean(&window)));
            let (mut inside, mut month) = (0.0, 0.0);
            for day in 0..market.len() {
                let total = market[day] + cash[day];
                month += total;
                inside += total * window[day];
            }
            let count = known.iter().filter(|m| (from..=to).contains(*m)).count();
            let percent = 100.0 / count as f64;
            Estimates {
                paper: slope.scaled(100.0),
                simple_t: None,
                tradable: Test::new(slope.estimate - cost, slope.std_error, slope.n).scaled(100.0),
                details: [
                    ("window_return_pct", inside * percent),
                    ("month_return_pct", month * percent),
                ]
                .into(),
            }
        }),
    })
}

/// The series that our own code derives from the data, without any estimate, for
/// the comparison with the independent implementation.
pub fn computed_series(data: &FrenchData, protocol: &Protocol) -> Result<Value> {
    let (returns, turnover) = industry_series(data, &protocol.industry_momentum)?;
    let (_, inverse) = variance_series(data)?;
    let (_, position) = timing_series(data, &protocol.moving_average_timing)?;
    let window = &protocol.turn_of_month;
    let dummy =
        monthly::turn_of_month_dummy(&data.daily.dates, window.days_before, window.days_after);
    Ok(json!({
        "industry_momentum_return": returns.values,
        "industry_momentum_turnover": turnover.values,
        "inverse_variance": inverse.values,
        "moving_average_position": position.values,
        "turn_of_month": dummy,
    }))
}
