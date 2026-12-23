use common::{messaging::Message, Result, TradingError};

pub struct MarketDataPublisher {
    address: String,
}

impl MarketDataPublisher {
    pub fn new(address: &str) -> Result<Self> {
        Ok(Self {
            address: address.to_string(),
        })
    }

    /// Publishing is not implemented: this always fails.
    pub fn publish(&self, _message: Message) -> Result<()> {
        Err(TradingError::MarketData(format!(
            "not implemented: nothing is published to {}",
            self.address
        )))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn publish_reports_not_implemented() {
        let publisher = MarketDataPublisher::new("tcp://127.0.0.1:1");
        let result = publisher.and_then(|p| p.publish(Message::Shutdown));
        assert!(
            matches!(result, Err(TradingError::MarketData(m)) if m.contains("not implemented"))
        );
    }
}
