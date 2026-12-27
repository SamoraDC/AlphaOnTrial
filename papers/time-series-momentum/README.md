# Does a market that rose for a year keep rising?

Moskowitz, Ooi and Pedersen (2012), [Time series momentum](https://doi.org/10.1016/j.jfineco.2011.11.003), *Journal of Financial Economics* 104(2),
228–250. We read the journal version in the [open copy of Lasse Pedersen](https://pages.stern.nyu.edu/~lpederse/papers/TimeSeriesMomentum.pdf). We
found no code, but AQR, the firm of two of the authors, publishes the [monthly returns of the
paper](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Original-Paper-Data) and an
[update](https://www.aqr.com/Insights/Datasets/Time-Series-Momentum-Factors-Monthly).

> **Summary.** This paper reports 1.58% a month for trend following, but with the authors' own returns we get 1.24%, and the difference seems to be
> the interest on cash. The rule is simple: market by market, buy what rose over the past twelve months and sell what fell. Both numbers count only
> the gain that stocks and other known factors don't explain, and from 2010 to May 2026 this gain was 0.29% a month. The fall is clear, but the data
> don't say whether anything is left. In these later years the whole gain, known factors included, was 0.44% a month before costs and 0.19% after
> them, and neither is clearly above zero. The paper names the payers: companies that use futures to protect themselves against a risk. In the twelve
> contracts that we could measure this was never clear, and since 2010 we don't see it.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **23%** of the effect is left (95% interval −21% to 75%). The drop is 0.95 (t = 2.87, p = 0.004).
- If the effect decayed exponentially from the end of the sample, its half-life is 2.70 years (95% interval 0 to 19.0 years).
- Had nothing changed, the effect would have come out above zero with probability 99%. Had half of it gone, that would have shown as a drop with probability 57%. The smallest effect found with a probability of 80% is 0.76.

![Trend following beyond market, size, value and momentum over time](results/effect.svg)

Data: 16 public files, addresses and hashes in `results/results.json`. The design was public in commit [`9aa16ef`](https://github.com/SamoraDC/AlphaOnTrial/blob/9aa16efe0f/papers/time-series-momentum/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

Look at one market at a time. If it earned more than Treasury bills over the past twelve months, buy it; if less, sell it. Hold for a month and
repeat, with every position sized to a volatility of 40% a year. If prices moved at random, a rule based on past prices should earn nothing. The
authors ran this one on 58 futures and currency forwards from 1985 to 2009, and it gained in each of the 58 markets (p. 236). Together they earned
1.58% a month beyond the stock market, company size, value and momentum (Table 3). The strategy did best when stocks moved most, up or down, which the
authors call a smile.

Ordinary [momentum](../momentum/README.md) compares stocks with each other, while this rule compares a market with its own past. We test relatives of
it on cryptocurrencies ([Bitcoin](../bitcoin-momentum/README.md), [151 strategies](../trading-strategies-151/README.md)) and, without short positions,
on stocks and four other asset classes ([moving averages](../moving-average-timing/README.md)), where the risk stayed lower but a gain is not shown.

## Reproduction

We use the authors' own returns, so we ought to land on their number. We don't: beyond the known factors we find 1.24% a month and not 1.58%. (For the
stock market we take AQR's return of developed countries, where the paper takes the MSCI World index.)

The interest on Treasury bills seems to be the reason. The file says that its returns are in excess of bills. When we add the bill rate back we get
1.60% a month with a plain t of 8.0, against 1.58% and 7.99 in Table 3 of the paper. (*Plain* means that all months count as independent.) Other
places in the paper point the same way. Per quarter we get 4.71% with bills, against 4.75%. In Panel B of the table, which uses other factors, we get
1.05% with bills and 0.69% without them, and the paper has 1.09%. In Figure 3 the paper's 100 dollars grow to about 17,000 (our reading of the plot);
the returns of the file turn them into 5,761 dollars, or 16,751 with bills. The paper speaks of excess returns, so this stays our inference. We
compare the later years with 1.24%, which is what the bet itself earned.

Beyond relative momentum we do match the paper. Against a portfolio that ranks the same markets by past return, 0.83% a month is left, and 0.76% in
the paper. We match its Table 5 with returns above bills once every series is scaled to a volatility of 10% a year, a scale that the paper does not
mention. Taken alone, commodities, stock indices, bonds and currencies each keep between 0.47% and 0.61%, against 0.42% to 0.59% in the paper
([table](results/classes.csv)).

The smile hinges on a few quarters. Its coefficient is 1.82 (1.99 in the paper), and its plain t of 3.8 matches the paper's. But our test allows for
the fact that a few dates may carry the slope, and then the t-value is 1.8, which makes this part only *partly* reproduced. Without the strategy's
best quarter, the last of 2008, the coefficient is 1.44.

AQR rebuilds the whole history at each update, and after 2009 only the update exists, so a change of method could look like a change of the effect.
Inside the sample we can compare the two files, and overall they agree: the update has a mean of 1.40% a month instead of 1.42% and the same 1.24%
beyond the factors, and the monthly returns have a correlation of 0.97. Stock indices are almost unchanged (1.00). Commodities changed most (0.93),
and one month of bonds differs by 15 percentage points.

## After the sample

The gain fell, and we can't tell how much of it is left. From 2010 to May 2026 the rule earned 0.29% a month beyond the factors, 23% of what it had
earned before. A fall of this size is more than chance would explain (t = 2.9), and an unchanged effect would almost surely have shown up (99%). But
the interval for the later gain runs from −0.25% to 0.83%, from nothing to more than half of the old one. That is why the verdict is *inconclusive*
and not *mostly gone*. In a period of this length a loss of half would show as a drop only 57% of the time. Half of the old gain may still be there,
and a few years of long moves would show it.

The fall looks more like a step than a slope. As a smooth decline, the effect would halve every 2.7 years, but in the figure the five blocks of the
sample lie between about 0.8% and 1.6% and the three later ones between about zero and 0.5%, all with wide intervals. In the whole gain, with the part
that the factors explain, the most likely break is March 2009 (p = 0.006). That is before the end of the sample and three years before the article was
printed, but the date is rough. Beyond relative momentum 0.36% is left, which is borderline (t = 2.1, data to January 2025).

<!-- table classes: Markets, Gain in sample %, t in sample, Gain after %, t after, Cost since 2003 % -->
| Markets | Gain in sample % | t in sample | Gain after % | t after | Cost since 2003 % |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 1.42 | 7.78 | 0.44 | 1.89 | 0.25 |
| Commodities | 1.21 | 9.98 | 0.24 | 0.88 | 0.40 |
| Stock indices | 1.95 | 3.48 | 0.19 | 0.30 | 0.15 |
| Bonds | 1.84 | 3.63 | 1.10 | 1.50 | 0.12 |
| Currencies | 1.17 | 4.40 | 0.29 | 0.89 | 0.14 |
<!-- /table -->

*Percent per month: the gain before costs and our estimate of the cost.*

Commodities, stock indices and currencies kept between a tenth and a quarter of their gain. Bonds kept more than half, but their 1.10% is not clear
either (t = 1.5), and they were already special in the sample. In the paper's own split (Table 5, Panel B), 0.70 of their 1.05 points needed no trend,
only the steady reward for holding them. In all markets together it was 0.29 of 0.83.

Half of the smile may be gone. In the quarters that were worst for stocks (the worst fifth, with limits taken from the sample) the rule still earned
5.3% a quarter, against 6.5% in the sample. In the best fifth it went from a gain of 6.2% to a loss of 1.6% ([table](results/smile.csv)). So the rule
still seems to gain when stocks fall, but no longer when they rise strongly. These are 11 and 14 quarters, which is a hint and no more. The
coefficient is now −0.71 (t = −0.6). It wasn't clear in the sample either, so there is *nothing to follow*.

Why did the gain shrink? Chance around one constant gain is an unlikely answer (p = 0.004), and costs were not the cause: by our estimate they fell,
and the gain shrank even before they are subtracted. The old number is probably somewhat too high, though, since a rule becomes known because its past
was good. Our test doesn't allow for this, and we can't say how much of the fall it explains. Huang and others
([2020](https://doi.org/10.1016/j.jfineco.2019.08.004), abstract) find little evidence of trends market by market, and a rule that follows each
market's long-run average return earned virtually the same.

The best description of the loss comes from other studies, and it says more about how than about why. The authors' own firm finds that markets made
smaller moves from 2010 to 2018, while the rule caught as much of a move as ever (Babu and others, [2020](https://doi.org/10.3905/jpm.2020.1.133),
[copy](https://www.aqr.com/-/media/AQR/Documents/Journal-Articles/JPM-You-Cant-Always-Trend-When-You-Want.pdf)). Goulding, Harvey and Mazzoleni
([2023](https://doi.org/10.1080/0015198X.2023.2270084),
[copy](https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf)) count more changes of trend from 2009 to 2019. Why
markets moved less is open. Georgopoulou and Wang ([2017](https://doi.org/10.1093/rof/rfw048),
[copy](https://pure.manchester.ac.uk/ws/portalfiles/portal/39718724/The_Trend_is_Your_Friend_Time_Series_Momentum_Strategies_Across_Equity_and_Commodity_Markets.pdf),
p. 23) find that such rules gained less on stock and commodity indices while the Federal Reserve bought bonds, but for commodities this is not clear.
In our table commodities lost four fifths of their gain, so central banks can hardly be the whole explanation, and that they were a cause at all is a
hypothesis. Trends also paid half as much in the four years after the start of a financial crisis (Hutchinson and O'Brien,
[2014](https://www.ucc.ie/en/media/research/centreforinvestmentresearch/wp/TrendFollowingFeb2014.pdf); a managed futures fund paid for the study).
Those years are over, and our later years are too few to show whether the gain came back.

## Can it be traded?

Since 2010 the whole gain, factors included, was 0.44% a month before costs. Our estimate of the costs takes 0.25% of that, which leaves 0.19%
(t = 0.8, interval −0.31% to 0.69%), and we can't show a profit. Even without costs the gain is not clearly above zero (t = 1.9), and the Sharpe ratio
before costs fell from 1.38 to 0.40. In commodities the costs take more than all of it, 0.40% against 0.24%. With only 16 years of data, a gain before
costs has to reach 0.70% a month before a test like ours finds it four times out of five.

Shorting is no obstacle, since a future is sold as easily as it is bought. We have not measured how much money can follow the rule. Baltas and
Kosowski ([2013](https://climateinstitute.edhec.edu/publications/momentum-strategies-futures-markets-and-trend-following-funds), abstract) found no
clear limit for funds of this kind.

The cost is our estimate, because the files show returns and no trades. Hurst, Ooi and Pedersen ([2017](https://doi.org/10.3905/jpm.2017.44.1.015),
Exhibit B1) give the cost of a trade for a large and skilled trader. Since 2003 it goes from 0.01% of the value traded for bonds to 0.10% for
commodities; in the years from 1993 it was twice as much, and before that six times as much. We multiply this by the size of the positions and by how
much of them is traded. A trend changes direction in 13% of months if prices are random, changes of volatility move positions by 10% a month, and
replacing an expiring contract counts as two full trades, which is a cautious guess. That makes 0.25% a month since 2003 (the published costs stop in
2016, and we keep the last ones). In the sample it was 0.72% on average, and 1.42% before costs became 0.70%. We derive the size of the positions from
the volatilities in Table 1, 1965 to 2009, and add a fifth, because calm months need larger positions. No manager's fee is included.

## Who pays

The authors say that hedgers pay, and in our data we can't confirm it. Hedgers are producers and other firms that use futures to get rid of a risk.
Speculators earn "positive excess returns at the expense of hedgers, who may be willing to compensate speculators for liquidity provision in order to
maintain their hedge" (p. 249). The authors add that prices may absorb news slowly and later go too far.

US authorities publish every week which groups of traders hold the futures. We take 12 contracts whose prices are free: seven currencies, four
Treasury bonds and the S&P 500. Futures on commodities, where the story fits best, have no free prices, so hedgers may still pay there without our
seeing it. In the sample speculators did follow the price. In a year they moved their position in its direction by 5.2% of all open contracts
(t = 5.5). Whether they gained from it is less certain. After they had bought 10 points (percent of all open contracts) from the others in a year, the
next month brought 0.047% more. The paper has 0.07%, and ours is not clearly above zero (t = 1.2), so this result is *not reproduced* here. On
contracts worth 10,000 dollars speculators gained 2.9 dollars a month and hedgers lost 3.7 (t = 1.6 and −1.4). The signs, at least, are those of the
authors' story.

Since 2010 one half of the story has become stronger, and we can't find the other. Speculators follow the price more than before: 8.5% of all open
contracts in a year (t = 8.4). But we see no one paying them. After they had bought 10 points, the next month brought −0.012% (t = −0.4), with an
interval of −0.072% to 0.048% that excludes the paper's 0.07%. On the same 10,000 dollars speculators lost 0.8 dollars a month and hedgers gained 2.1
(t = −0.5 and 0.9, [table](results/who_gains.csv)). All of these may be zero. So we can't say that hedgers *stopped* paying, because in these 12
contracts it was never clear that they paid. The one certain bill is the trend follower's own costs, which go to brokers and dealers.

Why would a hedger pay at all? In the authors' story it is a firm that must get rid of a risk. Such a firm looks at its business and not at the
futures account, where a small loss is the price of insurance. Hedgers may pay less now because more speculators offer this insurance and make it
cheap, or because the speculators pay something back. For our contracts both are hypotheses. In commodities, Kang, Rouwenhorst and Tang
([2020](https://doi.org/10.1111/jofi.12845), abstract) find that hedgers largely win back what they pay for insurance, by taking the other side when
speculators need to trade quickly. Another possible loser is the investor who reacts late to news and sells too early in a rise. Our data can't show
that one.

The trend followers may also have taken the gain from each other. The assets of managed futures grew from 206 to 331 billion dollars between January
2009 and June 2013 (Hutchinson and O'Brien, p. 3). The article came out in May 2012, after the likely break, but funds followed trends long before: in
the paper the rule explains the whole average return of an index of managed futures funds from 1994 on (p. 244). And in our 12 contracts speculators
began to follow the price more closely around June 2005 (3.5% of open contracts in a year before, 9.2% after, p = 0.001), some years before the gain
fell. Such rivalry would fit, but it stays a hypothesis, and the early test of capacity cited above speaks against it.

## What Lean proves

A trend follower is paid for more than trends. If markets have a steady reward, the rule collects some of that too. Take a trader who holds each
market in proportion to its past year. By equation (7) of the paper their gain has two parts: how strongly markets continue their own past, and twelve
times the average squared expected return, which needs no trend. By equation (6) the relative trader, who compares the markets with each other, earns
the same first part, less the trend in the average of all markets, plus a reward if average returns differ between markets.
[`TimeSeriesMomentum.lean`](TimeSeriesMomentum.lean) proves both for any markets, related in any way, whose average returns stay the same. If no
market earns anything on average, the rule gains on average if, and only if, markets continue their own past, on average over all of them. Lean cannot
show that they do.

The rule that was traded uses only the sign of the past year, and [`TimeSeriesMomentumOutcome.lean`](TimeSeriesMomentumOutcome.lean) treats that one.
Its gain has two parts as well: the share of a past move that continues, times the size of the moves, and a steady part, the drift in the direction
that the rule takes more often. So in the same markets its gain before costs can fall for three reasons only: a smaller share of a move continues, the
moves are smaller relative to the volatility, or the steady part shrinks. We did not measure which it was. The studies cited above speak for smaller
moves and more changes of trend.

Suppose that the steady part stayed the same and is not negative. Then 1.42% before and 0.44% after mean that trends pay at most 31% of what they
paid. The whole gain still covered the costs on average, but trends alone do so only if the steady part is below 0.19%. If it is a third of the old
gain, about its share in the paper, trends pay nothing now. And even if the profit after costs is real, it would take more than 96 years to show
clearly. We know neither whether the steady part stayed the same nor the true averages.

## Deviations and limits

- Known before the design: we had computed no later number, and nothing was changed after the opening. But Hurst, Ooi and Pedersen (2017) call trend
  following consistently profitable up to 2016, and the weak years of such funds after 2009 are widely known.
- The returns come from the authors' firm, which sells such strategies, and all later ones from a single file whose history is rebuilt at each update.
  Prices of futures are not free, so we can't rebuild them. The files do not separate the long positions from the short ones.
- The test of who pays is partly our own. It has 12 of the paper's contracts, stock and bond prices from other sources, and currencies without
  interest. The euro starts in 1999. If a contract is no longer reported, the test goes on with the others, at least four. We use a report from seven
  days after its date, so the few that were published even later are used too early. The positions come from the program interface of the
  [CFTC](https://publicreporting.cftc.gov/); we did not try to pass the robot check of its download page.
- We chose the scale of 10% and the reading that 1.58% includes bills after seeing the sample. The same goes for the positions that are a fifth larger
  in the costs, which were added in review.
