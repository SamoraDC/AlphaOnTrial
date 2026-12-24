//! Database connection management with pooling

use crate::error::{DatabaseError, Result};
use crate::models::*;
use crate::query::{QueryBuilder, TimeInterval};
use crate::schema::Schema;

use chrono::{DateTime, Utc};
use duckdb::{Config, Connection};
use r2d2::{Pool, PooledConnection};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, PoisonError};
use std::time::Instant;

/// Type alias for connection pool
pub type ConnectionPool = Pool<ConnectionManager>;

/// Connection manager for r2d2 pooling
///
/// The file is opened once and every pooled connection is a clone of that
/// handle: opening the same file repeatedly creates independent database
/// instances that overwrite each other.
pub struct ConnectionManager {
    path: PathBuf,
    root: Mutex<Option<Connection>>,
}

impl ConnectionManager {
    /// Create a new connection manager
    pub fn new<P: AsRef<Path>>(path: P) -> Self {
        Self {
            path: path.as_ref().to_path_buf(),
            root: Mutex::new(None),
        }
    }
}

impl r2d2::ManageConnection for ConnectionManager {
    type Connection = Connection;
    type Error = duckdb::Error;

    fn connect(&self) -> std::result::Result<Self::Connection, Self::Error> {
        // A poisoned lock only means another thread panicked while cloning.
        let mut root = self.root.lock().unwrap_or_else(PoisonError::into_inner);
        if let Some(open) = root.as_ref() {
            return open.try_clone();
        }
        let config = Config::default()
            .access_mode(duckdb::AccessMode::ReadWrite)?
            .enable_object_cache(true)?;
        let open = Connection::open_with_flags(&self.path, config)?;
        let clone = open.try_clone()?;
        *root = Some(open);
        Ok(clone)
    }

    fn is_valid(&self, conn: &mut Self::Connection) -> std::result::Result<(), Self::Error> {
        conn.execute_batch("SELECT 1")?;
        Ok(())
    }

    fn has_broken(&self, _conn: &mut Self::Connection) -> bool {
        false
    }
}

/// High-level database manager with connection pooling
pub struct DatabaseManager {
    pool: Arc<ConnectionPool>,
    path: PathBuf,
}

impl DatabaseManager {
    /// Create a new database manager
    ///
    /// # Example
    ///
    /// ```no_run
    /// use database::DatabaseManager;
    ///
    /// # async fn example() -> anyhow::Result<()> {
    /// let db = DatabaseManager::new("metrics.duckdb").await?;
    /// # Ok(())
    /// # }
    /// ```
    pub async fn new<P: AsRef<Path>>(path: P) -> Result<Self> {
        let path = path.as_ref().to_path_buf();
        let manager = ConnectionManager::new(&path);

        let pool = Pool::builder()
            .max_size(10) // Maximum 10 connections
            .min_idle(Some(2)) // Keep at least 2 idle connections
            .build(manager)?;

        Ok(Self {
            pool: Arc::new(pool),
            path,
        })
    }

    /// Initialize database schema
    ///
    /// This creates all necessary tables and indexes if they don't exist.
    pub async fn initialize(&self) -> Result<()> {
        let start = Instant::now();
        tracing::info!("Initializing database schema...");

        let conn = self.get_connection()?;
        Schema::create_all(&conn)?;

        let elapsed = start.elapsed();
        tracing::info!("Database initialized in {:?}", elapsed);
        metrics::counter!("database_initialized_total").increment(1);

        Ok(())
    }

    /// Get a pooled connection
    pub fn get_connection(&self) -> Result<PooledConnection<ConnectionManager>> {
        self.pool.get().map_err(DatabaseError::from)
    }

