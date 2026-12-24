"""No look-ahead: future perturbation and no free lunch."""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from loguru import logger

from bt_helpers import Scripted, make_engine, random_walk, trending
from src.strategies.base import Signal, SignalType

ROOT = Path(__file__).resolve().parents[3]
CUT = 160
N = 220


@pytest.fixture(autouse=True)
def quiet_logs():
    logger.disable('src')
    yield
    logger.enable('src')


def _strategy(name):
    from src.strategies.mean_reversion import MeanReversion
    from src.strategies.momentum import MomentumStrategy
    from src.strategies.momentum_simplified import SimplifiedMomentumStrategy
    from src.strategies.moving_average import MovingAverageCrossover
    from src.strategies.simple_momentum import SimpleMomentumStrategy
    from src.strategies.strategy_router import StrategyRouter
    from src.strategies.trend_following import TrendFollowingStrategy

    return {
        'momentum': lambda: MomentumStrategy(),
        'momentum_simplified': lambda: SimplifiedMomentumStrategy(),
        'simple_momentum': lambda: SimpleMomentumStrategy(['AAA', 'BBB']),
        'mean_reversion': lambda: MeanReversion(),
        'trend_following': lambda: TrendFollowingStrategy(),
        'moving_average': lambda: MovingAverageCrossover(fast_period=5, slow_period=20),
        'router': lambda: StrategyRouter(min_confidence=0.3),
    }[name]()


def _perturb(data):
    out = data.copy()
    noise = np.random.default_rng(99).uniform(0.8, 1.25, len(out) - CUT - 1)
    for column in ['open', 'high', 'low', 'close', 'volume']:
        out.loc[CUT + 1:, column] = out.loc[CUT + 1:, column].to_numpy() * noise
    return out


def _until(table, moment):
    if len(table) == 0:
        return table
    return table[table['timestamp'] <= moment].reset_index(drop=True)


@pytest.mark.parametrize('name', [
    'momentum', 'momentum_simplified', 'simple_momentum', 'mean_reversion',
    'trend_following', 'moving_average', 'router'])
def test_future_bars_change_nothing_in_the_past(tmp_path, name):
    frames = {'AAA': trending(N, seed=7), 'BBB': trending(N, seed=11)}
    moment = frames['AAA']['timestamp'].iloc[CUT]
    base = make_engine(tmp_path, frames, _strategy(name)).run()
    changed = make_engine(
        tmp_path, {s: _perturb(f) for s, f in frames.items()}, _strategy(name)).run()

    assert len(_until(base['holdings'], moment)) > 0, "vacuous: no trade before the cut"
    for key in ['signals', 'orders', 'holdings', 'equity_curve']:
        pd.testing.assert_frame_equal(
            _until(base[key], moment), _until(changed[key], moment))


def test_router_script_has_no_look_ahead(tmp_path):
    spec = importlib.util.spec_from_file_location(
        'router_script', ROOT / 'scripts' / 'run_router_backtest.py')
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    from src.backtesting.data_handler import HistoricalDataHandler

    data = trending(N, seed=5)
    moment = data['timestamp'].iloc[CUT]
    runs = [
        script.build_engine(HistoricalDataHandler.from_frames({'AAA': f})).run()
        for f in (data, _perturb(data))]
    assert len(_until(runs[0]['holdings'], moment)) > 0
    for key in ['signals', 'holdings', 'equity_curve']:
        pd.testing.assert_frame_equal(*[_until(r[key], moment) for r in runs])


class SignOfReturn:
    """Long after an up bar, short after a down bar."""

    name = 'sign'

    def generate_signals_for_symbol(self, symbol, data):
        if len(data) < 2:
            return []
        up = data['close'].iloc[-1] > data['close'].iloc[-2]
        return [Signal(timestamp=data.index[-1], symbol=symbol,
                       signal_type=SignalType.LONG if up else SignalType.SHORT,
                       price=float(data['close'].iloc[-1]), metadata={'target_weight': 0.5})]


def test_direction_of_the_next_bar_is_invisible(tmp_path):
    """Force the bar after the cut up, then down: nothing up to the cut may change."""
    data = random_walk(N, seed=4)
    moment = data['timestamp'].iloc[CUT]
    runs = []
    for factor in (0.5, 2.0):
        future = data.copy()
        future.loc[CUT + 1:, ['open', 'high', 'low', 'close']] *= factor
        runs.append(make_engine(tmp_path, {'AAA': future}, SignOfReturn()).run())
    for key in ['signals', 'orders', 'holdings', 'equity_curve']:
        pd.testing.assert_frame_equal(*[_until(r[key], moment) for r in runs])


@pytest.mark.parametrize('seed', [1, 2, 3])
def test_no_free_lunch_on_a_random_walk(tmp_path, seed):
    data = random_walk(1200, seed=seed, vol=0.01, gap=0.01)
    results = make_engine(
        tmp_path, {'AAA': data}, SignOfReturn(), portfolio={'borrow_fee_annual': 0.0}).run()
    returns = results['equity_curve']['equity'].pct_change().dropna()
    t_statistic = returns.mean() / returns.std() * np.sqrt(len(returns))
    assert len(results['holdings']) > 300
    assert abs(t_statistic) < 3.0
