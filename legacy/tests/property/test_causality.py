"""Changing all rows after time t must change no output up to time t."""

import numpy as np
import pandas as pd
import pytest

from src.data.features import FeatureEngine
from src.data.indicators import TechnicalIndicators as TI
from src.data.loader import DataLoader
from src.data.preprocessor import DataPreprocessor
from src.strategies.enhanced_momentum import EnhancedMomentumStrategy, SignalQuality
from src.strategies.ml.features.feature_engineering import FeatureConfig, FeatureEngineer
from src.strategies.momentum_optimized import MomentumOptimizedStrategy
from src.strategies.momentum_regime_aware import RegimeAwareMomentumStrategy
from src.strategies.order_book_imbalance import OrderBookImbalanceStrategy
from src.strategies.statistical_arbitrage import StatisticalArbitrageStrategy
from src.utils.market_regime import MarketRegime, MarketRegimeDetector
from tests.causal_utils import CUT, make_ohlcv, perturb_future, signal_key


def assert_past_unchanged(func, data: pd.DataFrame) -> None:
    until = data.index[CUT]
    before = func(data.copy())
    after = func(perturb_future(data))
    before, after = before[before.index <= until], after[after.index <= until]
    assert len(before) > 0
    if isinstance(before, pd.Series):
        pd.testing.assert_series_equal(before, after, check_freq=False)
    else:
        pd.testing.assert_frame_equal(before, after, check_freq=False)


INDICATORS = {
    "sma": lambda d: TI.sma(d.close, 20),
    "ema": lambda d: TI.ema(d.close, 20),
    "rsi": lambda d: TI.rsi(d.close),
    "macd": lambda d: pd.concat(TI.macd(d.close), axis=1),
    "bollinger": lambda d: pd.concat(TI.bollinger_bands(d.close), axis=1),
    "atr": lambda d: TI.atr(d.high, d.low, d.close),
    "stochastic": lambda d: pd.concat(TI.stochastic(d.high, d.low, d.close), axis=1),
    "adx": lambda d: TI.adx(d.high, d.low, d.close),
    "vwap": lambda d: TI.vwap(d.high, d.low, d.close, d.volume),
    "feature_engine": lambda d: FeatureEngine().create_features(d),
    "feature_engineer": lambda d: FeatureEngineer().engineer_features(d),
    "feature_engineer_mean_fill": lambda d: FeatureEngineer(
        FeatureConfig(fill_na_method="mean")
    ).engineer_features(d),
    "preprocessor_indicators": DataPreprocessor.add_technical_indicators,
    "preprocessor_returns": DataPreprocessor.calculate_returns,
    "normalize_zscore": lambda d: DataPreprocessor.normalize_data(d, method="zscore"),
    "normalize_minmax": lambda d: DataPreprocessor.normalize_data(d, method="minmax"),
    "outliers": lambda d: DataPreprocessor.detect_outliers(d, "close", 1.5),
    "forward_fill": DataPreprocessor.handle_missing_data,
    "regime": lambda d: MarketRegimeDetector().detect_regime(d),
}


@pytest.mark.parametrize("name", sorted(INDICATORS))
def test_indicator_is_causal(name: str) -> None:
    assert_past_unchanged(INDICATORS[name], make_ohlcv())


def test_resampled_bar_is_never_stamped_before_its_last_input() -> None:
    data = make_ohlcv(freq="h")
    loader = DataLoader()
    assert_past_unchanged(lambda d: loader._resample_data(d, "4H"), data)


@pytest.mark.parametrize("method", ["backward_fill", "interpolate"])
def test_future_dependent_fill_is_rejected(method: str) -> None:
    with pytest.raises(ValueError):
        DataPreprocessor.handle_missing_data(make_ohlcv(), method=method)
    with pytest.raises(ValueError):
        FeatureEngineer(FeatureConfig(fill_na_method="backward")).engineer_features(
            make_ohlcv()
        )


