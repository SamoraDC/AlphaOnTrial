# Public data you can test a paper with

These are the free sources that we opened and checked in December 2026, with what each is good for and where it can mislead you. The dates are the
first and the last that we found in the files. The functions that read them are in [`paperlab.library`](../src/paperlab/library.py) and
[`paperlab.crypto`](../src/paperlab/crypto.py), and every study records the address and the hash of what it read.

The same rule holds for all of them: we publish code, file hashes and results, never raw data. "Terms" is what the provider allows.

## Stock returns, sorted portfolios and factors

| Source | Content | Terms | Watch out |
| --- | --- | --- | --- |
| [Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html) | US market, size, value, momentum, industries, many sorts; 1926-07 to 2026-10, daily and monthly; other regions from 1990 | copyright, no licence: cite | The history is revised with each release. Built from CRSP, so failed companies are included. |
| [Open Source Asset Pricing](https://www.openassetpricing.com/) (Chen, Zimmermann) | 212 published signals with the original samples and t-statistics; 1926 to 2025-12 | CC BY 4.0 | Sample dates are years, not months. Trading costs exist only in the 2020 release, to 2017-12. |
| [Global factor data](https://jkpfactors.com/data) (Jensen, Kelly, Pedersen) | 153 factors for the United States from 1926 and many other countries, to 2025-12 | CC BY-NC 4.0 | Small countries start with very few stocks. |
| [AQR](https://www.aqr.com/Insights/Datasets) | betting against beta, quality, value and momentum everywhere, trend; the original files of the papers and monthly updates | neither the data nor their content may be published without consent, so we show only statistics of our own | The whole history is rebuilt at each update. AQR sells such strategies. |
| [global-q.org](https://global-q.org/factors.html) | q-factors and test portfolios, 1967 to 2025-12 | none stated | The site sometimes sends a waiting page instead of the file. Our code refuses it. |
| [Pástor and Stambaugh](https://faculty.chicagobooth.edu/lubos-pastor/data), [Stambaugh and Yuan](https://finance.wharton.upenn.edu/~stambaug/), [He, Kelly and Manela](https://asafmanela.github.io/data/) | the authors' own liquidity, mispricing and intermediary factors | cite | The last two stop in 2016 and 2018. |
| [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | accounts of US companies from 2009, with filing dates | public domain | The only free accounts that show what was known when. Too short for most papers. |

No free file of single US stocks includes the companies that failed. That is why our studies of single stocks use ready-made portfolios.

## Predictors of the market, bonds, currencies, commodities

| Source | Content | Terms | Watch out |
| --- | --- | --- | --- |
| [Goyal and Welch](https://sites.google.com/view/agoyal145) | predictors of the stock market; original file to 2005-12, update 1871 to 2025-12 | cite | Monthly dividends and earnings are interpolated between quarter ends and published even later, so lag them. The updated file revised inflation, the bill rate and share issues, so use the original to reproduce a paper. In the 2024 file, the workbook has full-sample versions that look ahead. Use the zipped CSV files instead. |
| [Shiller](https://shillerdata.com/) | prices, dividends, earnings and inflation from 1871 | cite | Prices are monthly averages, so you can't earn a return on them. Dividends and earnings are interpolated and look ahead by up to two months. The last row is an unfinished month. The old Yale address stopped in 2023. |
| [Federal Reserve yield curve](https://www.federalreserve.gov/data/nominal-yield-curve.htm), [Liu and Wu](https://sites.google.com/view/jingcynthiawu/yield-data) | zero-coupon Treasury yields from 1961 | public domain; cite | Two different fits. At ten years they are up to 1 point apart in some months. |
| [Cochrane and Piazzesi](https://www.johnhcochrane.com/research-all/bond-risk-premia) | the bond prices of their paper, 1952 to 2003 | archive of the journal | The only free sample of the Fama–Bliss prices. |
| [BIS](https://data.bis.org/bulkdownload), [ECB](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html), [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/) | exchange rates and policy rates | free with citation | Rates are fixed at different hours, so never mix two sources in one daily return. No forward rates. |
| [Verdelhan](https://web.mit.edu/adrienv/www/Data.html) | currency portfolios after bid-ask costs, 1983-11 to 2021-05 | cite | Not updated since 2021. |
| [MeasuringWorth](https://www.measuringworth.com/datasets/DJA/) | daily closing value of the Dow Jones Industrial Average from 1885-02-16 | non-profit education, with credit | Links two averages in December 1914. Prices only, without dividends. |
| [Nareit](https://www.reit.com/data-research/reit-market-data/report/monthly-property-index-values-returns) | monthly returns of US real estate investment trusts from 1972-01 | approval needed before publishing, so we show only statistics of our own | An index, without trading costs. |
| [CFTC](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm) | who holds futures, from 1986 | public domain | Use the day of release, not the day of the positions. Twice a week since December 2026. |
| [San Francisco Fed](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) | Fed decisions and the market around them, from 1994 | cite | The provider fixes the event windows. |
| [Journal of Applied Econometrics](https://journaldata.zbw.eu/journals/jae) | data and code of 1,641 papers | per paper | Some packages hold only a note. |

FRED copies many of these, but it refuses programs that look like a browser, and its terms restrict keeping copies.

## Volatility

| Source | Content | Terms | Watch out |
| --- | --- | --- | --- |
| [Cboe](https://www.cboe.com/tradable_products/vix/vix_historical_data/) | VIX from 1990, other volatility indices, option-writing indices, VIX futures | approval needed before passing them on | A few stray values. Index returns ignore the bid-ask costs of options. |
| [Risk Lab](https://dachxiu.chicagobooth.edu/) (Dacheng Xiu) | daily volatility from high-frequency trades, stocks and futures | research only, nothing commercial | Values above 300% a year are cut off. |

## Crypto

| Source | Content | Terms | Watch out |
| --- | --- | --- | --- |
| [Binance archive](https://data.binance.vision/) | every trade in spot (from 2017-08) and futures (from 2019-09), funding, open interest; best quotes of futures only from 2023-05-16 to 2024-03-30 | CC BY-NC-SA 4.0 and [terms of its own](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) (version 1.1, 21 December 2026): credit "Binance Vision", also for statistics and charts; free, non-commercial publication is allowed | Spot times are in milliseconds until 2024 and in microseconds from 2025. The files of delisted futures go on with frozen prices and no volume. Hours lost to outages, as in February 2018, are missing, and nothing marks the gap. For 20 hours after that outage the spot candles have odd times (09:58:16.6), so they fall off a five-minute grid unless you move them onto it. The name LUNAUSDT covers two different coins. |
| [Bybit trades](https://public.bybit.com/) | every trade, from 2019-10 | none stated | The oldest files run backwards in time. |
| [Bybit order book](https://quote-saver.bycsi.com/orderbook/linear/) | full book in steps of 0.1 second, from 2023-01-18 | none stated | 500 price levels until 2025-08-20, then 200. |
| [Coin Metrics](https://github.com/coinmetrics/data) | daily price of Bitcoin, its market value, new coins, coins sent to exchanges | CC BY-NC 4.0 | A reference price at midnight UTC. You could not have traded at it. |
| [Kraken](https://support.kraken.com/articles/360047543791-downloadable-historical-market-data-time-and-sales-) | trades from 2013 | unclear | One archive of 28 GB. |

The fees of Binance and Bybit since 2020, each with its dates and a source, are in [`catalogue/fees.csv`](../catalogue/fees.csv). Most come from the
exchanges' own pages, some of them read in a web archive, and a few from other sites. We left out the fees for other countries, for market makers and
for short promotions.

The live APIs of Binance and Bybit are free too, but they don't answer us. Both exchanges refuse visitors from some countries, and the cloud computers
that ran these studies are in the United States. The archives above are open to everyone and hold the same trades, so we use those. We don't disguise
where we are.

OKX, Coinbase and Deribit have good data, but their terms don't allow results to be published. BitMEX closed in September 2026, and its archive went
with it. The clocks of two exchanges are not aligned, so these files can't tell you which market moves first within 0.1 second.

## Order books of stocks

| Source | Content | Terms | Watch out |
| --- | --- | --- | --- |
| [Nasdaq sample days](https://emi.nasdaq.com/ITCH/Nasdaq%20ITCH/) | every order of every stock on about 20 full days between 2019 and 2025 | none stated | 3 to 18 GB per day. Hand-picked days: right for the shape of the book, useless for a daily strategy. |
| [FI-2010](https://etsin.fairdata.fi/dataset/73eb48d7-4dbc-4a10-a52a-da745b47a649) | books of five Finnish stocks, ten days in June 2010 | CC BY 4.0 | Prices are rescaled, so you can't compute a profit after costs. |

There is no free tick-by-tick history of stocks. You can repeat a paper about stock order books on the sample days, or test its mechanism on crypto.
But crypto is another market, and the report has to say so.

## Is Yahoo Finance reliable?

It's good for daily **closing** prices of indices, funds and large US companies that still exist. We compared it with Cboe, the Federal Reserve,
Kenneth French and company filings:

| Use | Verdict |
| --- | --- |
| closes of the S&P 500 since the late 1950s, funds since 2010 | close to the official values; no missing days |
| dividends of large companies since 2007 | 336 of 337 fiscal years agree with their filings |
| stocks that were delisted | **no**: 1 of 72 was there, and 18 old symbols silently return another company |
| opening prices of the S&P 500 before 2014 | **no**: often just the close of the day before |
| daily exchange rates since 2010 | **no**: the "close" is the price at the start of the day |

Yahoo's terms also forbid automated collection without permission, so we use another source whenever there is one. For opening and closing prices of
stocks since 2016 a free Alpaca account is the better choice, and for companies delisted since about 2015 it is Tiingo.
