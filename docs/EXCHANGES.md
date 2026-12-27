# The market behind the order book studies

Fifteen studies are about order books and trades in crypto, nearly all on Bybit and some on Binance. Thirteen of them share the same days, contracts,
delays and fees, so their results can be compared. [Order flow imbalance](../papers/order-flow-imbalance/README.md) has days of its own, and [market
making](../papers/market-making/README.md) runs the model on spot trades in Bitcoin. This page tells the shared background once; the reports only say
what is different, or what they saw when something changed.

## Days, contracts and orders

The shared calendar is every 15th day from 19 January 2023 to 14 December 2026. The first ten days, up to 8 June 2023, were used to write the code. The 86
days after them are the test. A second calendar one week later was locked away for the [final test](../library/reserve/README.md).

The eight USDT perpetuals are BTC, ETH, XRP, DOGE, LTC, ETC, ROSE and ENJ. They were fixed by criteria from outside the project before any result was
known: four of the largest on Binance in April 2023, and the five of an earlier study by other authors, with Bitcoin in both. Some studies add the
inverse Bitcoin contract and, from May 2025, three spot pairs. ROSE and ENJ have thin books: their best prices hold less than 10,000 dollars.

Unless a report says otherwise, an order is worth 10,000 dollars, arrives 0.1 second after the signal, walks through the real book and pays the fee
that a regular client paid on that day. Public books don't show who stands where in the queue, so a resting order gets several answers, from the front
of the queue to the back.

## What changed at the exchanges

| When | What | Source |
| --- | --- | --- |
| by August 2023 | A regular client on Bybit pays 5.5 basis points for a market order (6 in March 2023) and 2 for a filled limit order (1 in March 2023) | [our list](../catalogue/fees.csv) |
| 2023 to 2026 | The lowest public fee for a market order in Bybit's USDT contracts falls from 3 basis points (March 2023) to 2.5 (December 2023), 1.8 (August 2024), 1.5 (August 2025) and 1.25 (December 2026) | [our list](../catalogue/fees.csv) |
| November and December 2023 | The price step of ENJ is cut between 15 and 30 November, that of ETC in the two weeks after | our books |
| January 2024 | Binance pays its largest market makers a rebate of up to 0.5 basis points in USDT contracts | [announcement](https://www.binance.com/en/support/announcement/detail/f5d3200b65104308b8349cee59a2296e) |
| by May 2024 | A regular client on Binance pays 5 basis points for a market order in USDT contracts (4 in May 2023) | [our list](../catalogue/fees.csv) |
| March 2025 | The price step of Bybit's inverse Bitcoin contract, larger until then, is now the same as that of the perpetual | our books, no announcement found |
| August 2025 to December 2026 | The rebate for Bybit's largest market makers rises from 0.25 to 0.50 basis points in the most traded contracts | [programme](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) |
| 9 December 2025 | Bybit announces that a message from an institution travels to the exchange and back in 5 milliseconds, down from 30 | [announcement](https://www.aap.com.au/aapreleases/cision20251209ae42250) |
| 12 November 2026 | Bybit has moved all its matching engines from Singapore to Tokyo, where Binance is | [announcement](https://t.me/Bybit_API_Announcements/471) |
| 15 December 2026 | End of the orders that only people and not programs may hit, as announced | [announcement](https://announcements.bybit.com/en/article/new-fee-structure-rpi-phase-out-passive-liquidity-protection-plan--arta469efa4263c/) |

Where the day of a change is unknown, the studies charge the higher fee. None of these changes is shown to be the cause of anything in the reports: a date
that fits is not a cause.
