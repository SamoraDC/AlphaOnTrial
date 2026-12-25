# Data, limits and how to repeat everything

## Where the data come from

All data are public and free. The repository holds code, results and hashes, never raw data: those belong to their publishers. The studies read {{n:files}} different
files. The address, the date and the hash of each one are on record.

| Data | Source | Used for |
| --- | --- | --- |
| Portfolios and factors of US stocks from 1926 | Kenneth French; Open Source Asset Pricing (Chen and Zimmermann, 212 signals); AQR | stock selection, portfolio choice, calendar |
| Returns of indices, bonds, commodities and property; predictors | Goyal and Welch; MeasuringWorth (Dow Jones from 1885); Federal Reserve; AQR; Nareit | timing and calendar |
| Meetings of the Federal Reserve | San Francisco Fed; Federal Reserve Board | announcements |
| Volatility measured from five-minute returns | Risk Lab of Dacheng Xiu; the R package HARModel | volatility |
| Currency portfolios before and after spreads | Adrien Verdelhan; Bank for International Settlements | carry |
| Bitcoin before the futures | Coin Metrics | Bitcoin momentum |
| Candles, trades and funding, delisted contracts included | public archive of Binance | statistical arbitrage, rules in bulk |
| Order books every 0.1 second and every trade | public archive of Bybit, from January 2023 | order books |
| Costs of trading | spreads measured by other researchers; the dated fee pages of the exchanges | everything after costs |

## Limits that all studies share

- **What was known.** The papers are famous. Fixing the design in public limits tuning, but it does not erase what everybody knows.
- **Short later samples.** With 37 later years and an effect like momentum, the rules find the exact verdict in about half of the cases. Many answers are *cannot be told*.
- **Another market.** Where the data of a paper are not public, the idea was tested on crypto markets. A failure there does not disprove the paper on its own market.
- **No queue.** Public order books do not show who stands where. What a resting order earns lies between the first and the last place.
- **Small orders.** The order book studies trade 10,000 dollars at a time. The final test shows how much less a large order keeps.
- **AI agents.** Studies, second readings and proofs were written by AI agents. Lean checks the proofs, programs check the numbers, and separate agents checked the
  reasoning. No journal has reviewed it.

## How to repeat it

One command downloads the public data, builds the order book tables, runs all studies and compares every table and number with those published:

<pre>git clone https://github.com/SamoraDC/AlphaOnTrial
cd AlphaOnTrial
python rebuild.py</pre>

It needs Python 3.12, Rust and disk space, and can be stopped and continued. The proofs need Lean:

<pre>python -m paperlab proofs</pre>

This report is made from the same files: `python docs/report/build.py`.

## The data of each study

{{datasets}}

## Words used in this report

| Word | Meaning |
| --- | --- |
| basis point | one hundredth of a percent; 1 basis point of 10,000 dollars is 1 dollar |
| t-value | an average divided by its standard error; between −2 and 2 it may well be chance |
| 95% interval | the range of true values that fit the data |
| Sharpe ratio | average gain above the risk-free rate divided by the size of its swings |
| R² | share of the movement of something that a model explains or foresees |
| long, short | holding a security; selling a borrowed one, which gains when the price falls |
| sample | the years on which a paper measured its result |
| mid-price | the middle between the best buying and the best selling price |
| spread | the distance between these two prices |
| market order | an order that trades at once and pays the spread; its sender is a *taker* |
| limit order, resting order | an order that waits in the book at its own price; its sender is a *maker* |
| queue | the orders that wait at the same price, first come, first served |
| imbalance | how much more is waiting on one side of the book than on the other |
| round trip | opening a position and closing it again |
| perpetual | a crypto future without an end date; *funding* payments keep it near the spot price |
| theorem, lemma | a proved statement; a lemma is a step on the way to one |
