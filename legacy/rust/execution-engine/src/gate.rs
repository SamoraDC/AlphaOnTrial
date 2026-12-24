//! Live-trading gate: decides from the configured URL whether orders are
//! simulated, sent for real, or refused outright.

use common::{Result, TradingError};
use reqwest::Url;

/// Environment variable that must be set, in addition to `paper_trading =
/// false`, before the live host is accepted.
pub const LIVE_OPT_IN_VAR: &str = "ALLOW_LIVE_TRADING";
/// The only accepted value of [`LIVE_OPT_IN_VAR`].
pub const LIVE_OPT_IN_VALUE: &str = "YES_I_ACCEPT_REAL_MONEY_RISK";

const PAPER_HOST: &str = "paper-api.alpaca.markets";
const LIVE_HOST: &str = "api.alpaca.markets";

/// What the router is allowed to do with an order.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Mode {
    /// Nothing is sent anywhere.
    DryRun,
    /// Orders are sent to the broker.
    Live,
}

#[derive(Debug, Clone)]
pub(crate) struct Endpoint {
    pub(crate) mode: Mode,
    /// Scheme, host and port, without a trailing slash or `/v2`.
    pub(crate) origin: String,
    pub(crate) loopback: bool,
}

/// Validate the URL against the `paper_trading` flag and the opt-in value.
pub(crate) fn resolve(url: &str, paper_trading: bool, opt_in: Option<&str>) -> Result<Endpoint> {
    let refuse = |why: &str| TradingError::Configuration(format!("refusing API URL: {why}"));
    let parsed = Url::parse(url).map_err(|_| refuse("it is not a valid URL"))?;

    if !parsed.username().is_empty() || parsed.password().is_some() {
        return Err(refuse("it must not contain user information"));
    }
    if parsed.query().is_some() || parsed.fragment().is_some() {
        return Err(refuse("it must not contain a query or fragment"));
    }
    if !matches!(parsed.path(), "" | "/" | "/v2" | "/v2/") {
        return Err(refuse("the only accepted path is /v2"));
    }

    let host = parsed.host_str().ok_or_else(|| refuse("it has no host"))?;
    let loopback = is_test_loopback(host);
    let standard_https = parsed.scheme() == "https" && parsed.port().is_none();
    let mode = if paper_trading {
        Mode::DryRun
    } else {
        Mode::Live
    };

    if !loopback {
        match host {
            PAPER_HOST | LIVE_HOST if !standard_https => {
                return Err(refuse("broker hosts require https on the default port"));
            }
            PAPER_HOST if paper_trading => {}
            PAPER_HOST => return Err(refuse("paper host with paper_trading = false")),
            LIVE_HOST if paper_trading => {
                return Err(refuse("live host with paper_trading = true"));
            }
            LIVE_HOST if opt_in == Some(LIVE_OPT_IN_VALUE) => {}
            LIVE_HOST => {
                return Err(refuse(&format!(
                    "live trading requires {LIVE_OPT_IN_VAR}={LIVE_OPT_IN_VALUE}"
                )));
            }
            _ => return Err(refuse("unknown host")),
        }
    }

    Ok(Endpoint {
        mode,
        origin: parsed.origin().ascii_serialization(),
        loopback,
    })
}

/// Loopback mock servers are accepted only by this crate's own unit tests.
fn is_test_loopback(host: &str) -> bool {
    cfg!(test) && host == "127.0.0.1"
}

#[cfg(test)]
mod tests {
    use super::*;

    const LIVE: &str = "https://api.alpaca.markets/v2";
    const PAPER: &str = "https://paper-api.alpaca.markets/v2";

    #[test]
    fn live_host_needs_flag_and_exact_opt_in() {
        assert!(resolve(LIVE, false, None).is_err());
        assert!(resolve(LIVE, false, Some("yes")).is_err());
        assert!(resolve(LIVE, true, Some(LIVE_OPT_IN_VALUE)).is_err());
        let live = resolve(LIVE, false, Some(LIVE_OPT_IN_VALUE));
        assert!(matches!(live, Ok(e) if e.mode == Mode::Live && !e.loopback));
    }

    #[test]
    fn paper_host_is_dry_run_and_must_agree_with_flag() {
        let paper = resolve(PAPER, true, None);
        assert!(matches!(paper, Ok(e) if e.mode == Mode::DryRun));
        assert!(resolve(PAPER, false, Some(LIVE_OPT_IN_VALUE)).is_err());
    }

    #[test]
    fn other_hosts_and_look_alikes_are_refused() {
        for url in [
            "https://example.com",
            "https://api.alpaca.markets.evil.example",
            "https://api.alpaca.markets./v2",
            "https://paper-api.alpaca.markets@api.alpaca.markets",
            "http://api.alpaca.markets",
            "https://api.alpaca.markets:8443",
            "https://api.alpaca.markets/v2/positions",
            "https://localhost",
            "not a url",
        ] {
            for paper in [true, false] {
                assert!(
                    resolve(url, paper, Some(LIVE_OPT_IN_VALUE)).is_err(),
                    "{url} paper={paper}"
                );
            }
        }
    }

    #[test]
    fn base_url_with_or_without_v2_gives_the_same_origin() {
        for url in [PAPER, "https://paper-api.alpaca.markets/"] {
            let origin = resolve(url, true, None).map(|e| e.origin);
            assert!(matches!(origin, Ok(o) if o == "https://paper-api.alpaca.markets"));
        }
    }
}
