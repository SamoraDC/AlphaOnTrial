"""Monte Carlo resampling, indicator definitions, loaders and price adjustment."""

import json
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd
import pytest

from src.data.indicators import TechnicalIndicators as TI
from src.data.loader import DataLoader
from src.simulations.monte_carlo import MonteCarloSimulator
from src.utils import helpers
from src.utils.market_regime import MarketRegime, MarketRegimeDetector
from tests.causal_utils import make_ohlcv


def correlated_returns(n: int = 1500) -> np.ndarray:
    rng = np.random.default_rng(0)
    shocks = rng.multivariate_normal([0, 0], [[1, 0.8], [0.8, 1]], n) * 0.01
    out = shocks.copy()
    for i in range(1, n):
        out[i] += 0.3 * out[i - 1]
    return out


def lag1(x: np.ndarray) -> float:
    return float(np.corrcoef(x[:-1], x[1:])[0, 1])


@pytest.mark.parametrize("method", ["stationary", "block"])
def test_bootstrap_resamples_returns_and_keeps_dependence(method: str) -> None:
    returns = correlated_returns()
    sim = MonteCarloSimulator(num_simulations=50, random_seed=1)
    paths = sim.bootstrap_returns(returns, method=method, block_size=20)
    assert paths.shape == (50, *returns.shape)
    std = paths.std(axis=1).mean(axis=0)
    np.testing.assert_allclose(std, returns.std(axis=0), rtol=0.05)
    corr = np.mean([np.corrcoef(p.T)[0, 1] for p in paths])
    assert abs(corr - np.corrcoef(returns.T)[0, 1]) < 0.03
    assert abs(np.mean([lag1(p[:, 0]) for p in paths]) - lag1(returns[:, 0])) < 0.05


def test_bootstrap_is_seeded_and_isolated_from_global_state() -> None:
    returns = correlated_returns(200)
    first = MonteCarloSimulator(num_simulations=5, random_seed=3).bootstrap_returns(returns)
    np.random.seed(123)
    second = MonteCarloSimulator(num_simulations=5, random_seed=3).bootstrap_returns(returns)
    np.testing.assert_array_equal(first, second)


def test_synthetic_prices_keep_daily_volatility() -> None:
    data = make_ohlcv(500)
    sim = MonteCarloSimulator(num_simulations=1, random_seed=2)
    fake = sim._bootstrap_resample(data)
    real_vol = data.close.pct_change().std()
    assert fake.close.pct_change().std() < 1.3 * real_vol
    assert (fake.high >= fake[["open", "close", "low"]].max(axis=1) - 1e-9).all()


def test_simulate_strategy_runs_on_return_arrays() -> None:
    returns = correlated_returns(300)[:, 0]
    sim = MonteCarloSimulator(num_simulations=40, random_seed=4)
    out = sim.simulate_strategy(returns, initial_capital=1000.0)
    assert out["num_simulations"] == 40
    assert out["cvar_95"] <= out["var_95"]


def test_rsi_atr_and_adx_use_wilder_smoothing() -> None:
    data = make_ohlcv(60)
    n = 14
    delta = data.close.diff().to_numpy()[1:]
    gain, loss = np.clip(delta, 0, None), np.clip(-delta, 0, None)
    avg_gain, avg_loss = gain[:n].mean(), loss[:n].mean()
    for g, l in zip(gain[n:], loss[n:]):
        avg_gain = (avg_gain * (n - 1) + g) / n
        avg_loss = (avg_loss * (n - 1) + l) / n
    rsi = TI.rsi(data.close, n)
    assert rsi.iloc[:n].isna().all()
    assert rsi.iloc[-1] == pytest.approx(100 - 100 / (1 + avg_gain / avg_loss))

    prev = data.close.shift()
    tr = pd.concat(
        [data.high - data.low, (data.high - prev).abs(), (data.low - prev).abs()], axis=1
    ).max(axis=1).to_numpy()[1:]
    expected = tr[:n].mean()
    for value in tr[n:]:
        expected = (expected * (n - 1) + value) / n
    assert TI.atr(data.high, data.low, data.close, n).iloc[-1] == pytest.approx(expected)


def test_flat_market_rsi_is_neutral() -> None:
    assert TI.rsi(pd.Series([10.0] * 30)).iloc[-1] == 50.0


