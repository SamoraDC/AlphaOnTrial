# Data, limits and how to repeat everything

## Where the data come from

All data are public and free. The repository holds code, results and hashes, never raw data, because those belong to their publishers. The studies read about {{n:files}} different files. For each file or, for the monthly
files of Binance, for each folder, the repository keeps the address, the date and a hash.

| Data | Source | Used for |
| --- | --- | --- |
| Portfolios and factors of US stocks from 1926 | Kenneth French; Open Source Asset Pricing (Chen and Zimmermann, 212 signals); AQR | stock selection, portfolio choice, calendar |
| Returns of indices, bonds, commodities and property; predictors | Goyal and Welch; MeasuringWorth (Dow Jones from 1885); Federal Reserve; AQR; Nareit | timing and calendar |
| Meetings of the Federal Reserve | San Francisco Fed; Federal Reserve Board | announcements |
| Volatility measured from five-minute returns | Risk Lab of Dacheng Xiu; the R package HARModel | volatility |
| Currency portfolios before and after spreads | Adrien Verdelhan; Bank for International Settlements | carry |
| Daily price of Bitcoin from 2011, and page views | Coin Metrics; Wikimedia | Bitcoin momentum |
| Candles, trades and funding, delisted contracts included | public archive of Binance | statistical arbitrage, rules in bulk, market making, following the leading exchange, slow Bitcoin markets |
| Every change of the best quotes | public archive of Binance, until March 2024 | order flow; imbalance, taking or making; checks in two other studies |
| Order books every 0.1 second and every trade | public archive of Bybit, from January 2023 | order books |
| Costs of trading | spreads measured by other researchers; the dated fee pages of the exchanges | everything after costs |

The words of this report may be used under CC BY 4.0, the code and the proofs under the Apache License 2.0. Numbers, tables and charts made from data of others keep the terms of the provider: those from Binance Vision are
under CC BY-NC-SA 4.0, and those from Coin Metrics under CC BY-NC 4.0. The page on [data sources](../../../docs/DATA.md) has the terms of the other providers.

## Limits that the studies share

- The papers are famous. Fixing the design in public limits tuning, but it does not erase what was known about them.
- Many later samples are short. With 37 later years and an effect like momentum, the rules find the exact verdict in about half of the cases if nothing changed or if nothing is left, and in fewer than one in ten if half is
  left. That is why so many answers are “can’t tell”.
- Nearly all order book studies use the same days, contracts and fees. If something is special about those days, it is in all of these studies.
- Four articles could not be read, because they have no free copy: [industries](../../../papers/industry-momentum/README.md), [turn of the month](../../../papers/turn-of-the-month/README.md),
  [holidays](../../../papers/preholiday-returns/README.md) and [choosing the moment](../../../papers/execution-timing/README.md). Their numbers come from abstracts, slides, summaries or papers that quote them. For several others we
  read the working paper and not the journal version; the chapters say which.
- Public data don’t show what it costs to borrow shares, so this cost is not subtracted.
- Where the data of a paper are not public, the idea was tested on crypto markets. A failure there does not disprove the paper on its own market.
- Public order books do not show who stands where in the queue. What a resting order earns lies between the first and the last place.
- The order book studies trade 10,000 dollars at a time. The final test shows how much less a large order keeps.
- AI agents wrote the studies, the reviews and the proofs under my direction. Lean checks the proofs, scripts write the tables and look for the source of each number, and separate agents checked the reasoning. No journal has reviewed
  the work, and no human has checked the interpretation yet.

## How to repeat it

One command downloads the public data, builds the order book tables, runs all studies and compares the tables and numbers with those published:

<pre>git clone https://github.com/SamoraDC/AlphaOnTrial
cd AlphaOnTrial
python rebuild.py</pre>

It needs Python 3.12 or later, Rust, 40 GB of disk and patience: about 150 GB are downloaded, reduced day by day and deleted again. Three of the studies also need R or Octave. You can stop it and go on
later. A single study is much faster. `python -m paperlab run momentum` downloads two small files and prints its table within seconds, and `python -m paperlab list` shows what the others download. The
proofs need Lean:

<pre>python -m paperlab proofs</pre>

This report is made from the same files: `python docs/report/build.py`.

## The data of each study

{{datasets}}

<h2 id="words">Words used in this report</h2>

{{glossary}}
