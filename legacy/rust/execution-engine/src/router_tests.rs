//! Router behaviour against a mock broker on 127.0.0.1.

use super::*;
use common::types::{OrderStatus, Symbol};
use std::sync::Mutex;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

/// What the mock broker does with one request.
#[derive(Clone)]
enum Reply {
    Http(u16, &'static str),
    /// Close the connection without answering.
    Drop,
    /// Never answer, so that the client times out.
    Hang,
}

type Log = Arc<Mutex<Vec<String>>>;

const ORDER: &str = r#"{"id":"broker-1","status":"accepted","symbol":"AAPL","qty":"1","filled_qty":"0","side":"buy"}"#;

/// Answers the n-th request with `script[n]`, then keeps using the last one.
async fn mock(script: Vec<Reply>) -> (String, Log) {
    let listener = TcpListener::bind("127.0.0.1:0").await.expect("bind");
    let url = format!("http://{}", listener.local_addr().expect("addr"));
    let log: Log = Arc::default();
    let seen = log.clone();
    tokio::spawn(async move {
        while let Ok((mut stream, _)) = listener.accept().await {
            let request = read_request(&mut stream).await;
            let index = {
                let mut seen = seen.lock().expect("lock");
                seen.push(request);
                seen.len() - 1
            };
            match script[index.min(script.len() - 1)].clone() {
                Reply::Http(code, body) => {
                    let reply = format!(
                        "HTTP/1.1 {code} Mock\r\nconnection: close\r\ncontent-type: \
                         application/json\r\ncontent-length: {}\r\n\r\n{body}",
                        body.len()
                    );
                    let _ = stream.write_all(reply.as_bytes()).await;
                }
                Reply::Drop => drop(stream),
                Reply::Hang => {
                    tokio::spawn(async move {
                        tokio::time::sleep(Duration::from_secs(30)).await;
                        drop(stream);
                    });
                }
            }
        }
    });
    (url, log)
}

async fn read_request(stream: &mut TcpStream) -> String {
    let mut data = Vec::new();
    let mut buffer = [0u8; 2048];
    loop {
        let read = stream.read(&mut buffer).await.unwrap_or(0);
        data.extend_from_slice(&buffer[..read]);
        let text = String::from_utf8_lossy(&data).to_string();
        let complete = text.split_once("\r\n\r\n").is_some_and(|(head, body)| {
            let length = head
                .to_ascii_lowercase()
                .lines()
                .find_map(|l| l.strip_prefix("content-length:")?.trim().parse().ok())
                .unwrap_or(0usize);
            body.len() >= length
        });
        if complete || read == 0 {
            return text;
        }
    }
}

fn config(url: &str, paper_trading: bool) -> ExecutionConfig {
    ExecutionConfig {
        exchange_api_url: url.to_string(),
        api_key: Some("test-key".into()),
        api_secret: Some("test-secret".into()),
        rate_limit_per_second: 1000,
        retry_attempts: 3,
        retry_delay_ms: 1,
        paper_trading,
        max_slippage_bps: 50.0,
    }
}

struct AllowAll;
impl PreTradeCheck for AllowAll {
    fn check(&self, _order: &Order) -> Result<()> {
        Ok(())
    }
}

/// A sending router pointed at the mock broker.
fn router(url: &str) -> OrderRouter {
    OrderRouter::build(config(url, false), None, Duration::from_millis(200))
        .expect("router")
        .with_pre_trade_check(Arc::new(AllowAll))
}

fn order(client_order_id: &str) -> Order {
    Order {
        order_id: "o".into(),
        client_order_id: client_order_id.into(),
        symbol: Symbol("AAPL".into()),
        side: Side::Bid,
        order_type: OrderType::Market,
        quantity: Quantity(1.0),
        price: None,
        stop_price: None,
        status: OrderStatus::Pending,
        filled_quantity: Quantity(0.0),
        average_price: None,
        created_at: chrono::Utc::now(),
        updated_at: chrono::Utc::now(),
    }
}

/// "METHOD path" of every request received.
fn lines(log: &Log) -> Vec<String> {
    log.lock()
        .expect("lock")
        .iter()
        .map(|r| {
            let mut words = r.split_whitespace();
            format!(
                "{} {}",
                words.next().unwrap_or(""),
                words.next().unwrap_or("")
            )
        })
        .collect()
}

const POST: &str = "POST /v2/orders";
const LOOKUP: &str = "GET /v2/orders:by_client_order_id?client_order_id=cid-1";

#[tokio::test]
async fn sends_client_order_id_to_a_single_v2_path() {
    let (url, log) = mock(vec![Reply::Http(200, ORDER)]).await;
    let response = router(&format!("{url}/v2"))
        .route(order("cid-1"), None)
        .await;
    assert!(response.is_ok(), "{response:?}");
    assert_eq!(lines(&log), [POST]);
    assert!(log.lock().expect("lock")[0].contains(r#""client_order_id":"cid-1""#));
}

#[tokio::test]
async fn generated_client_order_id_is_reused_on_retry() {
    let (url, log) = mock(vec![Reply::Http(429, "{}"), Reply::Http(200, ORDER)]).await;
    assert!(router(&url).route(order(""), None).await.is_ok());
    let log = log.lock().expect("lock");
    let ids: Vec<_> = log
        .iter()
        .filter_map(|r| r.split(r#""client_order_id":""#).nth(1)?.split('"').next())
        .collect();
    assert_eq!(ids.len(), 2);
    assert!(!ids[0].is_empty());
    assert_eq!(ids[0], ids[1]);
}

#[tokio::test]
async fn other_client_errors_are_not_retried() {
    for code in [400, 401, 403, 404, 422] {
        let (url, log) = mock(vec![Reply::Http(code, "{}")]).await;
        assert!(router(&url).route(order("cid-1"), None).await.is_err());
        assert_eq!(lines(&log), [POST], "status {code}");
    }
}

#[tokio::test]
async fn unreadable_reply_after_acceptance_is_not_retried() {
    let (url, log) = mock(vec![Reply::Http(200, "garbage")]).await;
    let result = router(&url).route(order("cid-1"), None).await;
    assert!(matches!(result, Err(TradingError::Execution(_))));
    assert_eq!(lines(&log), [POST]);
}

#[tokio::test]
async fn ambiguous_failure_finds_the_order_instead_of_resending() {
    for failure in [Reply::Drop, Reply::Hang, Reply::Http(503, "{}")] {
        let (url, log) = mock(vec![failure, Reply::Http(200, ORDER)]).await;
        let response = router(&url).route(order("cid-1"), None).await;
        assert!(matches!(response, Ok(r) if r.id == "broker-1"));
        assert_eq!(lines(&log), [POST, LOOKUP]);
    }
}

#[tokio::test]
async fn resends_only_after_the_broker_says_it_has_no_such_order() {
    let (url, log) = mock(vec![
        Reply::Drop,
        Reply::Http(404, "{}"),
        Reply::Http(200, ORDER),
    ])
    .await;
    assert!(router(&url).route(order("cid-1"), None).await.is_ok());
    assert_eq!(lines(&log), [POST, LOOKUP, POST]);
}

#[tokio::test]
async fn never_resends_while_the_lookup_fails() {
    let (url, log) = mock(vec![Reply::Drop, Reply::Http(500, "{}")]).await;
    let result = router(&url).route(order("cid-1"), None).await;
    assert!(matches!(result, Err(TradingError::Execution(m)) if m.contains("unknown")));
    assert_eq!(lines(&log), [POST, LOOKUP, LOOKUP, LOOKUP]);
}

#[tokio::test]
async fn duplicate_id_rejection_after_ambiguity_returns_the_first_order() {
    let (url, log) = mock(vec![
        Reply::Drop,
        Reply::Http(404, "{}"),
        Reply::Http(422, "{}"),
        Reply::Http(200, ORDER),
    ])
    .await;
    assert!(router(&url).route(order("cid-1"), None).await.is_ok());
    assert_eq!(lines(&log), [POST, LOOKUP, POST, LOOKUP]);
}

#[tokio::test]
async fn connection_refused_is_retried_then_reported_as_unknown() {
    let port = {
        let listener = std::net::TcpListener::bind("127.0.0.1:0").expect("bind");
        listener.local_addr().expect("addr").port()
    };
    let result = router(&format!("http://127.0.0.1:{port}"))
        .route(order("cid-1"), None)
        .await;
    assert!(matches!(result, Err(TradingError::Execution(_))));
}

#[tokio::test]
async fn cancel_succeeds_only_on_a_success_status() {
    let (url, _) = mock(vec![Reply::Http(204, "")]).await;
    assert!(router(&url).cancel_order("abc-1").await.is_ok());
    for code in [403, 404, 422, 500] {
        let (url, _) = mock(vec![Reply::Http(code, "{}")]).await;
        assert!(router(&url).cancel_order("abc-1").await.is_err(), "{code}");
    }
}

#[tokio::test]
async fn path_like_order_ids_never_reach_the_broker() {
    let (url, log) = mock(vec![Reply::Http(204, "")]).await;
    for id in ["", "../positions", "a/b", "a?x=1"] {
        assert!(router(&url).cancel_order(id).await.is_err());
        assert!(router(&url).get_order_status(id).await.is_err());
    }
    assert!(lines(&log).is_empty());
}

#[tokio::test]
async fn redirects_are_not_followed_with_credentials() {
    let (url, log) = mock(vec![Reply::Http(307, "")]).await;
    assert!(router(&url).route(order("cid-1"), None).await.is_err());
    assert_eq!(lines(&log).len(), 1);
}

#[tokio::test]
async fn dry_run_sends_nothing_and_is_never_filled() {
    let (url, log) = mock(vec![Reply::Http(200, ORDER)]).await;
    let dry = OrderRouter::new(config(&url, true)).expect("router");
    let response = dry.route(order("cid-1"), None).await.expect("dry run");
    assert_eq!(response.status, DRY_RUN_STATUS);
    assert_eq!(response.filled_qty, "0");
    assert!(dry.cancel_order(&response.id).await.is_ok());
    assert!(dry.cancel_order("real-looking-id").await.is_err());
    assert!(dry.get_order_status(&response.id).await.is_err());
    assert!(lines(&log).is_empty());
}

#[tokio::test]
async fn live_orders_are_denied_without_a_risk_check() {
    let (url, log) = mock(vec![Reply::Http(200, ORDER)]).await;
    let unchecked = OrderRouter::new(config(&url, false)).expect("router");
    let result = unchecked.route(order("cid-1"), None).await;
    assert!(matches!(result, Err(TradingError::RiskCheck(_))));
    assert!(lines(&log).is_empty());
}

#[tokio::test]
async fn service_consults_the_risk_check_in_dry_run_too() {
    let paper = "https://paper-api.alpaca.markets/v2";
    let denied = crate::ExecutionEngineService::new(config(paper, true), Arc::new(DenyAll))
        .await
        .expect("service");
    let result = denied.submit_order(order("cid-1")).await;
    assert!(matches!(result, Err(TradingError::RiskCheck(_))));

    let allowed = crate::ExecutionEngineService::new(config(paper, true), Arc::new(AllowAll))
        .await
        .expect("service");
    let response = allowed.submit_order(order("cid-1")).await;
    assert!(matches!(response, Ok(r) if r.status == DRY_RUN_STATUS));
}

#[tokio::test]
async fn live_host_is_refused_without_the_opt_in() {
    let live = config("https://api.alpaca.markets/v2", false);
    assert!(OrderRouter::build(live, None, REQUEST_TIMEOUT).is_err());
}

#[tokio::test]
async fn invalid_orders_and_zero_slices_are_rejected() {
    let dry = OrderRouter::new(config("https://paper-api.alpaca.markets", true)).expect("router");
    assert!(dry.execute_twap(order("cid-1"), 0, 1).await.is_err());
    for quantity in [f64::NAN, f64::INFINITY, 0.0, -1.0] {
        let mut bad = order("cid-1");
        bad.quantity = Quantity(quantity);
        assert!(dry.route(bad, None).await.is_err(), "{quantity}");
    }
    let mut no_price = order("cid-1");
    no_price.order_type = OrderType::Limit;
    assert!(dry.route(no_price, None).await.is_err());
}

#[tokio::test]
async fn twap_slices_of_unnamed_orders_get_distinct_ids() {
    let (url, log) = mock(vec![Reply::Http(200, ORDER)]).await;
    for _ in 0..2 {
        assert!(router(&url).execute_twap(order(""), 2, 1).await.is_ok());
    }
    let ids: std::collections::HashSet<String> = log
        .lock()
        .expect("lock")
        .iter()
        .filter_map(|r| r.split(r#""client_order_id":""#).nth(1)?.split('"').next())
        .map(str::to_string)
        .collect();
    assert_eq!(ids.len(), 4);
}