    /// Insert a single metric
    ///
    /// # Example
    ///
    /// ```no_run
    /// use database::{DatabaseManager, MetricRecord};
    /// use chrono::Utc;
    ///
    /// # async fn example(db: &DatabaseManager) -> anyhow::Result<()> {
    /// let metric = MetricRecord {
    ///     timestamp: Utc::now(),
    ///     metric_name: "price".to_string(),
    ///     value: 50000.0,
    ///     symbol: Some("BTC/USD".to_string()),
    ///     labels: None,
    /// };
    /// db.insert_metric(&metric).await?;
    /// # Ok(())
    /// # }
    /// ```
    pub async fn insert_metric(&self, metric: &MetricRecord) -> Result<()> {
        let conn = self.get_connection()?;
        let labels_json = metric
            .labels
            .as_ref()
            .map(serde_json::to_string)
            .transpose()?;

        conn.execute(
            "INSERT INTO trading_metrics (timestamp, metric_name, value, symbol, labels) VALUES (?, ?, ?, ?, ?)",
            duckdb::params![
                metric.timestamp.naive_utc(),
                &metric.metric_name,
                metric.value,
                &metric.symbol,
                labels_json
            ],
        )?;

        metrics::counter!("database_metrics_inserted_total").increment(1);
        Ok(())
    }

    /// Insert multiple metrics in a batch (high performance)
    ///
    /// # Example
    ///
    /// ```no_run
    /// use database::{DatabaseManager, MetricRecord};
    /// use chrono::Utc;
    ///
    /// # async fn example(db: &DatabaseManager) -> anyhow::Result<()> {
    /// let metrics: Vec<MetricRecord> = (0..1000)
    ///     .map(|i| MetricRecord::new("price", 50000.0 + i as f64))
    ///     .collect();
    /// db.insert_metrics(&metrics).await?;
    /// # Ok(())
    /// # }
    /// ```
    pub async fn insert_metrics(&self, metrics: &[MetricRecord]) -> Result<()> {
        if metrics.is_empty() {
            return Ok(());
        }

        let start = Instant::now();
        let mut conn = self.get_connection()?;

        // Use a transaction for better performance
        let tx = conn.transaction()?;

        for metric in metrics {
            let labels_json = metric
                .labels
                .as_ref()
                .map(serde_json::to_string)
                .transpose()?;

            tx.execute(
                "INSERT INTO trading_metrics (timestamp, metric_name, value, symbol, labels) VALUES (?, ?, ?, ?, ?)",
                duckdb::params![
                    metric.timestamp.naive_utc(),
                    &metric.metric_name,
                    metric.value,
                    &metric.symbol,
                    labels_json
                ],
            )?;
        }

        tx.commit()?;

        let elapsed = start.elapsed();
        metrics::counter!("database_metrics_inserted_total").increment(metrics.len() as u64);
        metrics::histogram!("database_batch_insert_duration_ms").record(elapsed.as_millis() as f64);

        tracing::debug!("Inserted {} metrics in {:?}", metrics.len(), elapsed);
        Ok(())
    }

    /// Get metrics with filtering
    ///
    /// # Arguments
    ///
    /// * `metric_name` - Name of the metric to retrieve
    /// * `symbol` - Optional symbol filter
    /// * `start_time` - Optional start time filter
    /// * `limit` - Maximum number of records to return
    pub async fn get_metrics(
        &self,
        metric_name: &str,
        symbol: Option<&str>,
        start_time: Option<DateTime<Utc>>,
        limit: i64,
    ) -> Result<Vec<MetricRecord>> {
        let conn = self.get_connection()?;
        let query = QueryBuilder::new().select_metrics(metric_name, symbol, start_time, limit);

        let mut stmt = conn.prepare(&query)?;
        let rows = stmt.query_map([], |row| {
            Ok(MetricRecord {
                timestamp: row.get(0)?,
                metric_name: row.get(1)?,
                value: row.get(2)?,
                symbol: row.get(3)?,
                labels: row
                    .get::<_, Option<String>>(4)?
                    .and_then(|s| serde_json::from_str(&s).ok()),
            })
        })?;

        rows.collect::<std::result::Result<Vec<_>, _>>()
            .map_err(DatabaseError::from)
    }

    /// Insert a candle record
    pub async fn insert_candle(&self, candle: &CandleRecord) -> Result<()> {
        let conn = self.get_connection()?;

        conn.execute(
            "INSERT INTO trading_candles (timestamp, symbol, open, high, low, close, volume, trade_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            duckdb::params![
                candle.timestamp.naive_utc(),
                &candle.symbol,
                candle.open,
                candle.high,
                candle.low,
                candle.close,
                candle.volume,
                candle.trade_count
            ],
        )?;

