# Does a market that rose for a year keep rising?

Moskowitz, Ooi and Pedersen (2012), [Time series momentum](https://doi.org/10.1016/j.jfineco.2011.11.003), *Journal of Financial Economics* 104(2), 228–250. We read the journal version in the [open copy of Lasse Pedersen](https://pages.stern.nyu.edu/~lpederse/papers/TimeSeriesMomentum.pdf).
We found no code of the authors, but AQR, the firm of two of them, publishes the [monthly returns of the paper](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Original-Paper-Data) and an [update](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Factors-Monthly).

> **Summary.** Buying what rose over twelve months and selling what fell, market by market, earned 1.58% a month in the paper beyond what stocks and
> other known factors explain. With the authors' own returns we find 1.24%; the published number seems to include the interest on cash. From 2010 to
> May 2026, 0.29% a month was left: the fall is clear, but the data do not say whether any of the gain remains. The whole gain, including the part
> that the known factors explain, was 0.44% a month before costs and 0.19% after them, so a profit is not shown. The paper says that the payers are
> companies that use the futures market to protect themselves against a risk; in the twelve contracts that we could measure this was never clear, and
> since 2010 we do not see it.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **inconclusive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1985-01 to 2009-12 | 1985-01 to 2009-12 | 2010-01 to 2026-05 |  | 2012-06 to 2026-05 |
| **Trend following beyond market, size, value and momentum**, % per month | 1.58 (8.0)\* | 1.24 (5.8)\* | 0.29 (1.1) |  | 0.30 (1.2) |
| Trend following, all of its gain, % per month |  | 1.42 (7.8)\* | 0.44 (1.9) | 0.86 (1.1) | 0.37 (1.2) |
| … the same after trading costs |  | 0.70 (3.5)\* | 0.19 (0.8) | 0.61 (0.8) | 0.12 (0.4) |
| Trend following beyond relative momentum in the same markets, at 10% volatility, % per month (data 1985-01 to 2025-01) | 0.76 (5.9)\* | 0.83 (5.2)\* | 0.36 (2.1) |  | 0.33 (1.7) |
| Extra gain when stocks move much: coefficient on the squared quarterly return of the market, coefficient | 1.99 (3.9)\* | 1.82 (1.8) | −0.71 (−0.6) |  | −0.50 (−0.6) |
| Speculators' yearly change of position in the direction of the past year's price, % of open interest (data 1987-01 to 2026-11) |  | 5.21 (5.5)\* | 8.47 (8.4)\* | 6.33 (4.7)\* | 8.83 (7.7)\* |
| Next month's return after speculators bought 10 points from the others in a year, % per month (data 1987-02 to 2026-11) | 0.070 (2.7)\* | 0.047 (1.2) | −0.012 (−0.4) |  | −0.0080 (−0.3) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **23%** of the effect in the sample (95% interval −21% to 75%). The drop is 0.95 (t = 2.87, p = 0.004).
- Half-life, if it decayed exponentially from the end of the sample: 2.70 years (95% interval 0 to 19.0 years).
- What these data can show: an unchanged effect would come out above zero with probability 99%; the smallest effect that would be found with a probability of 80% is 0.76. If half of the effect were lost, this would show as a drop with probability 57%, and as *decayed* less often, since the effect must then also stay above zero.

![Trend following beyond market, size, value and momentum over time](results/effect.svg)

Data: 16 public files, addresses and hashes in `results/results.json`. The design was public in commit `9aa16ef` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Look at one market at a time. If it earned more than Treasury bills over the past twelve months, buy it; if less, sell it. Hold for a month and
repeat. Each position is sized to a volatility of 40% a year, that is, so that its value typically swings by that much. With 58 futures and currency
forwards from 1985 to 2009 this earned 1.58% per month beyond what the known factors explain: the stock market, company size, value (cheap against
expensive stocks) and momentum (Table 3). The rule gained in each of the 58 markets (p. 236). The strategy did best when stocks moved most, up or
down, which the authors call a smile. If prices moved at random, a rule based on past prices should earn nothing. Ordinary
[momentum](../momentum/README.md) compares stocks with each other; this rule compares a market with its own past. We also test rules of this kind on
cryptocurrencies ([Bitcoin](../bitcoin-momentum/README.md), [151 strategies](../trading-strategies-151/README.md)) and, without short positions, on
stocks and four other asset classes ([moving averages](../moving-average-timing/README.md): there the risk stayed lower, but a gain is not shown).

## Reproduction

We use the authors' own returns. For the stock market we take AQR's return of developed countries, where the paper takes the MSCI World index.
- **The published 1.58% seems to include the interest on Treasury bills.** The file says that its returns are in excess of bills. After the known
  factors, 1.24% per month is left. When we add the bill rate to them we get 1.60% with a plain t of 8.0, against 1.58% and 7.99 in Table 3 of the
  paper (the t-value is the estimate divided by its standard error, and about 2 is needed to call a result clear; *plain* means that all months count
  as independent). Per quarter we get 4.71% against 4.75%. The same holds for Panel B of that table, with other factors: 1.05% with bills, 0.69%
  without, 1.09% in the paper. Figure 3 agrees: its 100 dollars grow to about 17,000 (our reading of the plot); with the returns of the file they grow
  to 5,761 dollars, and to 16,751 with bills. The paper speaks of excess returns, so this stays our inference. We compare the later years with 1.24%,
  what the bet itself earned.
- **Beyond relative momentum it matches.** Against a portfolio that ranks the same markets by past return, 0.83% per month is left (paper: 0.76%). We
  can match Table 5 with returns above bills if we scale every series to a volatility of 10% a year; the paper does not mention this scale. Taken
  alone, commodities, stock indices, bonds and currencies each keep between 0.47% and 0.61%, against 0.42% to 0.59% in the paper
  ([table](results/classes.csv)).
- **The smile depends on a few quarters.** The coefficient is 1.82 (paper: 1.99), and its plain t of 3.8 matches the paper's. Our test takes into
  account that a few dates may carry the slope, and then the result is not clear (t = 1.8), so this part is only *partly* reproduced. Without the best
  quarter of the strategy, the last of 2008, the coefficient is 1.44.

**The two files.** AQR rebuilds the whole history at each update. Inside the sample the update gives a mean of 1.40% per month instead of 1.42% and
the same 1.24% beyond the factors. The monthly returns have a correlation of 0.97. Stock indices are almost unchanged (1.00); commodities changed most
(0.93), and one month of bonds differs by 15 percentage points. After 2009 only the update exists, so a change of method could look like a change of
the effect.

## After the sample

The gain fell, and how much of it is left cannot be told. From 2010 to May 2026 the rule earned 0.29% a month beyond the factors, after 1.24%. That is
23% of the old gain, but the interval runs from −0.25% to 0.83%: from nothing to more than half. An unchanged effect would almost surely have shown
(99%), and the fall of 0.95 points is more than chance would explain (t = 2.9). The verdict is *inconclusive* and not *mostly gone* because half of
the old gain may still be there. In a period of this length, a loss of half would show as a drop only 57% of the time.

**How fast.** If the decline was smooth, the effect halved every 2.7 years (its *half-life*), but the figure looks more like a step than a slope: the
five blocks of the sample lie between about 0.8% and 1.6%, the three later ones between about zero and 0.5%, all with wide intervals. In the whole
gain, with the part that the factors explain, the most likely break is March 2009 (p = 0.006, the probability that chance alone makes such a break),
before the sample ends and three years before the article was printed; the date is rough. Since publication the rule earned 0.30%, as much as from
2010 on. Beyond relative momentum 0.36% is left (t = 2.1, at the edge; data to January 2025).

<!-- table classes: Markets, Gain in sample %, t in sample, Gain after %, t after, Cost since 2003 % -->
| Markets | Gain in sample % | t in sample | Gain after % | t after | Cost since 2003 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 1.42 | 7.78 | 0.44 | 1.89 | 0.25 |
| Commodities | 1.21 | 9.98 | 0.24 | 0.88 | 0.40 |
| Stock indices | 1.95 | 3.48 | 0.19 | 0.30 | 0.15 |
| Bonds | 1.84 | 3.63 | 1.10 | 1.50 | 0.12 |
| Currencies | 1.17 | 4.40 | 0.29 | 0.89 | 0.14 |
<!-- /table -->

*Percent per month: the gain before costs and our estimate of the cost.* Commodities, stock indices and currencies kept between a tenth and a quarter
of their gain. Bonds kept more than half, but their 1.10% is not clear either (t = 1.5). Bonds were already special in the sample: in the paper's own
split (Table 5, Panel B) 0.70 of their 1.05 points needed no trend, only the steady reward for holding them; in all markets together it was 0.29 of
0.83.

**The smile.** In the quarters that were worst for stocks (the worst fifth, with limits taken from the sample) the rule still earned 5.3% a quarter;
in the sample it was 6.5%. In the best fifth it lost 1.6%, where it had earned 6.2% ([table](results/smile.csv)). So the rule still seems to gain when
stocks fall, but no longer when they rise strongly. These are 11 and 14 quarters: a hint, no more. The coefficient of the smile is −0.71 now (t =
−0.6); it was not clear in the sample either, so the verdict is *nothing to follow*.

## Can it be traded?

A profit is not shown. All of the gain, factors included, was 0.44% a month before costs (t = 1.9) and 0.19% after them (t = 0.8, interval −0.31% to
0.69%). The Sharpe ratio, the yearly return per unit of volatility, fell from 1.38 to 0.40 before costs. The first reason is the *size* of the effect:
even without costs it is not clearly above zero. *Costs* come second and take more than half of what is left; in commodities they take more than all
of it (0.40% against 0.24%). Third, the *data are few*: in these 16 years a gain before costs would have to be 0.70% a month to be found four times
out of five. Nobody has to borrow anything to bet on a fall, since a future is sold as easily as it is bought. We have not measured how much money can
follow the rule; Baltas and Kosowski
([2013](https://climateinstitute.edhec.edu/publications/momentum-strategies-futures-markets-and-trend-following-funds), abstract) found no clear limit
for funds of this kind.

**Where the costs come from.** The cost is an estimate, because the files show returns and no trades. Hurst, Ooi and Pedersen
([2017](https://doi.org/10.3905/jpm.2017.44.1.015), Exhibit B1) give the cost of a trade: since 2003 from 0.01% of its value for bonds to 0.10% for
commodities, twice as much in the years from 1993 and six times as much before. These are the costs of a large and skilled trader. We multiply them by
the size of the positions and by how much of them is traded: a trend changes direction in 13% of months if prices are random, changes of volatility
move positions by 10% a month, and the replacement of an expiring contract counts as two full trades, a cautious guess. That makes 0.25% per month
since 2003 (the published costs stop in 2016, and we keep the last ones) and 0.72% on average in the sample, where 1.42% before costs became 0.70%. No
manager's fee is included. We derive the size of the positions from the volatilities in Table 1, 1965 to 2009, and add a fifth, because calm months
need larger positions.

## Who pays

**In the authors' view** hedgers pay: producers and other firms that use futures to get rid of a risk. Speculators earn "positive excess returns at
the expense of hedgers, who may be willing to compensate speculators for liquidity provision in order to maintain their hedge" (p. 249). The authors
add that prices may absorb news slowly and later go too far.

**In the data.** US authorities publish every week which groups of traders hold the futures. We take 12 contracts whose prices are free: seven
currencies, four Treasury bonds and the S&P 500. In the sample speculators followed the price: in a year they moved their position in its direction by
5.2% of all open contracts (t = 5.5). Whether they gained from this is less sure: after they had bought 10 points (percent of all open contracts) from
the others in a year, the next month brought 0.047% more, against 0.07% in the paper, and this is not clearly above zero (t = 1.2): the paper's result
is not reproduced here. On contracts worth 10,000 dollars they gained 2.9 dollars a month and hedgers lost 3.7 (t = 1.6 and −1.4). The signs are those
of the authors' story. Futures on commodities, where the story fits best, have no free prices.

Since 2010 one half of the story is stronger and the other cannot be seen. Speculators follow the price more than before: 8.5% of all open contracts
in a year (t = 8.4). But we do not see anybody pay them: after they had bought 10 points, the next month brought −0.012% (t = −0.4). The interval,
−0.072% to 0.048%, excludes the paper's 0.07%. On the same 10,000 dollars speculators lost 0.8 dollars a month and hedgers gained 2.1 (t = −0.5 and
0.9, [table](results/who_gains.csv)). All of these may be zero. So we cannot say that hedgers *stopped* paying: in these 12 contracts it was never
clear that they paid. Only the trend follower's own costs are certain; they go to brokers and dealers.

**Why they accept it.** In the authors' story a hedger is a firm that must get rid of a risk. Such a firm looks at the business and not at the futures
account; a small loss there is the price of insurance. Two reasons why hedgers may pay less now, *both hypotheses for our contracts*: more speculators
offer the insurance, so it is cheap; or the speculators pay something back. In commodities, Kang, Rouwenhorst and Tang
([2020](https://doi.org/10.1111/jofi.12845), abstract) find that hedgers largely win back what they pay for insurance, by taking the other side when
speculators need to trade quickly. Another possible loser is whoever reacts late to news and sells too early in a rise. Our data cannot show such a
loser.

**What changed.** Four things can shrink an effect; our numbers separate only some of them.
- *Luck.* Pure chance around one constant gain is unlikely (p = 0.004). But rules become known because their past was good, so the old number is
  probably somewhat too high. The test does not allow for this, and we cannot say how much of the fall it explains. Huang and others
  ([2020](https://doi.org/10.1016/j.jfineco.2019.08.004), abstract) find little evidence of trends market by market; a rule that follows each market's
  long-run average return earned virtually the same.
- *Readers and rivals.* The article came out in May 2012, after the likely break, but funds followed trends long before: in the paper the rule
  explains the whole average return of an index of managed futures funds from 1994 on (p. 244). In our 12 contracts speculators began to follow the
  price more closely around June 2005 (3.5% of open contracts in a year before, 9.2% after, p = 0.001), some years before the gain fell. The assets of
  managed futures grew from 206 to 331 billion dollars between January 2009 and June 2013 (Hutchinson and O'Brien,
  [2014](https://www.ucc.ie/en/media/research/centreforinvestmentresearch/wp/TrendFollowingFeb2014.pdf), p. 3; such a fund paid for the study). That
  these funds took the gain from each other fits this but stays a *hypothesis*; the early test of capacity cited above speaks against it.
- *Costs* were not the cause: by our estimate they fell, and the gain shrank even before costs are subtracted.
- *The market itself. Evidence from others, which describes the loss more than it explains it:* the authors' own firm finds that from 2010 to 2018
  markets made smaller moves, while the rule caught as much of a move as ever (Babu and others, [2020](https://doi.org/10.3905/jpm.2020.1.133),
  [copy](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-You-Cant-Always-Trend-When-You-Want.pdf)). Goulding, Harvey and Mazzoleni
  ([2023](https://doi.org/10.1080/0015198X.2023.2270084),
  [copy](https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf)) count more changes of trend from 2009 to 2019.
- *Why it moved less is open.* Georgopoulou and Wang ([2017](https://doi.org/10.1093/rof/rfw048),
  [copy](https://pure.manchester.ac.uk/ws/portalfiles/portal/39718724/The_Trend_is_Your_Friend_Time_Series_Momentum_Strategies_Across_Equity_and_Commodity_Markets.pdf),
  p. 23) find that such rules gained less on stock and commodity indices while the Federal Reserve bought bonds, but for commodities this is not
  clear. In our table commodities lost four fifths of their gain, so central banks can hardly be the whole explanation. That they were a cause at all
  is a *hypothesis*. Trends also paid half as much in the four years after the start of a financial crisis (Hutchinson and O'Brien). Those years are
  over, and our later years are too few to show whether the gain came back.

## What Lean proves

[`TimeSeriesMomentum.lean`](TimeSeriesMomentum.lean) proves equations (6) and (7) of the paper for any markets, related in any way, whose average
returns stay the same. Whoever holds each market in proportion to its past year earns two things: how strongly markets continue their own past, and a
part that needs no trend, twelve times the average squared expected return. The relative trader, who compares the markets with each other, earns the
same first part, less the trend in the average of all markets, plus a reward if average returns differ between markets. If no market earns anything on
average, the rule gains on average exactly when markets, on average over all of them, continue their own past. Lean cannot show that they do.

**What went wrong.** [`TimeSeriesMomentumOutcome.lean`](TimeSeriesMomentumOutcome.lean) treats the traded rule, which uses only the sign of the past
year. Its gain has two parts: the share of a past move that continues, times the size of the moves; and a steady part, the drift in the direction that
the rule takes more often. So in the same markets its gain before costs can fall for three reasons only: a smaller share of a move continues, the
moves are smaller relative to the volatility, or the steady part shrinks. We did not measure which it was; the evidence from others above speaks for
smaller moves and more changes of trend. If the steady part stayed the same and is not negative, 1.42% before and 0.44% after mean that trends pay at
most 31% of what they paid. The whole gain still covered the costs on average; trends alone do so only if the steady part is below 0.19%. If the
steady part is a third of the old gain, about its share in the paper, trends pay nothing now. Even if the profit after costs is real, it would take
more than 96 years to show clearly. We know neither whether the steady part stayed the same nor the true averages.

## Deviations and limits

- **The returns come from the authors' firm, which sells such strategies.** Prices of futures are not free, so we cannot rebuild them. The files do
  not separate the long positions from the short ones.
- **The test of who pays is partly our own.** It has 12 of the paper's contracts, stock and bond prices from other sources, and currencies without
  interest. The euro starts in 1999. If a contract is no longer reported, the test goes on with the others, at least four. We use a report from seven
  days after its date; the few that were published even later are therefore used too early. The positions come from the program interface of the
  [CFTC](https://publicreporting.cftc.gov/); we did not try to pass the robot check of its download page.
- **Known when the design was written:** no later number had been computed, and nothing was changed after the opening. Hurst, Ooi and Pedersen (2017) call trend following consistently profitable up to 2016; the weak years of such funds after 2009 are widely known.
- **What could overturn this.** Half of the old gain may still be there, and a few years of long moves would show it. All later returns come from one file whose history is rebuilt at each update. The test of who pays leaves out commodities, where hedgers may still pay.
- **Chosen after seeing the sample:** the scale of 10%, the reading that 1.58% includes bills, and positions a fifth larger in the costs, added by the second reader.
