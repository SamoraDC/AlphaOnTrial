//! The live-trading gate as seen from outside the crate. Behaviour that needs a
//! broker is tested in `execution-engine` against a loopback mock.

use common::{config::ExecutionConfig, TradingError};
use execution_engine::router::OrderRouter;
use execution_engine::{LIVE_OPT_IN_VALUE, LIVE_OPT_IN_VAR};

const LIVE: &str = "https://api.alpaca.markets/v2";
const PAPER: &str = "https://paper-api.alpaca.markets/v2";

fn config(url: &str, paper_trading: bool) -> ExecutionConfig {
    ExecutionConfig {
        exchange_api_url: url.to_string(),
        api_key: Some("test_key".to_string()),
        api_secret: Some("test_secret".to_string()),
        rate_limit_per_second: 10,
        retry_attempts: 3,
        retry_delay_ms: 1000,
        paper_trading,
        max_slippage_bps: 50.0,
    }
}

fn refusal(config: ExecutionConfig) -> String {
    match OrderRouter::new(config) {
        Err(TradingError::Configuration(message)) => message,
        Err(other) => panic!("unexpected error: {other}"),
        Ok(_) => panic!("router must have been refused"),
    }
}

/// One test, because the environment is shared by every test in the process.
#[test]
fn live_host_needs_flag_and_exact_opt_in() {
    std::env::remove_var(LIVE_OPT_IN_VAR);
    assert!(refusal(config(LIVE, false)).contains(LIVE_OPT_IN_VAR));

    std::env::set_var(LIVE_OPT_IN_VAR, "true");
    assert!(refusal(config(LIVE, false)).contains(LIVE_OPT_IN_VAR));

    std::env::set_var(LIVE_OPT_IN_VAR, LIVE_OPT_IN_VALUE);
    assert!(refusal(config(LIVE, true)).contains("paper_trading = true"));
    assert!(OrderRouter::new(config(LIVE, false)).is_ok());

    let mut no_key = config(LIVE, false);
    no_key.api_key = None;
    assert!(refusal(no_key).contains("API key not configured"));
    let mut empty_key = config(LIVE, false);
    empty_key.api_key = Some(String::new());
    assert!(refusal(empty_key).contains("cannot be empty"));
    std::env::remove_var(LIVE_OPT_IN_VAR);
}

#[test]
fn flag_and_host_must_agree() {
    assert!(refusal(config(PAPER, false)).contains("paper_trading = false"));
    assert!(OrderRouter::new(config(PAPER, true)).is_ok());
}

#[test]
fn plain_http_and_other_hosts_are_refused_even_in_paper_mode() {
    for url in [
        "http://paper-api.alpaca.markets",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "https://example.com",
    ] {
        refusal(config(url, true));
    }
}

#[test]
fn dry_run_needs_no_credentials() {
    let mut paper = config(PAPER, true);
    paper.api_key = None;
    paper.api_secret = None;
    assert!(OrderRouter::new(paper).is_ok());
}

#[test]
fn zero_rate_limit_is_rejected() {
    let mut paper = config(PAPER, true);
    paper.rate_limit_per_second = 0;
    assert!(refusal(paper).contains("rate_limit_per_second"));
}
