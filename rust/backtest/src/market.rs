//! ETF returns and the only window through which a strategy can see them.
//!
//! [`Market`] holds the full history and keeps every field private. A strategy
//! never receives it: it receives a [`View`] fixed at one session, whose methods
//! cannot return anything later than that session's close. Code outside this
//! module that tries to read ahead does not compile:
//!
//! ```compile_fail,E0616
//! fn peek(view: &backtest::market::View<'_>) -> f64 {
//!     view.market.total[0][view.today + 1] // private fields
//! }
//! ```
//!
//! while the same function limited to the past does:
//!
//! ```
//! fn latest(view: &backtest::market::View<'_>) -> Option<f64> {
//!     view.returns(0, 1).map(|r| r[0])
//! }
//! ```
//!
//! Only returns are exposed, never price levels: back-adjusted prices embed
//! dividends and splits that had not happened yet.

use crate::calendar;
use crate::table::Table;
use anyhow::{ensure, Context, Result};
use chrono::NaiveDate;
use std::path::Path;

#[derive(Debug, Clone)]
pub struct Market {
    dates: Vec<NaiveDate>,
    symbols: Vec<String>,
    /// Previous close to open, dividends included. `[asset][session]`
    overnight: Vec<Vec<f64>>,
    /// Open to close. `[asset][session]`
    intraday: Vec<Vec<f64>>,
    traded: Vec<Vec<bool>>,
    /// T-bill return earned since the previous session.
    bills: Vec<f64>,
    // Derived below.
    total: Vec<Vec<f64>>,
    /// Growth of one dollar up to each session; 1.0 before the first return.
    index: Vec<Vec<f64>>,
    bill_index: Vec<f64>,
    /// Session of each asset's first return.
    first: Vec<usize>,
    /// Calendar days since the previous session.
    days: Vec<f64>,
    month_ends: Vec<usize>,
}

fn compound(returns: &[f64]) -> Vec<f64> {
    let mut level = 1.0;
    returns
        .iter()
        .map(|r| {
            if r.is_finite() {
                level *= 1.0 + r;
            }
            level
        })
        .collect()
}

impl Market {
    /// `overnight` and `intraday` are `[asset][session]`, NaN before listing.
    /// A session with zero `volume` cannot be traded.
    pub fn new(
        dates: Vec<NaiveDate>,
        symbols: Vec<String>,
        overnight: Vec<Vec<f64>>,
        intraday: Vec<Vec<f64>>,
        volume: Vec<Vec<f64>>,
        bills: Vec<f64>,
    ) -> Result<Self> {
        let n = dates.len();
        ensure!(n > 1, "a market needs at least two sessions");
        ensure!(
            dates.windows(2).all(|w| w[0] < w[1]),
            "sessions must be in date order"
        );
        ensure!(bills.len() == n, "one T-bill return per session");
        for group in [&overnight, &intraday, &volume] {
            ensure!(group.len() == symbols.len(), "one column per symbol");
            ensure!(group.iter().all(|c| c.len() == n), "one value per session");
        }
        let bills: Vec<f64> = std::iter::once(0.0)
            .chain(bills.into_iter().skip(1))
            .collect();
        ensure!(bills.iter().all(|r| r.is_finite()), "missing T-bill return");

        let mut total = Vec::new();
        let mut first = Vec::new();
        for (asset, symbol) in symbols.iter().enumerate() {
            let joint: Vec<f64> = overnight[asset]
                .iter()
                .zip(&intraday[asset])
                .map(|(on, id)| (1.0 + on) * (1.0 + id) - 1.0)
                .collect();
            let start = joint.iter().position(|r| r.is_finite()).unwrap_or(n);
            for session in start..n {
                ensure!(
                    joint[session] > -1.0 && overnight[asset][session] > -1.0,
                    "{symbol} has a gap or a total loss on {}",
                    dates[session]
                );
            }
            first.push(start);
            total.push(joint);
        }
        let days = std::iter::once(0.0)
            .chain(dates.windows(2).map(|w| (w[1] - w[0]).num_days() as f64))
            .collect();
        let month_ends = (0..n)
            .filter(|&s| calendar::is_last_session_of_month(dates[s]))
            .collect();
        Ok(Self {
            index: total.iter().map(|r| compound(r)).collect(),
            bill_index: compound(&bills),
            traded: volume
                .iter()
                .map(|v| v.iter().map(|&x| x > 0.0).collect())
                .collect(),
            dates,
            symbols,
            overnight,
            intraday,
            bills,
            total,
            first,
            days,
            month_ends,
        })
    }

