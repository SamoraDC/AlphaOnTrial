"""Regression tests for the confirmed defects of the backtest engine."""

import numpy as np
import pandas as pd
import pytest

from bt_helpers import Scripted, frame, make_engine, random_walk

DATES = ['2024-01-02', '2024-01-03', '2024-01-04', '2024-01-05']
BUY = {('2024-01-02', 'AAA'): ('LONG', 100)}


def test_open_positions_are_marked_to_market(tmp_path):
    data = frame(DATES, [100, 100, 150, 200], [100, 100, 150, 200])
    results = make_engine(tmp_path, {'AAA': data}, Scripted(BUY)).run()
    assert results['equity_curve']['equity'].tolist() == pytest.approx(
        [100000, 100000, 105000, 110000])


def test_orders_fill_at_next_open_not_signal_close(tmp_path):
    data = frame(DATES, [100, 107, 108, 109], [101, 106, 108, 109])
    results = make_engine(tmp_path, {'AAA': data}, Scripted(BUY)).run()
    fill = results['holdings'].iloc[0]
    assert fill['price'] == pytest.approx(107.0)
    assert fill['timestamp'] == pd.Timestamp('2024-01-03', tz='UTC')


def test_order_without_next_bar_expires(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)
    results = make_engine(
        tmp_path, {'AAA': data}, Scripted({('2024-01-05', 'AAA'): ('LONG', 10)})).run()
    assert len(results['holdings']) == 0
    assert [o['reason'] for o in results['unfilled_orders']] == ['no next bar']


def test_requested_size_is_honoured(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)
    results = make_engine(
        tmp_path, {'AAA': data}, Scripted({('2024-01-02', 'AAA'): ('LONG', 37)})).run()
    assert results['holdings']['quantity'].tolist() == [37]


def test_strategy_position_size_parameter_is_honoured(tmp_path):
    from src.strategies.moving_average import MovingAverageCrossover

    closes = [100] * 6 + [110, 120, 130, 130]
    data = frame(pd.bdate_range('2024-01-02', periods=len(closes)), closes, closes)
    strategy = MovingAverageCrossover(fast_period=2, slow_period=5, position_size=0.5)
    results = make_engine(tmp_path, {'AAA': data}, strategy).run()
    # 50% of 100,000 at the signal close of 110
    assert results['holdings']['quantity'].tolist() == [454]


def test_fills_are_deterministic_and_stamped_with_bar_time(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)
    costs = {'commission_rate': 0.001, 'slippage_bps': 5.0}
    first, second = [
        make_engine(tmp_path, {'AAA': data}, Scripted(BUY), costs=costs).run()['holdings']
        for _ in range(2)]
    pd.testing.assert_frame_equal(first, second)
    assert first['price'].iloc[0] == pytest.approx(100.05)
    assert first['timestamp'].iloc[0].year == 2024


def test_random_execution_requires_seed():
    from src.backtesting.execution_handler import SimulatedExecutionHandler

    with pytest.raises(ValueError, match='seed'):
        SimulatedExecutionHandler(partial_fill_probability=0.5)


def test_symbols_with_missing_bars_stay_aligned(tmp_path):
    full = frame(DATES, [10, 11, 12, 13], [10, 11, 12, 13])
    holes = frame([DATES[0], DATES[2], DATES[3]], [20, 22, 23], [20, 22, 23])
    seen = []

    class Spy(Scripted):
        def generate_signals_for_symbol(self, symbol, data):
            seen.append((symbol, data.index[-1]))
            return super().generate_signals_for_symbol(symbol, data)

    script = {('2024-01-02', 'BBB'): ('LONG', 1)}
    results = make_engine(tmp_path, {'AAA': full, 'BBB': holes}, Spy(script)).run()
    times = [t for _, t in seen]
    assert times == sorted(times), "a symbol ran ahead of the clock"
    assert results['equity_curve']['timestamp'].tolist() == list(full['timestamp'])
    assert results['holdings']['timestamp'].tolist() == [pd.Timestamp(DATES[2], tz='UTC')]
    assert results['holdings']['price'].tolist() == [22.0]


def test_strategy_sees_whole_history(tmp_path):
    data = random_walk(120, seed=1)
    lengths = []

    class Spy(Scripted):
        def generate_signals_for_symbol(self, symbol, history):
            lengths.append(len(history))
            return []

    make_engine(tmp_path, {'AAA': data}, Spy({})).run()
    assert lengths[-1] == 120


def test_entry_older_than_window_does_not_raise():
    from src.strategies.momentum import MomentumStrategy

    data = random_walk(120, seed=2).set_index('timestamp')
    data.attrs['symbol'] = 'AAA'
    strategy = MomentumStrategy(stop_loss_pct=10, take_profit_pct=10, use_trailing_stop=False)
    strategy.active_positions['AAA'] = {
        'entry_price': data['close'].iloc[0], 'entry_time': data.index[0], 'type': 'long'}
    strategy.generate_signals(data.iloc[-50:])


