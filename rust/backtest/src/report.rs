//! Plain-text tables.

use crate::evaluate::{Performance, StrategyResult};
use crate::papers::PaperResult;
use crate::robustness::Neighbourhood;
use crate::stats::basic::Test;
use crate::validate::Calibration;

fn estimate(test: Option<Test>) -> String {
    test.map_or("-".into(), |t| format!("{:+.2} ({:+.1})", t.estimate, t.t))
}

fn percent(probability: Option<f64>) -> String {
    probability.map_or("-".into(), |p| format!("{:.0}%", p * 100.0))
}

/// Replications inside each paper's sample and, after a final run, what
/// happened later.
pub fn papers(results: &[PaperResult]) -> String {
    let mut out = format!(
        "Inside each paper's own sample: estimate (t). \"Tradable\" is after trading costs.\n\
         {:<26}{:<20}{:<11}{:>14}{:>14}{:>14}{:>14}\n",
        "", "unit", "comparable", "published", "replicated", "earlier data", "tradable"
    );
    for r in results {
        // A number that measures something else must not sit beside ours.
        let published = match (r.construction.as_str(), r.published, r.published_t) {
            ("different", _, _) | (_, None, _) => "-".into(),
            (_, Some(value), Some(t)) => format!("{value:+.2} ({t:+.1})"),
            (_, Some(value), None) => format!("{value:+.2}"),
        };
        let comparable = match r.construction.as_str() {
            "same" => "yes",
            "similar" => "roughly",
            _ => "no",
        };
        let unit: String = r.unit.chars().take(18).collect();
        out += &format!(
            "{:<26}{unit:<20}{comparable:<11}{published:>14}{:>14}{:>14}{:>14}{}\n",
            r.id,
            estimate(Some(r.in_sample.test)),
            estimate(r.before_sample.as_ref().map(|w| w.test)),
            estimate(Some(r.in_sample.tradable)),
            if r.cost_is_assumption { " *" } else { "" }
        );
    }
    out += "* the cost is our assumption, not a published number\n";
    if results.iter().all(|r| r.verdict.is_none()) {
        out += "\nNothing after each paper's sample was computed. Use --final for that.\n";
        return out;
    }
    out += &format!(
        "\nAfter each paper's sample: estimate (t), Holm-adjusted p-value.\n\
         {:<26}{:<20}{:>14}{:>8}  {:<10}{:>14}{:>8}  {:<10}{:>7}{:>7}\n",
        "", "period", "effect", "p", "persists", "tradable", "p", "survives", "power", "half"
    );
    for r in results {
        let (Some(after), Some(v)) = (&r.after_sample, &r.verdict) else {
            continue;
        };
        let word = |yes: bool| if yes { "YES" } else { "not shown" };
        out += &format!(
            "{:<26}{:<20}{:>14}{:>8.3}  {:<10}{:>14}{:>8.3}  {:<10}{:>7}{:>7}\n",
            r.id,
            format!("{} {}", after.from, after.to),
            estimate(Some(after.test)),
            v.effect_p,
            word(v.effect_persists),
            estimate(Some(after.tradable)),
            v.tradable_p,
            word(v.survives_costs),
            percent(Some(v.power)),
            percent(Some(v.power_half)),
        );
    }
    out + "Power: chance of \"survives\" if the effect inside the sample were real (half: if half of it were).\n\
           With low power, \"not shown\" says little about whether the effect exists.\n"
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
        if r.expensive_borrow.annual_return != r.net.annual_return {
            out += &row("net, dear borrowing", &r.expensive_borrow);
        }
        if let Some(p) = &r.benchmark_net {
            out += &row(
                &format!("benchmark {}", r.benchmark.as_deref().unwrap_or("")),
                p,
            );
        }
        out += &format!(
            "  Sharpe 95% interval [{:.2}, {:.2}] | test t = {:.2}, p = {:.3}\n",
            r.sharpe_interval.0, r.sharpe_interval.1, r.test.t, r.test.p_one_sided
        );
        if let Some(v) = &r.verdict {
            out += &format!(
                "  {} | Holm p = {:.3}, deflated Sharpe {:.2} | power after costs {}, or {} if half the published effect is real\n",
                if v.approved { "APPROVED" } else { "not approved" },
                v.holm_p,
                v.deflated_sharpe,
                percent(v.power),
                percent(v.power_half)
            );
        }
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
        "  {:<22}{:>6.1}%  (any false discovery after the Holm correction)\n  {:<22}{:>6.1}%  (any false approval; at most {:.1}% if the rule works)\n{}\n",
        "whole family",
        c.family_error * 100.0,
        "approval",
        c.approval_error * 100.0,
        c.approval_limit * 100.0,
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
