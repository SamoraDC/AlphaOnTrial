//! Typed view of `config/research/protocol.toml`.

use crate::engine::Costs;
use crate::market::Market;
use crate::strategies::{
    Average, CrossSectional, Direction, FixedWeights, MovingAverage, Strategy, TimeSeriesMomentum,
    TurnOfMonth, VolatilityManaged,
};
use anyhow::{bail, Context, Result};
use chrono::NaiveDate;
use serde::Deserialize;
use std::collections::BTreeMap;
use std::path::Path;

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Protocol {
    pub version: u32,
    pub data: DataSpec,
    pub statistics: Statistics,
    pub paper: Vec<Paper>,
    pub industry_momentum: IndustryMomentum,
    pub volatility_managed: ManagedMarket,
    pub moving_average_timing: MarketTiming,
    pub turn_of_month: MonthTurn,
    pub costs: CostSpec,
    pub universe: Universe,
    pub strategy: Vec<StrategySpec>,
    pub benchmark: Vec<Benchmark>,
    pub decision: Decision,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct DataSpec {
    pub french_end: String,
    pub etf_end: NaiveDate,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Statistics {
    pub significance: f64,
    pub bootstrap_samples: usize,
    pub bootstrap_block_days: f64,
    pub seed: u64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Paper {
    pub id: String,
    pub family: String,
    pub citation: String,
    pub rule: String,
    pub in_sample: [String; 2],
    pub long: String,
    pub short: Option<String>,
    pub investable_long: Option<String>,
    pub investable_short: Option<String>,
    pub published_mean_pct: f64,
    pub published_t: Option<f64>,
    pub construction: String,
    pub source: String,
    pub cost_pct_month: f64,
    #[serde(default)]
    pub cost_is_assumption: bool,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct IndustryMomentum {
    pub citation: String,
    pub rule: String,
    pub in_sample: [String; 2],
    pub formation_months: usize,
    pub holding_months: usize,
    pub names_per_side: usize,
    pub published_mean_pct: f64,
    pub published_t: f64,
    pub construction: String,
    pub source: String,
    pub cost_bps_one_way: f64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ManagedMarket {
    pub citation: String,
    pub rule: String,
    pub in_sample: [String; 2],
    pub published_alpha_pct_year: f64,
    pub published_se: f64,
    pub construction: String,
    pub source: String,
    pub cost_bps_one_way: f64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct MarketTiming {
    pub citation: String,
    pub rule: String,
    pub in_sample: [String; 2],
    pub months: usize,
    pub published_sharpe: [f64; 2],
    pub published_max_drawdown_pct: [f64; 2],
    pub construction: String,
    pub source: String,
    pub cost_bps_one_way: f64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct MonthTurn {
    pub citation: String,
    pub rule: String,
    pub in_sample: [String; 2],
    pub days_before: usize,
    pub days_after: usize,
    pub published_window_pct: f64,
    pub published_month_pct: f64,
    pub construction: String,
    pub source: String,
    pub cost_bps_one_way: f64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CostSpec {
    pub one_way_bps: BTreeMap<String, f64>,
    pub borrow_pct_year: BTreeMap<String, f64>,
    pub borrow_stress_pct_year: f64,
    pub cash_spread_pct_year: f64,
    pub margin_spread_pct_year: f64,
    pub short_proceeds_earn_interest: bool,
    pub stress_multiplier: f64,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Universe {
    #[serde(rename = "macro")]
    pub macro_: Vec<String>,
    pub sectors: Vec<String>,
    pub countries: Vec<String>,
    pub commodities: Vec<String>,
    pub currencies: Vec<String>,
    pub max_gross_exposure: f64,
}

#[derive(Debug, Clone, Deserialize)]
pub struct StrategySpec {
    pub id: String,
    pub citation: Option<String>,
    pub rule: String,
    pub out_of_sample_from: String,
    pub hypothesis: Hypothesis,
    /// Effect in the paper, in the unit of the hypothesis; only used for power.
    pub published_effect: Option<f64>,
    pub benchmark: Option<String>,
    #[serde(flatten)]
    pub kind: Kind,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, serde::Serialize)]
#[serde(rename_all = "snake_case")]
pub enum Hypothesis {
    MeanExcessPositive,
    SharpeAboveBenchmark,
    MeanAboveBenchmark,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(tag = "kind", rename_all = "snake_case")]
pub enum Kind {
    TimeSeriesMomentum {
        universe: String,
        lookback_months: usize,
        asset_volatility: f64,
        volatility_center_of_mass_days: f64,
        volatility_window_days: usize,
        minimum_assets: usize,
    },
    CrossSectional {
        universe: String,
        formation_months: usize,
        holding_months: usize,
        names_per_side: usize,
        direction: String,
    },
    FixedWeights {
        weights: BTreeMap<String, f64>,
    },
    Average {
        members: Vec<String>,
    },
    MovingAverage {
        assets: Vec<String>,
        months: usize,
    },
    VolatilityManaged {
        asset: String,
        minimum_months: usize,
        max_exposure: f64,
    },
    TurnOfMonth {
        asset: String,
        days_after: u32,
    },
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Benchmark {
    pub id: String,
    pub weights: BTreeMap<String, f64>,
}

#[derive(Debug, Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Decision {
    pub deflated_sharpe_minimum: f64,
}

impl Protocol {
    pub fn read(path: &Path) -> Result<Self> {
        let text = std::fs::read_to_string(path)
            .with_context(|| format!("cannot read {}", path.display()))?;
        Self::parse(&text)
    }

    pub fn parse(text: &str) -> Result<Self> {
        toml::from_str(text).context("invalid protocol")
    }

    fn assets(&self, market: &Market, universe: &str) -> Result<Vec<usize>> {
        let symbols = match universe {
            "macro" => &self.universe.macro_,
            "sectors" => &self.universe.sectors,
            "countries" => &self.universe.countries,
            other => bail!("unknown universe {other:?}"),
        };
        symbols.iter().map(|s| market.asset(s)).collect()
    }

    fn fixed(market: &Market, weights: &BTreeMap<String, f64>) -> Result<Box<dyn Strategy>> {
        let weights = weights
            .iter()
            .map(|(symbol, weight)| Ok((market.asset(symbol)?, *weight)))
            .collect::<Result<_>>()?;
        Ok(Box::new(FixedWeights { weights }))
    }

    pub fn build(&self, market: &Market, id: &str) -> Result<Box<dyn Strategy>> {
        let spec = self
            .strategy
            .iter()
            .find(|s| s.id == id)
            .with_context(|| format!("unknown strategy {id:?}"))?;
        let max_gross = self.universe.max_gross_exposure;
        Ok(match &spec.kind {
            Kind::TimeSeriesMomentum {
                universe,
                lookback_months,
                asset_volatility,
                volatility_center_of_mass_days,
                volatility_window_days,
                minimum_assets,
            } => Box::new(TimeSeriesMomentum {
                assets: self.assets(market, universe)?,
                lookback: *lookback_months,
                asset_volatility: *asset_volatility,
                center_of_mass: *volatility_center_of_mass_days,
                window: *volatility_window_days,
                minimum_assets: *minimum_assets,
                max_gross,
            }),
            Kind::CrossSectional {
                universe,
                formation_months,
                holding_months,
                names_per_side,
                direction,
            } => Box::new(CrossSectional {
                assets: self.assets(market, universe)?,
                formation: *formation_months,
                holding: *holding_months,
                per_side: *names_per_side,
                direction: match direction.as_str() {
                    "winners" => Direction::Winners,
                    "losers" => Direction::Losers,
                    other => bail!("unknown direction {other:?}"),
                },
            }),
            Kind::FixedWeights { weights } => Self::fixed(market, weights)?,
            Kind::Average { members } => Box::new(Average {
                members: members
                    .iter()
                    .map(|member| self.build(market, member))
                    .collect::<Result<_>>()?,
                max_gross,
            }),
            Kind::MovingAverage { assets, months } => Box::new(MovingAverage {
                assets: assets
                    .iter()
                    .map(|s| market.asset(s))
                    .collect::<Result<_>>()?,
                months: *months,
            }),
            Kind::VolatilityManaged {
                asset,
                minimum_months,
                max_exposure,
            } => Box::new(VolatilityManaged {
                asset: market.asset(asset)?,
                minimum_months: *minimum_months,
                max_exposure: *max_exposure,
            }),
            Kind::TurnOfMonth { asset, days_after } => Box::new(TurnOfMonth {
                asset: market.asset(asset)?,
                days_after: *days_after,
            }),
        })
    }

    pub fn build_benchmark(&self, market: &Market, id: &str) -> Result<Box<dyn Strategy>> {
        let spec = self
            .benchmark
            .iter()
            .find(|b| b.id == id)
            .with_context(|| format!("unknown benchmark {id:?}"))?;
        Self::fixed(market, &spec.weights)
    }

    /// Retail trading and financing costs. A rate is looked up by symbol, then by
    /// group, then the default.
    pub fn retail_costs(&self, market: &Market) -> Result<Costs> {
        let groups = [
            ("countries", &self.universe.countries),
            ("commodities", &self.universe.commodities),
            ("currencies", &self.universe.currencies),
        ];
        let lookup = |table: &BTreeMap<String, f64>, unit: f64| -> Result<Vec<f64>> {
            let default = table.get("default").context("missing default cost")?;
            Ok(market
                .symbols()
                .iter()
                .map(|symbol| {
                    let group = groups
                        .iter()
                        .filter(|(_, members)| members.contains(symbol))
                        .find_map(|(name, _)| table.get(*name));
                    table.get(symbol).or(group).unwrap_or(default) * unit
                })
                .collect())
        };
        Ok(Costs {
            one_way: lookup(&self.costs.one_way_bps, 1e-4)?,
            borrow: lookup(&self.costs.borrow_pct_year, 1e-2)?,
            cash_spread: self.costs.cash_spread_pct_year / 100.0,
            margin_spread: self.costs.margin_spread_pct_year / 100.0,
            short_proceeds_earn_interest: self.costs.short_proceeds_earn_interest,
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn text() -> String {
        let path =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../../config/research/protocol.toml");
        std::fs::read_to_string(path).unwrap()
    }

    #[test]
    fn every_replicated_strategy_states_the_published_effect() {
        // Strategy tables accept unknown keys, so a misspelt one would go unnoticed.
        for spec in Protocol::parse(&text()).unwrap().strategy {
            assert_eq!(spec.published_effect.is_some(), spec.citation.is_some());
        }
    }

    #[test]
    fn a_misspelt_cost_is_refused() {
        let wrong = text().replace("cost_pct_month = 0.65", "cost_pct_mouth = 0.65");
        assert!(Protocol::parse(&wrong).is_err());
    }
}
