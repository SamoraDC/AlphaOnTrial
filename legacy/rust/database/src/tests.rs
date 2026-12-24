//! Integration tests for the database module

#[cfg(test)]
mod integration_tests {
    use crate::*;
    use chrono::{Duration, Utc};
    use tempfile::TempDir;

    /// A database in its own directory. DuckDB rejects the empty file that
    /// `NamedTempFile` would create.
    async fn database() -> (TempDir, DatabaseManager) {
        let dir = TempDir::new().unwrap();
        let db = DatabaseManager::new(dir.path().join("test.duckdb"))
            .await
            .unwrap();
        db.initialize().await.unwrap();
        (dir, db)
    }

    #[tokio::test]
    async fn test_full_workflow() {
        let (_dir, db) = database().await;

        // Insert metrics
        let metrics: Vec<MetricRecord> = (0..50)
            .map(|i| {
                MetricRecord::new("price", 50000.0 + i as f64)
                    .with_symbol("BTC/USD")
                    .add_label("exchange", "alpaca")
            })
            .collect();

        db.insert_metrics(&metrics).await.unwrap();

        // Query metrics
        let retrieved = db
            .get_metrics("price", Some("BTC/USD"), None, 100)
            .await
            .unwrap();
        assert_eq!(retrieved.len(), 50);

        // Verify values
        assert!(retrieved.iter().any(|m| m.value == 50000.0));
        assert!(retrieved
            .iter()
            .all(|m| m.symbol == Some("BTC/USD".to_string())));
    }

    #[tokio::test]
    async fn test_candle_operations() {
        let (_dir, db) = database().await;

        // Insert candles
        let now = Utc::now();
        for i in 0..10 {
            let candle = CandleRecord::new(
                now - Duration::minutes(i),
                "ETH/USD",
                3000.0,
                3100.0,
                2900.0,
                3050.0,
                1000000,
            );
            db.insert_candle(&candle).await.unwrap();
        }

        // Query candles
        let candles = db
            .get_candles("ETH/USD", TimeInterval::Minute, None, 100)
            .await
            .unwrap();

        assert!(!candles.is_empty());
        assert!(candles.iter().all(|c| c.symbol == "ETH/USD"));
    }

    #[tokio::test]
    async fn test_event_logging() {
        let (_dir, db) = database().await;

        // Log events
        let event1 = SystemEvent::info("System started");
        let event2 = SystemEvent::warning("High latency detected");
        let event3 = SystemEvent::error("Connection failed");

        db.log_event(&event1).await.unwrap();
        db.log_event(&event2).await.unwrap();
        let id = db.log_event(&event3).await.unwrap();

        assert!(id > 0);
    }

    #[tokio::test]
    async fn test_aggregated_metrics() {
        let (_dir, db) = database().await;

        // Insert metrics over time
        let now = Utc::now();
        for i in 0..100 {
            let mut metric = MetricRecord::new("latency", (i % 10) as f64);
            metric.timestamp = now - Duration::minutes(i);
            metric.symbol = Some("BTC/USD".to_string());
            db.insert_metric(&metric).await.unwrap();
        }

        // Get aggregated metrics
        let aggregated = db
            .get_aggregated_metrics("latency", TimeInterval::Hour, None, "avg")
            .await
            .unwrap();

        assert!(!aggregated.is_empty());
    }

    #[tokio::test]
    async fn test_table_statistics() {
        let (_dir, db) = database().await;

        // Insert some data
        let metric = MetricRecord::new("test", 42.0);
        db.insert_metric(&metric).await.unwrap();

        // Get statistics
        let stats = db.get_table_stats().await.unwrap();
        assert!(!stats.is_empty());
        assert!(stats.iter().any(|s| s.table_name == "trading_metrics"));
    }

    #[tokio::test]
    async fn test_connection_pool() {
        let (_dir, db) = database().await;

        // Several pooled connections writing through one database instance
        let db = std::sync::Arc::new(db);
        let mut handles = vec![];

        for i in 0..5 {
            let db_clone = db.clone();
            let handle = tokio::spawn(async move {
                let metric = MetricRecord::new("concurrent_test", i as f64);
                db_clone.insert_metric(&metric).await
            });
            handles.push(handle);
        }

        for handle in handles {
            assert!(handle.await.unwrap().is_ok());
        }

        // Verify all were inserted
        let metrics = db
            .get_metrics("concurrent_test", None, None, 100)
            .await
            .unwrap();
        assert_eq!(metrics.len(), 5);
    }

