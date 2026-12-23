//! Plain-text tables.

use crate::evaluate::{Performance, StrategyResult};
use crate::papers::{PaperResult, Window};
use crate::robustness::Neighbourhood;
use crate::validate::Calibration;

fn estimate(window: Option<&Window>) -> String {
    window.map_or("-".into(), |w| {
        format!("{:+.2} ({:+.1})", w.test.estimate, w.test.t)
    })
}

pub fn papers(results: &[PaperResult], revealed: bool) -> String {
    let mut out = format!(
        "{:<26}{:<20}{:>15}{:>15}{:>15}{:>15}{:>9}{:>9}  {}\n",
        "Paper (estimate, t)",
        "Unit",
        "Published",
        "Replicated",
        "Before sample",
        "After sample",
        "Net",
        "Holm p",
        "Verdict"
    );
    for r in results {
        let published = match (r.published, r.published_t) {
            (Some(value), Some(t)) => format!("{value:+.2} ({t:+.1})"),
            (Some(value), None) => format!("{value:+.2}"),
            _ => "-".into(),
        };
        let unit: String = r.unit.chars().take(18).collect();
        out += &format!(
            "{:<26}{:<20}{:>15}{:>15}{:>15}{:>15}{:>9}{:>9}  {}\n",
            r.id,
            unit,
            published,
            estimate(Some(&r.in_sample)),
            estimate(r.before_sample.as_ref()),
            estimate(r.after_sample.as_ref()),
            r.after_sample_net
                .map_or("-".into(), |v| format!("{v:+.2}")),
            r.holm_p.map_or("-".into(), |p| format!("{p:.3}")),
            match r.survives {
                Some(true) => "survives",
                Some(false) => "not proven",
                None => "",
            }
        );
    }
    if !revealed {
        out += "\nOnly each paper's own sample and earlier data were computed. Use --final for the rest.\n";
    }
    out
}

fn row(name: &str, p: &Performance) -> String {
    format!(
        "  {name:<22}{:>8.2}%{:>9.2}%{:>8.2}%{:>8.2}{:>9.1}%\n",
        p.annual_return * 100.0,
        p.annual_excess * 100.0,
        p.volatility * 100.0,
        p.sharpe,
        p.max_drawdown * 100.0
    )
}

pub fn strategies(results: &[StrategyResult]) -> String {
    let mut out = String::new();
    for r in results {
        out += &format!(
            "\n{} | {} to {} | {}\n  {:<22}{:>9}{:>10}{:>9}{:>8}{:>10}\n",
            r.id, r.from, r.to, r.rule, "", "return", "excess", "vol", "Sharpe", "max DD"
        );
        out += &row("gross", &r.gross);
        out += &row("net", &r.net);
        out += &row("net, costs doubled", &r.stressed);
        if let Some(p) = &r.benchmark_net {
            out += &row(
                &format!("benchmark {}", r.benchmark.as_deref().unwrap_or("")),
                p,
            );
        }
        out += &format!(
            "  Sharpe 95% interval [{:.2}, {:.2}] | test t = {:.2}, p = {:.3}, Holm p = {:.3} | deflated Sharpe {:.2} | {}\n",
            r.sharpe_interval.0,
            r.sharpe_interval.1,
            r.test.t,
            r.test.p_one_sided,
            r.holm_p,
            r.deflated_sharpe,
            if r.approved { "APPROVED" } else { "not approved" }
        );
        out += &format!(
            "  beta to SPY {:+.2}, alpha {:+.2}%/yr (t = {:.2}) | turnover {:.1}x/yr, trading cost {:.2}%/yr | gross exposure {:.2}, max {:.2}\n",
            r.market_beta,
            r.market_alpha_year.estimate * 100.0,
            r.market_alpha_year.t,
            r.turnover_year,
            r.trading_cost_year * 100.0,
            r.average_gross_exposure,
            r.maximum_gross_exposure
        );
    }
    out
}

pub fn calibration(c: &Calibration) -> String {
    let mut out = format!(
        "{} simulations of {} sessions with no predictability. Nominal level {:.0}%; a correct test rejects between {:.1}% and {:.1}%.\n",
        c.simulations,
        c.sessions,
        c.level * 100.0,
        c.expected.0 * 100.0,
        c.expected.1 * 100.0
    );
    for (id, rate) in &c.rejection {
        out += &format!("  {id:<22}{:>6.1}%\n", rate * 100.0);
    }
    out += &format!(
        "  {:<22}{:>6.1}%  (any false discovery after the Holm correction)\n{}\n",
        "whole family",
        c.family_error * 100.0,
        if c.passed() { "PASS" } else { "FAIL" }
    );
    out
}

pub fn robustness(results: &[Neighbourhood]) -> String {
    let mut out = String::new();
    for r in results {
        let list: Vec<String> = r
            .variants
            .iter()
            .map(|(name, sharpe)| format!("{name}: {sharpe:.2}"))
            .collect();
        out += &format!("{:<20} {}\n", r.id, list.join(" | "));
        if let Some(o) = &r.overfitting {
            out += &format!(
                "{:<20} picking the best variant: Sharpe {:.2} in sample, {:.2} out of sample; probability of overfitting {:.0}%\n",
                "",
                o.selected_in_sample * crate::evaluate::YEAR.sqrt(),
                o.selected_out_of_sample * crate::evaluate::YEAR.sqrt(),
                o.probability * 100.0
            );
        }
    }
    out
}
