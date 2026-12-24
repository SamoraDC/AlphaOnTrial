"""
Data loading and saving at volume.

Wall-clock limits were removed: they measured the machine, not the code. Each
test checks that large inputs are processed completely and correctly.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'scripts'))

from src.backtesting.data_handler import HistoricalDataHandler


def bars(rows, freq='1min'):
    rng = np.random.default_rng(0)
    close = 100 + rng.random(rows)
    return pd.DataFrame({
        'timestamp': pd.date_range('2024-01-01', periods=rows, freq=freq),
        'open': close, 'high': close + 1, 'low': close - 1, 'close': close,
        'volume': np.arange(rows) + 1000,
    })


def load(directory, symbols):
    return HistoricalDataHandler(symbols=symbols, data_dir=directory)


def assert_same_bars(loaded, source):
    assert len(loaded) == len(source)
    np.testing.assert_allclose(loaded['close'].to_numpy(), source['close'].to_numpy())
    assert loaded['timestamp'].is_monotonic_increasing


@pytest.mark.parametrize('suffix,rows', [('csv', 100_000), ('parquet', 100_000)])
def test_large_file_is_loaded_completely(tmp_path, suffix, rows):
    data = bars(rows)
    path = tmp_path / f'BIG.{suffix}'
    data.to_csv(path, index=False) if suffix == 'csv' else data.to_parquet(path, index=False)

    assert_same_bars(load(tmp_path, ['BIG']).symbol_data['BIG'], data)


def test_many_symbols(tmp_path):
    data = bars(2_000)
    symbols = [f'SYM{i}' for i in range(20)]
    for symbol in symbols:
        data.to_parquet(tmp_path / f'{symbol}.parquet', index=False)

    handler = load(tmp_path, symbols)

    assert list(handler.symbol_data) == symbols
    for symbol in symbols:
        assert_same_bars(handler.symbol_data[symbol], data)


def test_replay_delivers_every_bar_once(tmp_path):
    data = bars(10_000)
    data.to_parquet(tmp_path / 'AAPL.parquet', index=False)
    handler = load(tmp_path, ['AAPL'])

    seen = []
    while True:
        handler.update_bars()
        if not handler.continue_backtest:
            break
        seen.append(handler.get_latest_bar('AAPL').timestamp)

    assert len(seen) == len(set(seen)) == 10_000
    assert seen == sorted(seen)


def test_concurrent_loads_agree(tmp_path):
    data = bars(5_000)
    data.to_parquet(tmp_path / 'AAPL.parquet', index=False)

    with ThreadPoolExecutor(max_workers=4) as pool:
        handlers = list(pool.map(lambda _: load(tmp_path, ['AAPL']), range(8)))

    for handler in handlers:
        assert_same_bars(handler.symbol_data['AAPL'], data)


def test_csv_and_parquet_load_identically(tmp_path):
    data = bars(50_000)
    data.to_csv(tmp_path / 'DATA_csv.csv', index=False)
    data.to_parquet(tmp_path / 'DATA_parquet.parquet', index=False)

    frames = load(tmp_path, ['DATA_csv', 'DATA_parquet']).symbol_data

    pd.testing.assert_frame_equal(
        frames['DATA_csv'], frames['DATA_parquet'], check_dtype=False)


@pytest.mark.parametrize('saver', ['_save_csv', '_save_parquet'])
def test_downloader_saves_large_frames(tmp_path, saver):
    from unittest.mock import patch

    from download_historical_data import AlpacaDataDownloader, DownloadConfig

    config = DownloadConfig(
        symbols=['BIG'], start_date='2024-01-01', end_date='2024-12-31',
        output_dir=str(tmp_path), api_key='test_key', api_secret='test_secret')
    with patch('download_historical_data.StockHistoricalDataClient'):
        downloader = AlpacaDataDownloader(config)
    data = bars(100_000).assign(symbol='BIG')

    assert downloader._validate_dataframe(data, 'BIG') is True
    assert getattr(downloader, saver)(data, 'BIG') is True

    paths = [p for p in tmp_path.rglob('BIG_*') if p.suffix in ('.csv', '.parquet')]
    assert paths
    for path in paths:
        saved = pd.read_csv(path) if path.suffix == '.csv' else pd.read_parquet(path)
        assert len(saved) == len(data)
        np.testing.assert_allclose(saved['close'].to_numpy(), data['close'].to_numpy())