    #[tokio::test]
    async fn test_database_optimization() {
        let (_dir, db) = database().await;

        // Insert data
        let metrics: Vec<MetricRecord> = (0..1000)
            .map(|i| MetricRecord::new("opt_test", i as f64))
            .collect();
        db.insert_metrics(&metrics).await.unwrap();

        // Run optimization
        assert!(db.optimize().await.is_ok());
    }

    #[tokio::test]
    async fn test_time_range_queries() {
        let (_dir, db) = database().await;

        // The column keeps microseconds, so compare at that precision.
        let now = chrono::DateTime::from_timestamp_micros(Utc::now().timestamp_micros()).unwrap();
        let hour_ago = now - Duration::hours(1);

        // Insert metrics with timestamps
        for i in 0..100 {
            let mut metric = MetricRecord::new("time_test", i as f64);
            metric.timestamp = now - Duration::minutes(i);
            db.insert_metric(&metric).await.unwrap();
        }

        // Query with time range
        let recent = db
            .get_metrics("time_test", None, Some(hour_ago), 1000)
            .await
            .unwrap();

        assert_eq!(recent.len(), 61); // minutes 0..=60: the start bound is inclusive
        assert!(recent.iter().all(|m| m.timestamp >= hour_ago));
    }

    #[tokio::test]
    async fn metric_without_symbol_is_stored() {
        let (_dir, db) = database().await;
        let metric = MetricRecord::new("no_symbol", 1.0);
        db.insert_metric(&metric).await.unwrap();
        // Two samples at one instant are both kept.
        db.insert_metric(&metric).await.unwrap();
        let rows = db.get_metrics("no_symbol", None, None, 10).await.unwrap();
        assert_eq!(rows.len(), 2);
        assert!(rows.iter().all(|m| m.symbol.is_none()));
    }

    #[tokio::test]
    async fn timestamps_round_trip_through_every_reader() {
        let (_dir, db) = database().await;
        let at = chrono::DateTime::from_timestamp(1_700_000_000, 123_456_000).unwrap();

        let mut metric = MetricRecord::new("m", 2.0).with_symbol("A");
        metric.timestamp = at;
        db.insert_metric(&metric).await.unwrap();
        db.insert_candle(&CandleRecord::new(at, "A", 1.0, 2.0, 0.5, 1.5, 10))
            .await
            .unwrap();

        let metrics = db.get_metrics("m", Some("A"), Some(at), 10).await.unwrap();
        assert_eq!(metrics[0].timestamp, at);
        let candles = db
            .get_candles("A", TimeInterval::Second, None, 10)
            .await
            .unwrap();
        assert_eq!(candles[0].timestamp.timestamp(), at.timestamp());
        let buckets = db
            .get_aggregated_metrics("m", TimeInterval::Second, None, "count")
            .await
            .unwrap();
        assert_eq!(buckets[0].value, 1.0);
        let stats = db.get_table_stats().await.unwrap();
        let row = stats.iter().find(|s| s.table_name == "trading_metrics");
        assert_eq!(row.and_then(|s| s.min_timestamp), Some(at));
        assert!(db
            .get_aggregated_metrics("m", TimeInterval::Second, None, "median?")
            .await
            .is_err());
    }

    #[tokio::test]
    async fn candle_open_and_close_follow_time_not_insertion_order() {
        let (_dir, db) = database().await;
        let start = chrono::DateTime::from_timestamp(1_700_000_040, 0).unwrap();
        for (offset, price) in [(30, 3.0), (10, 1.0), (20, 2.0)] {
            let at = start + Duration::seconds(offset);
            db.insert_candle(&CandleRecord::new(at, "A", price, price, price, price, 1))
                .await
                .unwrap();
        }
        let bars = db
            .get_candles("A", TimeInterval::Minute, None, 10)
            .await
            .unwrap();
        assert_eq!(bars.len(), 1);
        assert_eq!((bars[0].open, bars[0].close, bars[0].volume), (1.0, 3.0, 3));
    }

    #[tokio::test]
    async fn pooled_connections_share_one_database() {
        let (_dir, db) = database().await;
        let writer = db.get_connection().unwrap();
        let reader = db.get_connection().unwrap();
        writer
            .execute_batch("CREATE TABLE t(x INT); INSERT INTO t VALUES (1)")
            .unwrap();
        let rows: i64 = reader
            .query_row("SELECT COUNT(*) FROM t", [], |row| row.get(0))
            .unwrap();
        assert_eq!(rows, 1);
    }
}