def pair_data() -> pd.DataFrame:
    rng = np.random.default_rng(3)
    data = make_ohlcv()
    noise = np.zeros(len(data))
    for i in range(1, len(data)):
        noise[i] = 0.7 * noise[i - 1] + rng.normal(0, 1.0)
    data["close_y"] = data["close"] * 0.5 + noise + 20
    return data


def book_data() -> pd.DataFrame:
    rng = np.random.default_rng(5)
    data = make_ohlcv()
    for level in range(5):
        data[f"bid_price_{level}"] = data.close * (1 - 0.0002 * (level + 1))
        data[f"ask_price_{level}"] = data.close * (1 + 0.0002 * (level + 1))
        data[f"bid_size_{level}"] = rng.uniform(1, 1000, len(data))
        data[f"ask_size_{level}"] = rng.uniform(1, 1000, len(data))
    return data


STRATEGIES = {
    "stat_arb": (
        lambda: StatisticalArbitrageStrategy(
            parameters={"formation_period": 120, "entry_threshold": 1.0,
                        "confidence_level": 0.2}
        ),
        pair_data,
    ),
    "momentum_optimized": (MomentumOptimizedStrategy, make_ohlcv),
    "regime_aware": (
        lambda: RegimeAwareMomentumStrategy(
            volume_confirmation=False, macd_histogram_threshold=0.0
        ),
        make_ohlcv,
    ),
    "enhanced_momentum": (
        lambda: EnhancedMomentumStrategy(
            symbols=["X"], enable_volume_filter=False,
            min_signal_quality=SignalQuality.WEAK,
        ),
        make_ohlcv,
    ),
    "order_book": (OrderBookImbalanceStrategy, book_data),
}


@pytest.mark.parametrize("name", sorted(STRATEGIES))
@pytest.mark.parametrize("seed", [7, 11, 23])
def test_strategy_is_causal(name: str, seed: int) -> None:
    build, make = STRATEGIES[name]
    data = make() if name in ("stat_arb", "order_book") else make_ohlcv(seed=seed)
    data.attrs["symbol"] = "X"
    until = data.index[CUT]
    before = build().generate_signals(data.copy())
    after = build().generate_signals(perturb_future(data, seed=seed + 100))
    assert signal_key(before, until) == signal_key(after, until)


@pytest.mark.parametrize("name", sorted(STRATEGIES))
def test_strategy_replay_is_deterministic(name: str) -> None:
    build, make = STRATEGIES[name]
    data = make()
    data.attrs["symbol"] = "X"
    strategy = build()
    until = data.index[-1]
    first = signal_key(strategy.generate_signals(data.copy()), until)
    assert signal_key(strategy.generate_signals(data.copy()), until) == first


class _ScriptedRegimes:
    """Stands in for the detector: trending everywhere, optionally not on the last bar."""

    def __init__(self, last: MarketRegime) -> None:
        self.last = last

    def detect_regime(self, data: pd.DataFrame) -> pd.Series:
        regimes = pd.Series([MarketRegime.TRENDING_UP] * len(data), index=data.index)
        regimes.iloc[-1] = self.last
        return regimes


@pytest.mark.parametrize(
    "last", [MarketRegime.UNKNOWN, MarketRegime.RANGING, MarketRegime.VOLATILE_TRENDING_UP]
)
def test_last_bar_regime_does_not_rewrite_history(last: MarketRegime) -> None:
    data = make_ohlcv()
    data.attrs["symbol"] = "X"
    outputs = []
    for regime in (MarketRegime.TRENDING_UP, last):
        strategy = RegimeAwareMomentumStrategy(
            volume_confirmation=False, macd_histogram_threshold=0.0
        )
        strategy.regime_detector = _ScriptedRegimes(regime)
        signals = strategy.generate_signals(data.copy())
        outputs.append(signal_key(signals, data.index[-2]))
    assert len(outputs[0]) > 0
    assert outputs[0] == outputs[1]
