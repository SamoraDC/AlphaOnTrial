# Does a market that rose for a year keep rising?

Moskowitz, Ooi and Pedersen (2012), [Time series momentum](https://doi.org/10.1016/j.jfineco.2011.11.003), *Journal of Financial Economics* 104(2), 228–250. We read the
journal version in the [open copy of Lasse Pedersen](https://pages.stern.nyu.edu/~lpederse/papers/TimeSeriesMomentum.pdf). We found no code of the authors, but AQR, the firm
of two of them, publishes the [monthly returns of the paper](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Original-Paper-Data) and an
[update](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Factors-Monthly).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
|  | 1985-01 to 2009-12 | 1985-01 to 2009-12 |
| **Trend following beyond market, size, value and momentum**, % per month | 1.58 (8.0)\* | 1.24 (5.8)\* |
| Trend following, all of its gain, % per month |  | 1.42 (7.8)\* |
| … the same after trading costs |  | 0.70 (3.5)\* |
| Trend following beyond relative momentum in the same markets, at 10% volatility, % per month | 0.76 (5.9)\* | 0.83 (5.2)\* |
| Extra gain when stocks move much: coefficient on the squared quarterly return of the market, coefficient | 1.99 (3.9)\* | 1.82 (1.8) |
| Speculators' yearly change of position in the direction of the past year's price, % of open interest (data 1987-01 to 2009-12) |  | 5.21 (5.5)\* |
| Next month's return after speculators bought 10 points from the others in a year, % per month (data 1987-02 to 2009-12) | 0.070 (2.7)\* | 0.047 (1.2) |

\* the 95% interval excludes “no effect”.

![Trend following beyond market, size, value and momentum over time](results/effect.svg)

Data: 16 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Look at one market at a time. If it earned more than Treasury bills over the past twelve months, buy it; if less, sell it. Hold for a month and repeat. Each position is sized
to swing by 40% a year. With 58 futures and currency forwards from 1985 to 2009 this earned, beyond what stocks, size, value and momentum explain, 1.58% per month (Table 3).
All 58 markets contributed (p. 236). The strategy did best when stocks moved most, up or down, which the authors call a smile. A rule on past prices should earn nothing if
prices were random. Ordinary [momentum](../momentum/README.md) compares stocks with each other, this rule a market with its own past. [Bitcoin
momentum](../bitcoin-momentum/README.md) and [151 trading strategies](../trading-strategies-151/README.md) (sections 4.6 and 10.4) test rules of this kind on coins, and
[moving averages](../moving-average-timing/README.md) on stocks and four other classes of assets, without short positions. This study adds the original markets, the traders on
the other side and the costs of futures.

## Reproduction

We use the authors' own returns. The market is AQR's value-weighted return of developed countries instead of the MSCI World index.
- **The published 1.58% seems to include the interest on Treasury bills.** The file says that its returns are in excess of bills. They leave 1.24% per month. When we add the
  bill rate to them we get 1.60% with a plain t of 8.0, against 1.58% and 7.99 in the paper, and 4.71% per quarter against 4.75%. The same holds for Panel B: 1.05% with bills,
  0.69% without, 1.09% in the paper. Figure 3 agrees: its 100 dollars grow to about 17,000 (our reading of the plot); the file gives 5,761 dollars, and 16,751 with bills. The
  paper speaks of excess returns, so this stays our inference. We compare the later years with 1.24%, what the bet itself earned.
- **Beyond relative momentum it matches.** Against a portfolio that ranks the same markets by past return, 0.83% per month is left (paper: 0.76%). Table 5 fits returns
  above bills when every series is scaled to a volatility of 10% a year, a scale that the paper does not mention.
- **The smile hangs on a few quarters.** The coefficient is 1.82 (paper: 1.99), and its plain t of 3.8 is the paper's. Our test allows for a slope
  that few dates carry, and is not sure (t = 1.8). Without the best quarter of the strategy, the last of 2008, it is 1.44. All fifths of the quarters are in [`smile.csv`](results/smile.csv).

<!-- table classes: Markets, Paper beyond relative %, Paper t, Ours %, Ours t, Gain in sample %, t in sample, Gain after %, t after, Cost since 2003 % -->
| Markets | Paper beyond relative % | Paper t | Ours % | Ours t | Gain in sample % | t in sample | Gain after % | t after | Cost since 2003 % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 0.76 | 5.90 | 0.83 | 5.20 | 1.42 | 7.78 |  |  | 0.25 |
| Commodities | 0.57 | 4.43 | 0.61 | 4.66 | 1.21 | 9.98 |  |  | 0.40 |
| Stock indices | 0.47 | 3.00 | 0.50 | 2.64 | 1.95 | 3.48 |  |  | 0.15 |
| Bonds | 0.59 | 3.77 | 0.60 | 3.63 | 1.84 | 3.63 |  |  | 0.12 |
| Currencies | 0.42 | 3.75 | 0.47 | 4.14 | 1.17 | 4.40 |  |  | 0.14 |
<!-- /table -->

*Paper and ours: beyond relative momentum in the same class, all at 10% volatility (Table 5, Panel A). Gain, as in the files, and cost, our estimate: percent per month.*

**The two files.** AQR rebuilds the whole history at each update. Inside the sample the update gives a mean of 1.40% per month instead of 1.42% and the same 1.24% beyond the
factors. The monthly returns have a correlation of 0.97. Stock indices are almost unchanged (1.00); commodities changed most (0.93), and one month of bonds differs by 15
points. After 2009 only the update exists, so a change of method could look like a change of the effect.

## After the sample
TODO after opening

## Can it be traded?

TODO after opening. The cost is an estimate, because the files show returns and no trades. Hurst, Ooi and Pedersen ([2017](https://doi.org/10.3905/jpm.2017.44.1.015), Exhibit
B1) give the cost of a trade: since 2003 from 0.01% of its value for bonds to 0.10% for commodities, twice that from 1993 and six times before. These are the costs of a large
and skilled trader. We multiply them by the size of the positions and by how much of them is traded: a trend turns in 13% of months if prices are random, volatility moves
positions by 10%, and an expiring contract is replaced at two full trades, a cautious guess. That makes 0.25% per month since 2003 and 0.72% on average in the sample, when
1.42% before costs became 0.70%. No manager's fee is included. Positions follow from the volatilities in Table 1, 1965 to 2009, plus a fifth because calm months need more.

## Who pays
**In the authors' view** hedgers pay: producers and other firms that use futures to be rid of a risk. Speculators earn "positive excess returns at the expense of hedgers, who
may be willing to compensate speculators for liquidity provision in order to maintain their hedge" (p. 249). Prices may also absorb news slowly and go too far later.

**In the data.** US authorities publish every week who holds the futures. We take 12 contracts whose prices are free: seven currencies, four Treasury bonds and the S&P 500. In
the sample speculators moved with the price, by 5.2% of all open contracts in a year (t = 5.5). Their gain on it is less sure: after they bought 10 points, the next month
brought 0.047% more, against 0.07% in the paper, and this is not clearly above zero (t = 1.2). On contracts worth 10,000 dollars they gained 2.9 dollars a month and hedgers
lost 3.7 (t = 1.6 and −1.4). The sign is the authors'. Commodities, where hedgers matter most, have no free prices. TODO after opening

**Why they accept it.** TODO after opening
**What changed.** TODO after opening

## What Lean proves

[`TimeSeriesMomentum.lean`](TimeSeriesMomentum.lean) proves equations (6) and (7) of the paper for any number of markets and any relation between them. A trend follower who
holds each market in proportion to its past year earns two things: how strongly markets continue their own past, and a part that needs no trend, twelve times the average
squared expected return. Someone who always earns a reward for holding bonds looks like a trend follower. The relative trader earns the same first part, less what all markets
have in common. The third theorem is the authors' test of the random walk: if no market has an expected return, trend following gains on average exactly when markets continue
their own past. It does not show that they do. The positions are those of section 5.2; the strategy of the tables uses only the sign of the past return and divides by volatility.

## Deviations and limits

- **The returns come from the authors' firm, which sells such strategies.** Prices of futures are not free, so we cannot rebuild them. The files show no long and short side.
- **The test of who pays is ours in part.** It has 12 of the paper's contracts, stock and bond prices from other sources, and currencies without interest. The euro starts in
  1999. If a contract is no longer reported, the test goes on with the others, at least four. A report counts seven days after its date; the few that came later still are used
  too early. The positions come from the program interface of the [CFTC](https://publicreporting.cftc.gov/); we did not try to pass the robot check of its download page.
- **Known when the design was written:** we had computed no later number. The paper of Hurst, Ooi and Pedersen (2017), opened for its costs, calls trend following consistently
  profitable up to 2016, and it is widely known that funds of this kind had weak years after 2009.
- **Chosen after seeing the sample:** the scale of 10%, the reading that 1.58% includes bills, and positions a fifth larger in the costs, added by the second reader.