    /// Load the panels written by `src/research/build.py`: everything, or up to
    /// and including `last`, which must be a session in them.
    pub fn load(folder: &Path, last: Option<NaiveDate>) -> Result<Self> {
        let read = |name: &str| Table::read(&folder.join(format!("{name}.csv")));
        let (overnight, intraday, volume) = (
            read("etf_overnight")?,
            read("etf_intraday")?,
            read("etf_volume")?,
        );
        let bills = read("bills_daily")?;
        ensure!(
            overnight.columns == intraday.columns && overnight.columns == volume.columns,
            "ETF panels have different symbols"
        );
        ensure!(
            overnight.dates == intraday.dates
                && overnight.dates == volume.dates
                && overnight.dates == bills.dates,
            "ETF panels have different sessions"
        );
        let (mut dates, symbols) = (overnight.dates.clone(), overnight.columns.clone());
        let mut bills = bills.column("rf")?.to_vec();
        let keep = match last {
            None => dates.len(),
            Some(day) => {
                let found = dates.binary_search(&day).ok();
                1 + found.with_context(|| format!("{day} is not a session of the ETF panels"))?
            }
        };
        dates.truncate(keep);
        bills.truncate(keep);
        let columns = |table: Table| {
            let mut columns = table.into_columns();
            columns.iter_mut().for_each(|c| c.truncate(keep));
            columns
        };
        Self::new(
            dates,
            symbols,
            columns(overnight),
            columns(intraday),
            columns(volume),
            bills,
        )
    }

    pub fn sessions(&self) -> usize {
        self.dates.len()
    }

    pub fn assets(&self) -> usize {
        self.symbols.len()
    }

    pub fn dates(&self) -> &[NaiveDate] {
        &self.dates
    }

    pub fn symbols(&self) -> &[String] {
        &self.symbols
    }

    /// Position of a symbol. Knowing which ETFs exist in the file is a choice of
    /// the protocol; when each one started trading is only visible in a `View`.
    pub fn asset(&self, symbol: &str) -> Result<usize> {
        self.symbols
            .iter()
            .position(|s| s == symbol)
            .with_context(|| format!("unknown symbol {symbol}"))
    }