@pytest.mark.parametrize('module,name', [
    ('momentum', 'MomentumStrategy'), ('momentum_simplified', 'SimplifiedMomentumStrategy'),
    ('trend_following', 'TrendFollowingStrategy'), ('moving_average', 'MovingAverageCrossover'),
    ('mean_reversion', 'MeanReversion'), ('strategy_router', 'StrategyRouter'),
])
def test_strategy_has_engine_entry_point(module, name):
    import importlib

    cls = getattr(importlib.import_module(f'src.strategies.{module}'), name)
    assert callable(getattr(cls, 'generate_signals_for_symbol', None))


def test_strategy_without_entry_point_is_rejected(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)

    class NoMethod:
        name = 'no-method'

    with pytest.raises(TypeError, match='generate_signals_for_symbol'):
        make_engine(tmp_path, {'AAA': data}, NoMethod()).run()


def test_strategy_exception_stops_the_backtest(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)

    class Broken(Scripted):
        def generate_signals_for_symbol(self, symbol, history):
            raise KeyError('boom')

    with pytest.raises(RuntimeError, match='boom'):
        make_engine(tmp_path, {'AAA': data}, Broken({})).run()


def test_router_does_not_swallow_strategy_errors():
    from src.strategies.strategy_router import StrategyRouter

    router = StrategyRouter()
    router.strategies['momentum'].generate_signals = lambda data: 1 / 0
    with pytest.raises(ZeroDivisionError):
        router.generate_signals_per_symbol('AAA', random_walk(60, 3).set_index('timestamp'))


@pytest.mark.parametrize('open_price,expected', [(100, 1000), (125, 800), (200, 500)])
def test_gap_up_cuts_the_order_to_available_cash(tmp_path, open_price, expected):
    data = frame(DATES, [100, open_price, open_price, open_price],
                 [100, open_price, open_price, open_price])
    results = make_engine(
        tmp_path, {'AAA': data}, Scripted({('2024-01-02', 'AAA'): ('LONG', 1000)})).run()
    assert results['holdings']['quantity'].tolist() == [expected]
    assert results['holdings']['cash'].iloc[-1] >= 0


def test_short_is_covered_even_when_cash_is_short(tmp_path):
    short = frame(DATES, [100, 100, 100, 250], [100, 100, 100, 250])
    flat = frame(DATES, [100] * 4, [100] * 4)
    script = {('2024-01-02', 'AAA'): ('SHORT', 500), ('2024-01-02', 'BBB'): ('LONG', 500),
              ('2024-01-04', 'AAA'): ('EXIT', None)}
    results = make_engine(
        tmp_path, {'AAA': short, 'BBB': flat}, Scripted(script),
        portfolio={'borrow_fee_annual': 0.0}).run()
    assert results['holdings']['quantity'].tolist() == [-500, 500, 500]
    assert results['holdings']['cash'].iloc[-1] == pytest.approx(-25000)
    assert results['equity_curve']['equity'].iloc[-1] == pytest.approx(25000)


def test_gross_exposure_limit(tmp_path):
    data = frame(DATES, [100] * 4, [100] * 4)
    script = {('2024-01-02', 'AAA'): ('SHORT', 5000)}
    results = make_engine(tmp_path, {'AAA': data}, Scripted(script)).run()
    assert results['holdings']['quantity'].tolist() == [-1000]


def test_borrow_fee_accrues_on_calendar_days(tmp_path):
    dates = ['2024-01-04', '2024-01-05', '2024-01-08']  # Thu, Fri, Mon
    data = frame(dates, [100] * 3, [100] * 3)
    results = make_engine(
        tmp_path, {'AAA': data}, Scripted({('2024-01-04', 'AAA'): ('SHORT', 100)}),
        portfolio={'borrow_fee_annual': 0.0365}).run()
    assert results['equity_curve']['equity'].iloc[-1] == pytest.approx(100000 - 3.0)


def test_cannot_import_error_in_transaction_costs():
    from src.backtesting.transaction_costs import OrderBookSlippageModel

    price, slippage = OrderBookSlippageModel().calculate_execution_price(
        15, 'buy', {'asks': [(10, 10), (11, 10)], 'bids': []})
    assert price == pytest.approx(155 / 15)


def test_missing_data_raises_without_process_or_network(tmp_path, monkeypatch):
    import os
    import socket
    import subprocess

    from src.backtesting.data_handler import HistoricalDataHandler

    attempts = []

    def forbidden(*args, **kwargs):
        attempts.append(args)
        raise AssertionError('the backtest tried to leave the process')

    for owner, name in [(subprocess, 'Popen'), (subprocess, 'run'), (os, 'system'),
                        (socket.socket, 'connect'), (socket, 'create_connection')]:
        monkeypatch.setattr(owner, name, forbidden)
    with pytest.raises(FileNotFoundError) as error:
        HistoricalDataHandler(['ZZZ'], tmp_path)
    assert attempts == []
    assert 'ZZZ.csv' in str(error.value)
    assert 'scripts/download_market_data.py --symbols ZZZ' in str(error.value)


def test_symbol_without_bars_stops_the_backtest(tmp_path):
    empty = frame([], [], [])
    full = frame(DATES, [100] * 4, [100] * 4)
    with pytest.raises(RuntimeError, match='reduced universe'):
        make_engine(tmp_path, {'AAA': full, 'BBB': empty}, Scripted({})).run()
