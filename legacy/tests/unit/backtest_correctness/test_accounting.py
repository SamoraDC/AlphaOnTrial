"""Hand-computed example and the accounting identity."""

import numpy as np
import pandas as pd
import pytest

from bt_helpers import Scripted, frame, make_engine, random_walk

COSTS = {'commission_rate': 0.001, 'half_spread_bps': 5.0, 'slippage_bps': 5.0}


def test_hand_computed_long_and_short(tmp_path):
    """
    Costs per side: 10 bps of price (half spread + slippage) and 10 bps commission.
    Borrow 3.65% a year, so 1 bp of short value per calendar day.
    Signals on Thu 4 Jan fill on Fri 5; exits signalled Mon 8 fill on Tue 9.
    """
    dates = ['2024-01-04', '2024-01-05', '2024-01-08', '2024-01-09']
    frames = {
        'AAA': frame(dates, [100, 102, 106, 108], [100, 105, 104, 107]),
        'BBB': frame(dates, [50, 50, 47, 45], [50, 48, 46, 45]),
    }
    script = {
        ('2024-01-04', 'AAA'): ('LONG', 100), ('2024-01-04', 'BBB'): ('SHORT', 200),
        ('2024-01-08', 'AAA'): ('EXIT', None), ('2024-01-08', 'BBB'): ('EXIT', None),
    }
    results = make_engine(
        tmp_path, frames, Scripted(script), costs=COSTS,
        portfolio={'borrow_fee_annual': 0.0365}).run()

    fills = results['holdings']
    assert fills['price'].round(4).tolist() == [102.102, 49.95, 107.892, 45.045]
    assert fills['commission'].round(4).tolist() == [10.2102, 9.99, 10.7892, 9.009]
    # cash after entries 99759.5998; weekend borrow 9600 * 3bp = 2.88; Tue 9200 * 1bp = 0.92
    assert results['equity_curve']['equity'].round(4).tolist() == [
        100000.0, 100659.5998, 100956.7198, 101516.2016]
    # trade PnL: 579 - 20.9994 and 981 - 18.999 - 3.80
    assert sorted(results['trades']['pnl'].round(4)) == [558.0006, 958.201]
    assert results['metrics']['win_rate'] == 100.0


class RandomTrader:
    """Decisions that depend only on the symbol and the decision date."""

    name = 'random'

    def __init__(self, seed):
        self.seed = seed

    def generate_signals_for_symbol(self, symbol, data):
        from src.strategies.base import Signal, SignalType

        stamp = data.index[-1]
        rng = np.random.default_rng([self.seed, stamp.toordinal(), ord(symbol[0])])
        if rng.random() > 0.3:
            return []
        kind = [SignalType.LONG, SignalType.SHORT, SignalType.EXIT][rng.integers(3)]
        return [Signal(timestamp=stamp, symbol=symbol, signal_type=kind,
                       price=float(data['close'].iloc[-1]),
                       metadata={'quantity': int(rng.integers(1, 600))})]


@pytest.mark.parametrize('seed', [0, 1, 2, 3, 4])
def test_equity_change_equals_position_pnl_minus_costs(tmp_path, seed):
    frames = {}
    for offset, symbol in enumerate(['AAA', 'BBB', 'CCC']):
        data = random_walk(150, seed=10 * seed + offset, vol=0.03, gap=0.02)
        drop = np.random.default_rng(seed + offset).choice(150, size=20, replace=False)
        frames[symbol] = data.drop(drop).reset_index(drop=True)
    results = make_engine(
        tmp_path, frames, RandomTrader(seed), costs=COSTS,
        portfolio={'borrow_fee_annual': 0.03}).run()

    fills, curve = results['holdings'], results['equity_curve']
    closes = pd.DataFrame(
        {s: f.set_index('timestamp')['close'] for s, f in frames.items()}
    ).sort_index().ffill()
    assert len(fills) > 30
    for row in curve.itertuples():
        done = fills[fills['timestamp'] <= row.timestamp]
        position_pnl = sum(
            f.quantity * (closes.at[row.timestamp, f.symbol] - f.price)
            for f in done.itertuples())
        costs = done['commission'].sum() + row.borrow_fees
        assert row.equity - 100000 == pytest.approx(position_pnl - costs, abs=1e-6)
    assert results['costs']['margin_interest'] == 0.0