    /// Only the simulator and tests may build a view.
    pub(crate) fn view(&self, today: usize) -> View<'_> {
        View {
            market: self,
            today: today.min(self.dates.len() - 1),
        }
    }

    pub(crate) fn overnight(&self, asset: usize, session: usize) -> f64 {
        self.overnight[asset][session]
    }

    pub(crate) fn intraday(&self, asset: usize, session: usize) -> f64 {
        self.intraday[asset][session]
    }

    pub(crate) fn traded(&self, asset: usize, session: usize) -> bool {
        self.traded[asset][session]
    }

    pub(crate) fn bill(&self, session: usize) -> f64 {
        self.bills[session]
    }

    pub(crate) fn days(&self, session: usize) -> f64 {
        self.days[session]
    }

    /// Session of the first return of an asset.
    pub(crate) fn first_session(&self, asset: usize) -> usize {
        self.first[asset]
    }

    /// Average daily return above T-bills, used to remove it in simulations.
    pub(crate) fn mean_excess(&self, asset: usize, range: std::ops::Range<usize>) -> f64 {
        let n = range.len() as f64;
        range
            .map(|s| self.total[asset][s] - self.bills[s])
            .sum::<f64>()
            / n
    }

    /// The same market with rows replaced, used by simulations and tests.
    /// `rows[s]` is the source session of new session `s`; `adjust` is applied to
    /// each total return through the intraday leg.
    pub fn resample(&self, rows: &[usize], adjust: impl Fn(usize, f64) -> f64) -> Result<Self> {
        ensure!(rows.len() <= self.dates.len(), "too many sessions");
        let pick = |data: &[Vec<f64>]| -> Vec<Vec<f64>> {
            data.iter()
                .map(|c| rows.iter().map(|&r| c[r]).collect())
                .collect()
        };
        let overnight = pick(&self.overnight);
        let mut intraday = pick(&self.intraday);
        for (asset, column) in intraday.iter_mut().enumerate() {
            for (session, value) in column.iter_mut().enumerate() {
                let gap = 1.0 + overnight[asset][session];
                let total = gap * (1.0 + *value) - 1.0;
                let wanted = adjust(asset, total);
                // Keep untouched returns bit for bit identical.
                if wanted != total {
                    *value = (1.0 + wanted) / gap - 1.0;
                }
            }
        }
        Self::new(
            self.dates[..rows.len()].to_vec(),
            self.symbols.clone(),
            overnight,
            intraday,
            vec![vec![1.0; rows.len()]; self.symbols.len()],
            rows.iter().map(|&r| self.bills[r]).collect(),
        )
    }
}

/// Everything known at the close of one session.
#[derive(Clone, Copy)]
pub struct View<'a> {
    market: &'a Market,
    today: usize,
}

impl<'a> View<'a> {
    pub fn date(&self) -> NaiveDate {
        self.market.dates[self.today]
    }

    pub fn assets(&self) -> usize {
        self.market.assets()
    }

    /// Whether today is the last scheduled session of the month.
    pub fn is_month_end(&self) -> bool {
        self.month_ends().last() == Some(&self.today)
    }

