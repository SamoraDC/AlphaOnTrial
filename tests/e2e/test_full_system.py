"""
End-to-end tests: data files to backtest results, and strategy orders to a
mocked broker SDK. No network is used.
"""

from datetime import datetime
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from src.api.alpaca_client import AlpacaClient
from src.backtesting.data_handler import HistoricalDataHandler
from src.backtesting.engine import BacktestEngine
from src.backtesting.execution_handler import SimulatedExecutionHandler
from src.backtesting.portfolio_handler import PortfolioHandler
from src.strategies.base import SignalType
from src.strategies.mean_reversion import MeanReversion


def market_data(rows=600, seed=42):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.005, rows)))
    opens = np.concatenate([[100.0], close[:-1]]) * np.exp(rng.normal(0, 0.001, rows))
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=rows, freq='1h', tz='UTC'),
        'open': opens,
        'high': np.maximum(opens, close) + 0.1,
        'low': np.minimum(opens, close) - 0.1,
        'close': close,
        'volume': rng.integers(10_000, 100_000, rows).astype(float),
    })


def backtest(frames, directory, strategy=None, capital=100_000.0):
    for symbol, frame in frames.items():
        frame.to_csv(directory / f'{symbol}.csv', index=False)
    return BacktestEngine(
        data_handler=HistoricalDataHandler(list(frames), directory),
        execution_handler=SimulatedExecutionHandler(),
        portfolio_handler=PortfolioHandler(capital),
        strategy=strategy or MeanReversion(),
    ).run()


class TestBacktestWorkflow:
    def test_files_to_results(self, tmp_path):
        data = market_data()
        results = backtest({'TEST': data}, tmp_path)

        assert len(results['equity_curve']) == len(data)
        assert len(results['fills']) > 0
        assert np.isfinite(results['equity_curve']['equity']).all()
        for name in ('total_return', 'sharpe_ratio', 'max_drawdown',
                     'win_rate', 'profit_factor'):
            assert name in results['metrics']
        assert -100.0 <= results['metrics']['max_drawdown'] <= 0.0 or \
            0.0 <= results['metrics']['max_drawdown'] <= 100.0

    def test_fills_happen_after_the_decision(self, tmp_path):
        data = market_data()
        results = backtest({'TEST': data}, tmp_path)
        opens = data.set_index('timestamp')['open']

        decisions = results['orders']['timestamp'].tolist()
        fills = results['fills']
        assert len(fills) <= len(decisions)
        for decided, filled, price, quantity in zip(
                decisions, fills['timestamp'], fills['price'], fills['quantity']):
            assert filled > decided
            # Costs always move the price against the trader
            assert (price - opens[filled]) * quantity >= 0

    def test_multiple_symbols(self, tmp_path):
        frames = {s: market_data(seed=i) for i, s in enumerate(['AAPL', 'GOOGL', 'MSFT'])}
        results = backtest(frames, tmp_path)

        assert set(results['fills']['symbol']) == set(frames)

    def test_parameters_change_the_outcome(self, tmp_path):
        data = market_data()
        narrow = backtest({'TEST': data}, tmp_path, MeanReversion(bb_std=1.0))
        wide = backtest({'TEST': data}, tmp_path, MeanReversion(bb_std=3.0))

        assert len(narrow['signals']) > len(wide['signals'])

    def test_results_are_reproducible(self, tmp_path):
        data = market_data()
        first = backtest({'TEST': data}, tmp_path)
        second = backtest({'TEST': data}, tmp_path)

        pd.testing.assert_frame_equal(first['equity_curve'], second['equity_curve'])

    def test_stop_loss_closes_a_falling_position(self):
        flat = 100 + 0.2 * np.sin(np.arange(30))
        close = np.concatenate([flat, [97.0, 90.0]])
        data = pd.DataFrame(
            {'open': close, 'high': close, 'low': close, 'close': close, 'volume': 1.0},
            index=pd.date_range('2024-01-01', periods=len(close), freq='1h'))
        strategy = MeanReversion()

        entry = strategy.generate_signals_for_symbol('TEST', data.iloc[:-1])
        exit_ = strategy.generate_signals_for_symbol('TEST', data)

        assert [s.signal_type for s in entry] == [SignalType.LONG]
        assert [s.metadata['exit_reason'] for s in exit_] == ['stop_loss']

    def test_missing_columns_are_rejected(self, tmp_path):
        data = market_data()[['timestamp', 'close']]
        with pytest.raises(ValueError, match='Missing required columns'):
            backtest({'TEST': data}, tmp_path)

    def test_too_little_history_trades_nothing(self, tmp_path):
        results = backtest({'TEST': market_data(rows=5)}, tmp_path)

        assert len(results['fills']) == 0
        assert (results['equity_curve']['equity'] == 100_000.0).all()


@pytest.fixture
def sdk():
    """Mocked Alpaca SDK clients behind a real AlpacaClient."""
    with patch('src.api.alpaca_client.StockHistoricalDataClient') as data_client, \
         patch('src.api.alpaca_client.TradingClient') as trading_client:
        client = AlpacaClient(api_key='test_key', secret_key='test_secret', paper=True)
        yield client, trading_client.return_value, data_client.return_value


def order_response(symbol, qty, side):
    response = MagicMock()
    response.id, response.symbol, response.qty = 'order-1', symbol, qty
    response.side.value, response.type.value, response.status.value = side, 'market', 'accepted'
    return response


class TestPaperClient:
    def test_account_is_converted_to_numbers(self, sdk):
        client, trading, _ = sdk
        trading.get_account.return_value = MagicMock(
            cash='100000', portfolio_value='100000', buying_power='200000',
            equity='100000', status='ACTIVE')

        assert client.get_account()['cash'] == 100_000.0

    def test_strategy_signal_becomes_a_market_order(self, sdk):
        client, trading, _ = sdk
        trading.submit_order.side_effect = lambda request: order_response(
            request.symbol, request.qty, request.side.value)
        close = np.append(100 + 0.2 * np.sin(np.arange(30)), 85.0)
        data = pd.DataFrame(
            {'open': close, 'high': close, 'low': close, 'close': close, 'volume': 1.0},
            index=pd.date_range('2024-01-01', periods=len(close), freq='1h'))
        strategy = MeanReversion()
        [signal] = strategy.generate_signals_for_symbol('AAPL', data)

        order = client.place_market_order(
            signal.symbol, strategy.calculate_position_size(signal, 100_000.0), 'buy')

        assert (order['symbol'], order['side']) == ('AAPL', 'buy')
        assert order['qty'] == pytest.approx(0.15 * 100_000.0 * signal.confidence / 85.0, abs=0.01)

    def test_broker_errors_propagate(self, sdk):
        client, trading, _ = sdk
        trading.submit_order.side_effect = ConnectionError('unreachable')

        with pytest.raises(ConnectionError):
            client.place_market_order('AAPL', 1, 'buy')

    def test_cancel_all_orders(self, sdk):
        client, trading, _ = sdk

        assert client.cancel_all_orders() is True
        trading.cancel_orders.assert_called_once_with()

    def test_historical_bars_record_their_adjustment(self, sdk):
        client, _, data_client = sdk
        data_client.get_stock_bars.return_value.df = market_data(3).set_index('timestamp')

        frame = client.get_historical_bars('AAPL', datetime(2024, 1, 1), datetime(2024, 1, 2))

        assert len(frame) == 3
        assert frame.attrs == {'adjustment': 'all', 'symbol': 'AAPL'}
        assert data_client.get_stock_bars.call_args.args[0].adjustment.value == 'all'
