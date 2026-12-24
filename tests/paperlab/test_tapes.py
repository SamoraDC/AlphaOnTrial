"""Market orders on Binance: old and new forms of the file, one order at several prices."""

import zipfile

import pytest

from paperlab import tapes

MIDNIGHT = 1_675_382_400_000  # 2023-02-03
LINES = [("100.0", "1.5", 5, "false"), ("100.1", "2", 5, "false"), ("99.9", "1", 90, "true"), ("99.8", "3", 90, "true"),
         ("100.2", "1", 100, "false"), ("100.3", "1", 101, "false"), ("100.4", "7", 86_400_000, "true")]


def file(folder, header: bool, micro: bool, spot: bool, lines=LINES):
    rows = [f"{i},{p},{q},1,1,{(MIDNIGHT + t) * (1000 if micro else 1)},{m}" + (",true" if spot else "") for i, (p, q, t, m) in enumerate(lines)]
    text = "\n".join((["agg_trade_id,price,quantity,first_trade_id,last_trade_id,transact_time,is_buyer_maker"] if header else []) + rows) + "\n"
    with zipfile.ZipFile(folder / "x.zip", "w") as archive:
        archive.writestr("x.csv", text)
    return folder / "x.zip"


@pytest.mark.parametrize("header, micro, spot", [(True, False, False), (False, False, False), (False, True, True)])
def test_all_forms_of_the_file(header, micro, spot, tmp_path):
    orders = tapes.reduce(file(tmp_path, header, micro, spot), "2023-02-03")
    assert list(orders["time"]) == [5, 90, 100, 101, 86_400_000] and list(orders["side"]) == [1, -1, 1, 1, -1]
    assert list(orders["size"]) == [3.5, 4.0, 1.0, 1.0, 7.0]
    assert list(orders["last"]) == [100.1, 99.8, 100.2, 100.3, 100.4] and list(orders["worst"]) == [100.1, 99.8, 100.2, 100.3, 100.4]


def test_a_file_out_of_order_or_without_sides_is_refused(tmp_path):
    with pytest.raises(ValueError, match="out of order"):
        tapes.reduce(file(tmp_path, True, False, False, LINES[::-1]), "2023-02-03")
    with pytest.raises(ValueError, match="without a side"):
        tapes.reduce(file(tmp_path, True, False, False, [("1", "1", 5, "")]), "2023-02-03")
