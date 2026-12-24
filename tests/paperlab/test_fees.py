import pytest

from paperlab import fees


def test_a_fee_of_a_day_inside_between_and_outside_the_sightings():
    assert fees.fee("bybit", "linear", "regular", "2021-01-01") == (-2.5, 7.5)
    assert fees.fee("bybit", "linear", "regular", "2023-02-18") == (1.0, 6.0)
    assert fees.fee("bybit", "linear", "regular", "2023-06-01") == (2.0, 6.0)  # the change came between March and August
    assert fees.fee("bybit", "inverse", "regular", "2026-12-14") == (2.0, 5.5)
    assert fees.fee("bybit", "linear", "best", "2024-08-15") == (0.0, 1.8)
    assert fees.fee("binance", "futures/um", "regular", "2022-01-01") == (2.0, 4.0)
    assert fees.fee("binance", "futures/um", "regular", "2025-01-01") == (2.0, 5.0)
    with pytest.raises(KeyError):
        fees.fee("bybit", "options", "regular", "2024-01-01")


def test_every_line_has_a_source_and_an_order():
    table = fees.table()
    assert table["source_first"].str.startswith("http").all() and (table["first"] <= table["last"]).all()
    assert (table["taker_bps"] >= table["maker_bps"]).all()
