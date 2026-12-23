"""
Tests for DuckDB Time-Series Storage

Behaviour only: wall-clock targets were removed because they measure the machine.
"""

import pytest
import pytest_asyncio
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
import tempfile

pytest.importorskip("aiohttp")
pytest.importorskip("aiosqlite")
pytest.importorskip("duckdb")
pytest.importorskip("fastapi")

from src.observability.storage.duckdb_client import DuckDBClient, duckdb_session
from src.observability.storage.schemas import (
    MetricRecord,
    CandleRecord,
    PerformanceRecord,
    TimeInterval,
)


@pytest_asyncio.fixture
async def temp_db():
    """Create temporary database for testing"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.duckdb"
        client = DuckDBClient(str(db_path))
        await client.initialize()
        yield client
        await client.close()


@pytest.mark.asyncio
class TestDuckDBClient:
    """Test DuckDB client functionality"""

    async def test_initialization(self, temp_db):
        """Test database initialization"""
        stats = await temp_db.get_table_stats()
        assert "trading_metrics" in stats
        assert "candles" in stats
        assert "performance_history" in stats
        assert stats["trading_metrics"]["row_count"] == 0

    async def test_insert_single_metric(self, temp_db):
        """Test single metric insertion"""
        metric = MetricRecord(
            timestamp=datetime.utcnow(),
            metric_name="test_latency",
            value=42.5,
            symbol="BTC/USD",
            labels={"exchange": "test"},
        )

        await temp_db.insert_metric(metric)

        metrics = await temp_db.get_metrics(
            "test_latency",
            datetime.utcnow() - timedelta(hours=1),
        )
        assert len(metrics) == 1
        assert metrics[0]["value"] == 42.5
        assert metrics[0]["symbol"] == "BTC/USD"

    async def test_batch_metric_insertion(self, temp_db):
        """Every record of a batch is stored"""
        now = datetime.utcnow()
        metrics = [
            MetricRecord(
                timestamp=now - timedelta(seconds=i),
                metric_name="price",
                value=100.0 + i,
                symbol="BTC/USD",
            )
            for i in range(1000)
        ]

        await temp_db.insert_metrics(metrics)

        # Verify all inserted
        result = await temp_db.get_metrics(
            "price",
            now - timedelta(hours=1),
            limit=2000,
        )
        assert len(result) == 1000

    async def test_insert_candles(self, temp_db):
        """Test candle insertion and querying"""
        now = datetime.utcnow()
        candles = [
            CandleRecord(
                timestamp=now - timedelta(minutes=i),
                symbol="ETH/USD",
                open=2000.0 + i,
                high=2010.0 + i,
                low=1990.0 + i,
                close=2005.0 + i,
                volume=1000000,
            )
            for i in range(100)
        ]

        await temp_db.insert_candles(candles)

        # Query with 1-minute interval
        result = await temp_db.get_candles(
            "ETH/USD",
            TimeInterval.MINUTE,
            now - timedelta(hours=2),
        )
        assert len(result) > 0
        assert "open" in result[0]
        assert "volume" in result[0]

    async def test_performance_tracking(self, temp_db):
        """Test performance record insertion"""
        record = PerformanceRecord(
            timestamp=datetime.utcnow(),
            portfolio_value=100000.0,
            pnl=1500.0,
            sharpe_ratio=2.5,
            max_drawdown=-0.05,
            win_rate=0.65,
            total_trades=150,
        )

        await temp_db.insert_performance(record)

        summary = await temp_db.get_performance_summary(
            datetime.utcnow() - timedelta(hours=1),
        )
        assert summary["total_pnl"] == 1500.0
        assert summary["avg_sharpe"] == 2.5

    async def test_time_bucketing(self, temp_db):
        """Test time-bucketed aggregations"""
        now = datetime.utcnow()

        # Insert metrics every second for 5 minutes
        metrics = [
            MetricRecord(
                timestamp=now - timedelta(seconds=i),
                metric_name="latency",
                value=10.0 + (i % 20),  # Varying values
                symbol="BTC/USD",
            )
            for i in range(300)  # 5 minutes
        ]
        await temp_db.insert_metrics(metrics)

        # Query with 1-minute buckets
        result = await temp_db.get_aggregated_metrics(
            "latency",
            TimeInterval.MINUTE,
            now - timedelta(minutes=10),
            aggregation="avg",
        )

        assert len(result) >= 5  # At least 5 minute buckets
        assert "value" in result[0]
        assert "sample_count" in result[0]

    async def test_concurrent_calls_share_the_connection(self, temp_db):
        """Overlapping writes and reads must all succeed and lose nothing"""
        start = datetime.utcnow() - timedelta(minutes=1)

        async def write_and_read(worker):
            await temp_db.insert_metrics([
                MetricRecord(timestamp=datetime.utcnow(), metric_name=f"m{worker}",
                             value=float(i))
                for i in range(50)
            ])
            return await temp_db.get_metrics(f"m{worker}", start)

        results = await asyncio.gather(*(write_and_read(w) for w in range(12)))

        assert [len(r) for r in results] == [50] * 12

    async def test_time_range_and_limit(self, temp_db):
        """Queries honour the start time and the row limit"""
        now = datetime.utcnow()
        await temp_db.insert_metrics([
            MetricRecord(timestamp=now - timedelta(minutes=i), metric_name="test_metric",
                         value=float(i), symbol="BTC/USD")
            for i in range(120)
        ])

        recent = await temp_db.get_metrics(
            "test_metric", now - timedelta(minutes=30, seconds=30), end_time=now)
        limited = await temp_db.get_metrics(
            "test_metric", now - timedelta(hours=3), end_time=now, limit=10)

        assert sorted(r["value"] for r in recent) == [float(i) for i in range(31)]
        assert [r["value"] for r in limited] == [float(i) for i in range(10)]

    async def test_latest_metrics(self, temp_db):
        """Test getting latest metrics"""
        now = datetime.utcnow()

        # Insert various metrics
        metrics = [
            MetricRecord(
                timestamp=now - timedelta(seconds=i),
                metric_name=f"metric_{i % 5}",
                value=float(i),
                symbol="BTC/USD",
            )
            for i in range(50)
        ]
        await temp_db.insert_metrics(metrics)

        latest = await temp_db.get_latest_metrics(limit=10)
        assert len(latest) <= 10
        assert all("metric_name" in m for m in latest)

    async def test_optimize_database(self, temp_db):
        """Test database optimization"""
        # Insert some data
        metrics = [
            MetricRecord(
                timestamp=datetime.utcnow() - timedelta(seconds=i),
                metric_name="test",
                value=float(i),
            )
            for i in range(1000)
        ]
        await temp_db.insert_metrics(metrics)

        # Optimize should complete without errors
        await temp_db.optimize()

        # Verify data still accessible
        result = await temp_db.get_metrics(
            "test",
            datetime.utcnow() - timedelta(hours=1),
        )
        assert len(result) == 1000

    async def test_context_manager(self):
        """Test async context manager"""
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.duckdb"

            async with duckdb_session(str(db_path)) as client:
                metric = MetricRecord(
                    timestamp=datetime.utcnow(),
                    metric_name="test",
                    value=123.0,
                )
                await client.insert_metric(metric)

            # Connection should be closed
            # Verify by opening new session
            async with duckdb_session(str(db_path)) as client:
                result = await client.get_metrics(
                    "test",
                    datetime.utcnow() - timedelta(hours=1),
                )
                assert len(result) == 1