def test_bollinger_uses_population_standard_deviation() -> None:
    close = make_ohlcv(40).close
    upper, middle, _ = TI.bollinger_bands(close, 20, 2.0)
    assert upper.iloc[-1] - middle.iloc[-1] == pytest.approx(2 * close.iloc[-20:].std(ddof=0))


def test_vwap_restarts_each_session() -> None:
    idx = pd.to_datetime(
        ["2024-01-02 15:00", "2024-01-02 16:00", "2024-01-03 15:00"], utc=True
    )
    price = pd.Series([10.0, 20.0, 30.0], index=idx)
    volume = pd.Series([1.0, 1.0, 1.0], index=idx)
    assert TI.vwap(price, price, price, volume).tolist() == [10.0, 15.0, 30.0]


def test_regime_is_unknown_during_warm_up() -> None:
    regimes = MarketRegimeDetector().detect_regime(make_ohlcv(100))
    assert set(regimes.iloc[:20]) == {MarketRegime.UNKNOWN}


def test_kelly_with_no_average_win_is_zero() -> None:
    assert helpers.calculate_kelly_criterion(0.5, 0.0, 10.0) == 0


def test_loader_does_not_invent_missing_values(tmp_path: Path) -> None:
    data = make_ohlcv(5).rename_axis("timestamp")
    data["extra"] = [1.0, np.nan, 3.0, 4.0, 5.0]
    data.to_csv(tmp_path / "X.csv")
    loaded = DataLoader(tmp_path).load_ohlcv("X")
    assert np.isnan(loaded.extra.iloc[1])


def test_loader_accepts_naive_date_bounds_on_aware_index(tmp_path: Path) -> None:
    make_ohlcv(10).rename_axis("timestamp").to_csv(tmp_path / "X.csv")
    loaded = DataLoader(tmp_path).load_ohlcv("X", start_date=datetime(2023, 1, 5))
    assert len(loaded) == 7


def test_client_requests_and_records_adjusted_prices() -> None:
    from src.api.alpaca_client import AlpacaClient

    with patch("src.api.alpaca_client.TradingClient"), patch(
        "src.api.alpaca_client.StockHistoricalDataClient"
    ) as data_client:
        bars = MagicMock()
        bars.df = make_ohlcv(3)
        data_client.return_value.get_stock_bars.return_value = bars
        client = AlpacaClient(api_key="k", secret_key="s")
        df = client.get_historical_bars("X", datetime(2024, 1, 1), datetime(2024, 2, 1))
        request = data_client.return_value.get_stock_bars.call_args[0][0]
    assert request.adjustment.value == "all"
    assert df.attrs["adjustment"] == "all"


def test_saved_file_records_its_adjustment(tmp_path: Path) -> None:
    data = make_ohlcv(3)
    data.attrs["adjustment"] = "all"
    DataLoader(tmp_path).save_data("X", data, format="csv")
    assert json.loads((tmp_path / "X.csv.meta.json").read_text())["adjustment"] == "all"


ROOT = Path(__file__).resolve().parent.parent


def test_every_bar_request_states_an_adjustment() -> None:
    missing = []
    for path in [*ROOT.glob("src/**/*.py"), *ROOT.glob("scripts/**/*.py")]:
        text = path.read_text()
        for chunk in text.split("StockBarsRequest(")[1:]:
            if "adjustment" not in chunk[:400]:
                missing.append(str(path.relative_to(ROOT)))
    assert missing == []


@pytest.mark.parametrize("name", ["1Min", "5Min", "15Min", "1Hour", "1Day"])
def test_downloader_parses_every_documented_timeframe(name: str) -> None:
    from scripts.download_historical_data import AlpacaDataDownloader

    parsed = AlpacaDataDownloader._parse_timeframe(MagicMock(), name)
    assert parsed.value.startswith(name.rstrip("abcdefghijklmnopqrstuvwxyzDHM"))


def test_downloader_does_not_substitute_daily_bars_for_unknown_timeframes() -> None:
    from scripts.download_historical_data import AlpacaDataDownloader

    with pytest.raises(ValueError):
        AlpacaDataDownloader._parse_timeframe(MagicMock(), "2Week")