    /// Sessions that ended a month, up to and including today.
    pub fn month_ends(&self) -> &'a [usize] {
        let count = self.market.month_ends.partition_point(|&s| s <= self.today);
        &self.market.month_ends[..count]
    }

    /// Daily total returns over the last `n` sessions, oldest first. `None` if the
    /// asset has not traded that long.
    pub fn returns(&self, asset: usize, n: usize) -> Option<&'a [f64]> {
        let start = (self.today + 1).checked_sub(n)?;
        (start >= self.market.first[asset]).then(|| &self.market.total[asset][start..=self.today])
    }

    /// Growth of one dollar from the close of `from` to the close of `to`.
    /// `None` if `to` is in the future or the asset was not listed at `from`.
    pub fn growth(&self, asset: usize, from: usize, to: usize) -> Option<f64> {
        let known = from <= to && to <= self.today && from + 1 >= self.market.first[asset];
        known.then(|| self.market.index[asset][to] / self.market.index[asset][from])
    }

    /// Daily total returns after the close of `from` up to the close of `to`.
    pub fn returns_between(&self, asset: usize, from: usize, to: usize) -> Option<&'a [f64]> {
        self.growth(asset, from, to)?;
        Some(&self.market.total[asset][from + 1..=to])
    }

    /// Growth of one dollar in T-bills between two past closes.
    pub fn bill_growth(&self, from: usize, to: usize) -> Option<f64> {
        (from <= to && to <= self.today)
            .then(|| self.market.bill_index[to] / self.market.bill_index[from])
    }

    /// T-bill returns after the close of `from` up to the close of `to`.
    pub fn bills_between(&self, from: usize, to: usize) -> Option<&'a [f64]> {
        (from <= to && to <= self.today).then(|| &self.market.bills[from + 1..=to])
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Two assets over 90 sessions; the second one is listed at session 30.
    fn market() -> Market {
        let n = 90;
        let first = NaiveDate::from_ymd_opt(2024, 1, 2).unwrap();
        let dates: Vec<NaiveDate> =
            std::iter::successors(Some(first), |d| Some(calendar::next_session(*d)))
                .take(n)
                .collect();
        let path = |scale: f64, from: usize| -> Vec<f64> {
            (0..n)
                .map(|s| {
                    if s < from {
                        f64::NAN
                    } else {
                        scale * (s as f64).sin()
                    }
                })
                .collect()
        };
        Market::new(
            dates,
            vec!["OLD".into(), "NEW".into()],
            vec![path(0.01, 0), path(0.02, 30)],
            vec![path(0.005, 0), path(0.001, 30)],
            vec![vec![1.0; n]; 2],
            vec![1e-4; n],
        )
        .unwrap()
    }

    #[test]
    fn a_view_never_reaches_past_its_own_session() {
        let market = market();
        for today in 0..market.sessions() {
            let view = market.view(today);
            assert!(view.month_ends().iter().all(|&s| s <= today));
            assert_eq!(view.growth(0, 0, today + 1), None);
            assert_eq!(view.returns_between(0, 0, today + 1), None);
            assert_eq!(view.bill_growth(0, today + 1), None);
            assert_eq!(view.bills_between(0, today + 1), None);
            assert_eq!(view.returns(0, 1), Some(&market.total[0][today..=today]));
            assert_eq!(view.returns(0, today + 2), None);
        }
    }

    #[test]
    fn an_asset_is_invisible_before_its_listing() {
        let market = market();
        let view = market.view(40);
        assert_eq!(view.returns(1, 11).map(<[f64]>::len), Some(11));
        assert_eq!(view.returns(1, 12), None);
        assert!(view.growth(1, 29, 40).is_some());
        assert_eq!(view.growth(1, 28, 40), None);
        assert_eq!(market.view(29).returns(1, 1), None);
    }

    #[test]
    fn growth_compounds_the_returns_in_between() {
        let market = market();
        let view = market.view(50);
        let direct: f64 = view
            .returns_between(0, 10, 50)
            .unwrap()
            .iter()
            .map(|r| 1.0 + r)
            .product();
        assert!((view.growth(0, 10, 50).unwrap() / direct - 1.0).abs() < 1e-13);
    }

    #[test]
    fn loading_stops_at_the_last_evaluated_session() {
        let folder = std::env::temp_dir().join(format!("quant-panels-{}", std::process::id()));
        std::fs::create_dir_all(&folder).unwrap();
        for (name, column) in [
            ("etf_overnight", "SPY"),
            ("etf_intraday", "SPY"),
            ("etf_volume", "SPY"),
            ("bills_daily", "rf"),
        ] {
            let rows = "2024-01-02,0.01\n2024-01-03,0.02\n2024-01-04,0.03\n";
            std::fs::write(
                folder.join(format!("{name}.csv")),
                format!("date,{column}\n{rows}"),
            )
            .unwrap();
        }
        let day = |d| NaiveDate::from_ymd_opt(2024, 1, d);
        assert_eq!(Market::load(&folder, None).unwrap().sessions(), 3);
        assert_eq!(Market::load(&folder, day(3)).unwrap().sessions(), 2);
        assert!(Market::load(&folder, day(6)).is_err(), "not a session");
        std::fs::remove_dir_all(folder).unwrap();
    }

    #[test]
    fn a_gap_in_the_history_is_refused() {
        let mut broken = market();
        broken.overnight[0][20] = f64::NAN;
        let error = Market::new(
            broken.dates.clone(),
            broken.symbols.clone(),
            broken.overnight,
            broken.intraday,
            vec![vec![1.0; 90]; 2],
            vec![1e-4; 90],
        );
        assert!(error.is_err());
    }
}
