//! HTTP conversation with the broker, including safe order resubmission.

use crate::retry::RetryPolicy;
use crate::router::{AlpacaOrderRequest, AlpacaOrderResponse};
use common::{Result, TradingError};
use governor::{
    clock::DefaultClock,
    state::{InMemoryState, NotKeyed},
    RateLimiter,
};
use reqwest::{Client, RequestBuilder, Response, StatusCode};

pub(crate) type Limiter = RateLimiter<NotKeyed, InMemoryState, DefaultClock>;

pub(crate) struct Broker {
    pub(crate) client: Client,
    pub(crate) origin: String,
    pub(crate) api_key: String,
    pub(crate) api_secret: String,
}

/// Outcome of one POST.
enum Attempt {
    Accepted(AlpacaOrderResponse),
    /// The broker did not process the request (429); resending is safe.
    Throttled(TradingError),
    /// The order may or may not exist at the broker.
    Ambiguous(TradingError),
    /// Definitive: never resend.
    Refused(StatusCode, TradingError),
    Fatal(TradingError),
}

fn transport(context: &str, error: &reqwest::Error) -> TradingError {
    TradingError::Network(format!("{context}: {error}"))
}

/// Timeouts, connection failures and connections lost mid-request.
fn is_transient(error: &reqwest::Error) -> bool {
    error.is_timeout() || error.is_connect() || error.is_request()
}

async fn rejection(context: &str, response: Response) -> TradingError {
    let status = response.status();
    let body = response
        .text()
        .await
        .unwrap_or_else(|_| "<unreadable body>".to_string());
    TradingError::Exchange(format!("{context}: {status} - {body}"))
}

async fn order_body(response: Response) -> Result<AlpacaOrderResponse> {
    response
        .json()
        .await
        .map_err(|e| TradingError::Parse(format!("Response parse error: {e}")))
}

impl Broker {
    async fn send(&self, limiter: &Limiter, request: RequestBuilder) -> reqwest::Result<Response> {
        limiter.until_ready().await;
        request
            .header("APCA-API-KEY-ID", &self.api_key)
            .header("APCA-API-SECRET-KEY", &self.api_secret)
            .send()
            .await
    }

    async fn post_once(&self, limiter: &Limiter, order: &AlpacaOrderRequest) -> Attempt {
        let url = format!("{}/v2/orders", self.origin);
        let request = self.client.post(url).json(order);
        let response = match self.send(limiter, request).await {
            Ok(response) => response,
            Err(e) if is_transient(&e) => return Attempt::Ambiguous(transport("submit", &e)),
            Err(e) => return Attempt::Fatal(transport("submit", &e)),
        };

        let status = response.status();
        if status.is_success() {
            return match order_body(response).await {
                Ok(order_response) => Attempt::Accepted(order_response),
                Err(e) => Attempt::Fatal(TradingError::Execution(format!(
                    "order '{}' was accepted but the reply is unreadable; \
                     do not resubmit it, look it up: {e}",
                    order.client_order_id
                ))),
            };
        }

        let error = rejection("Order rejected", response).await;
        if status == StatusCode::TOO_MANY_REQUESTS {
            Attempt::Throttled(error)
        } else if status.is_server_error() {
            Attempt::Ambiguous(error)
        } else {
            Attempt::Refused(status, error)
        }
    }

    /// `Ok(None)` means the broker answered that it has no such order.
    async fn find_by_client_order_id(
        &self,
        limiter: &Limiter,
        client_order_id: &str,
    ) -> Result<Option<AlpacaOrderResponse>> {
        let url = format!("{}/v2/orders:by_client_order_id", self.origin);
        let request = self
            .client
            .get(url)
            .query(&[("client_order_id", client_order_id)]);
        let response = self
            .send(limiter, request)
            .await
            .map_err(|e| transport("order lookup", &e))?;

        match response.status() {
            StatusCode::NOT_FOUND => Ok(None),
            status if status.is_success() => order_body(response).await.map(Some),
            _ => Err(rejection("Order lookup failed", response).await),
        }
    }

    /// Submit one logical order, reusing its `client_order_id` on every try.
    ///
    /// After an ambiguous failure the order is looked up before anything is
    /// sent again. While the lookup itself fails, nothing is sent.
    pub(crate) async fn submit(
        &self,
        limiter: &Limiter,
        retry: &RetryPolicy,
        order: &AlpacaOrderRequest,
    ) -> Result<AlpacaOrderResponse> {
        let id = order.client_order_id.as_str();
        let mut maybe_sent = false;
        let mut attempts = 0;

        loop {
            attempts += 1;
            let failure = match self.post_once(limiter, order).await {
                Attempt::Accepted(response) => return Ok(response),
                Attempt::Fatal(error) => return Err(error),
                Attempt::Refused(status, error) => {
                    // "duplicate client_order_id" after an ambiguous try means
                    // the earlier one arrived.
                    if maybe_sent && status == StatusCode::UNPROCESSABLE_ENTITY {
                        if let Ok(Some(found)) = self.find_by_client_order_id(limiter, id).await {
                            return Ok(found);
                        }
                    }
                    return Err(error);
                }
                Attempt::Throttled(error) => error,
                Attempt::Ambiguous(error) => {
                    maybe_sent = true;
                    error
                }
            };
            tracing::warn!("order '{id}' attempt {attempts} failed: {failure}");

            // Wait, then make sure it is safe to send again.
            loop {
                let out_of_attempts = attempts >= retry.max_attempts();
                if !(out_of_attempts && !maybe_sent) {
                    tokio::time::sleep(retry.delay(attempts)).await;
                }
                if !maybe_sent {
                    if out_of_attempts {
                        return Err(failure);
                    }
                    break;
                }
                match self.find_by_client_order_id(limiter, id).await {
                    Ok(Some(found)) => return Ok(found),
                    Ok(None) if !out_of_attempts => break,
                    Err(e) if !out_of_attempts => {
                        attempts += 1;
                        tracing::warn!("order '{id}' state unknown, not resending: {e}");
                    }
                    _ => {
                        return Err(TradingError::Execution(format!(
                            "state of order '{id}' is unknown; check the broker \
                             before sending anything else. Last failure: {failure}"
                        )));
                    }
                }
            }
        }
    }

    pub(crate) async fn status(
        &self,
        limiter: &Limiter,
        order_id: &str,
    ) -> Result<AlpacaOrderResponse> {
        let url = format!("{}/v2/orders/{order_id}", self.origin);
        let response = self
            .send(limiter, self.client.get(url))
            .await
            .map_err(|e| transport("order status", &e))?;
        if !response.status().is_success() {
            return Err(rejection("Order status failed", response).await);
        }
        order_body(response).await
    }

    pub(crate) async fn cancel(&self, limiter: &Limiter, order_id: &str) -> Result<()> {
        let url = format!("{}/v2/orders/{order_id}", self.origin);
        let response = self
            .send(limiter, self.client.delete(url))
            .await
            .map_err(|e| transport("cancel", &e))?;
        if !response.status().is_success() {
            return Err(rejection("Cancel failed", response).await);
        }
        Ok(())
    }
}