        metrics::counter!("database_candles_inserted_total").increment(1);
        Ok(())
    }

    /// Get candles with filtering
    pub async fn get_candles(
        &self,
        symbol: &str,
        interval: TimeInterval,
        start_time: Option<DateTime<Utc>>,
        limit: i64,
    ) -> Result<Vec<CandleRecord>> {
        let conn = self.get_connection()?;
        let query = QueryBuilder::new().select_candles(symbol, interval, start_time, limit);

        let mut stmt = conn.prepare(&query)?;
        let rows = stmt.query_map([], |row| {
            Ok(CandleRecord {
                timestamp: row.get(0)?,
                symbol: row.get(1)?,
                open: row.get(2)?,
                high: row.get(3)?,
                low: row.get(4)?,
                close: row.get(5)?,
                volume: row.get(6)?,
                trade_count: row.get(7)?,
            })
        })?;

        rows.collect::<std::result::Result<Vec<_>, _>>()
            .map_err(DatabaseError::from)
    }

    /// Get aggregated metrics
    pub async fn get_aggregated_metrics(
        &self,
        metric_name: &str,
        interval: TimeInterval,
        start_time: Option<DateTime<Utc>>,
        aggregation: &str,
    ) -> Result<Vec<AggregatedMetric>> {
        const KNOWN: [&str; 9] = [
            "avg", "average", "sum", "total", "min", "minimum", "max", "maximum", "count",
        ];
        if !KNOWN.contains(&aggregation.to_lowercase().as_str()) {
            return Err(DatabaseError::invalid_param(format!(
                "unknown aggregation: {aggregation:?}"
            )));
        }

        let conn = self.get_connection()?;
        let query =
            QueryBuilder::new().aggregate_metrics(metric_name, interval, start_time, aggregation);

        let mut stmt = conn.prepare(&query)?;
        let rows = stmt.query_map([], |row| {
            Ok(AggregatedMetric {
                time_bucket: row.get(0)?,
                metric_name: row.get(1)?,
                symbol: row.get(2)?,
                value: row.get(3)?,
                count: row.get(4)?,
            })
        })?;

        rows.collect::<std::result::Result<Vec<_>, _>>()
            .map_err(DatabaseError::from)
    }

    /// Log a system event and return its generated id
    pub async fn log_event(&self, event: &SystemEvent) -> Result<i64> {
        let conn = self.get_connection()?;
        let details_json = event
            .details
            .as_ref()
            .map(serde_json::to_string)
            .transpose()?;

        let id = conn.query_row(
            "INSERT INTO system_events (timestamp, event_type, severity, message, details) VALUES (?, ?, ?, ?, ?) RETURNING id",
            duckdb::params![
                event.timestamp.naive_utc(),
                &event.event_type,
                &event.severity,
                &event.message,
                details_json
            ],
            |row| row.get(0),
        )?;

        metrics::counter!("database_events_logged_total").increment(1);
        Ok(id)
    }

    /// Get database statistics
    pub async fn get_table_stats(&self) -> Result<Vec<TableStats>> {
        let conn = self.get_connection()?;
        let query = QueryBuilder::new().table_statistics();

        let mut stmt = conn.prepare(&query)?;
        let rows = stmt.query_map([], |row| {
            Ok(TableStats {
                table_name: row.get(0)?,
                row_count: row.get(1)?,
                min_timestamp: row.get(2)?,
                max_timestamp: row.get(3)?,
                size_bytes: row.get(4)?,
            })
        })?;

        rows.collect::<std::result::Result<Vec<_>, _>>()
            .map_err(DatabaseError::from)
    }

    /// Optimize database (run VACUUM and CHECKPOINT)
    pub async fn optimize(&self) -> Result<()> {
        let start = Instant::now();
        tracing::info!("Optimizing database...");

        let conn = self.get_connection()?;
        conn.execute_batch("VACUUM; CHECKPOINT;")?;

        let elapsed = start.elapsed();
        tracing::info!("Database optimized in {:?}", elapsed);
        metrics::counter!("database_optimizations_total").increment(1);

        Ok(())
    }

    /// Get database file path
    pub fn path(&self) -> &Path {
        &self.path
    }

    /// Get connection pool statistics
    pub fn pool_stats(&self) -> r2d2::State {
        self.pool.state()
    }
}
