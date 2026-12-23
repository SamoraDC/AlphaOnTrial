"""Statistics printed by scripts must come from per-period returns net of costs."""

import ast
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.strategies.base import Signal, SignalType

ROOT = Path(__file__).resolve().parent.parent
SIGNAL_SCRIPTS = ["week2_validation.py", "week3_5_validation.py", "test_strategy2_simple.py"]


def close_series(values: list) -> pd.Series:
    return pd.Series(values, index=pd.date_range("2024-01-01", periods=len(values)))


def signal(ts: pd.Timestamp, kind: SignalType) -> Signal:
    return Signal(timestamp=ts, symbol="X", signal_type=kind, price=1.0)


def test_signal_returns_fill_after_the_signal_bar_and_charge_costs() -> None:
    from src.utils.signal_returns import net_returns_from_signals

    close = close_series([100, 110, 121, 133.1, 146.41])
    signals = [signal(close.index[0], SignalType.LONG), signal(close.index[2], SignalType.EXIT)]
    frame = net_returns_from_signals(close, signals, cost_bps=10.0, execution_lag=1)
    # Signal on bar 0 fills at the close of bar 1; exit on bar 2 fills at bar 3.
    np.testing.assert_allclose(frame["gross"], [0, 0, 0.1, 0.1, 0])
    np.testing.assert_allclose(frame["net"], [0, -0.001, 0.1, 0.099, 0])


def test_summary_compounds_and_annualises() -> None:
    from src.utils.signal_returns import summarize

    net = close_series([0.1, -0.1, 0.05])
    out = summarize(net, periods_per_year=252)
    assert out["total_return"] == pytest.approx(1.1 * 0.9 * 1.05 - 1)
    assert out["sharpe_ratio"] == pytest.approx(net.mean() / net.std() * np.sqrt(252))
    assert out["max_drawdown"] == pytest.approx(0.1)


@pytest.mark.parametrize("name", SIGNAL_SCRIPTS)
def test_script_uses_net_per_period_returns(name: str) -> None:
    text = (ROOT / "scripts" / name).read_text()
    assert "exit_pnls" not in text
    assert "portfolio_metrics" in text
    assert "GO TO WEEK" not in text


@pytest.mark.parametrize(
    "path",
    ["src/utils/market_regime.py", "scripts/verify_mean_reversion_disabled.py",
     "src/strategies/enhanced_momentum.py", "src/strategies/momentum_optimized.py",
     "scripts/backtest_strategy3.py", "scripts/test_strategy2.py"],
)
def test_no_unsupported_performance_claims(path: str) -> None:
    text = (ROOT / path).read_text().lower()
    for claim in ("43.3%", "best strategy", "best performing", "-283%",
                  "expected win rate", "based on empirical analysis"):
        assert claim not in text


def test_parameter_search_on_the_test_sample_is_refused() -> None:
    text = (ROOT / "scripts" / "run_ml_backtest.py").read_text()
    assert "best_sharpe" not in text


@pytest.mark.parametrize(
    "path",
    sorted(str(p.relative_to(ROOT)) for p in (ROOT / "scripts").glob("*.py")
           if p.name.startswith(("download_data_simple", "strategy_analyzer"))),
)
def test_script_has_no_import_time_network_work(path: str) -> None:
    tree = ast.parse((ROOT / path).read_text())
    for node in tree.body:
        if isinstance(node, (ast.Expr, ast.Assign, ast.For)):
            dumped = ast.dump(node)
            for marker in ("StockHistoricalDataClient", "get_stock_bars",
                           "run_strategy_backtest", "mkdir"):
                assert marker not in dumped, f"{path} does work at import: {marker}"


def test_bare_pytest_does_not_collect_scripts() -> None:
    assert 'collect_ignore_glob = ["*"' in (ROOT / "scripts" / "conftest.py").read_text()


def test_trade_returns_carry_both_sides_of_the_cost() -> None:
    from src.utils.signal_returns import net_returns_from_signals, trade_returns

    close = close_series([100, 100, 100, 100, 100])
    signals = [signal(close.index[0], SignalType.LONG), signal(close.index[1], SignalType.SHORT),
               signal(close.index[2], SignalType.EXIT)]
    frame = net_returns_from_signals(close, signals, cost_bps=10.0)
    np.testing.assert_allclose(trade_returns(frame), [0.999**2 - 1, 0.999**2 - 1])
    still_open = net_returns_from_signals(close, signals[:1], cost_bps=10.0)
    np.testing.assert_allclose(trade_returns(still_open), [0.999**2 - 1])
