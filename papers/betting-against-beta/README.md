# Does it pay to buy low-beta stocks with borrowed money?

Frazzini and Pedersen (2014), [Betting against beta](https://doi.org/10.1016/j.jfineco.2013.10.005), *Journal of Financial Economics* 111(1), 1–25.
There is an [open copy of the journal
version](https://research-api.cbs.dk/ws/portalfiles/portal/60082899/lasse_heje_pedersen_et_al_betting_against_beta_publishersversion.pdf), and Tables
B1 to B9 are in the [authors' version of May 2013](https://pages.stern.nyu.edu/~lpederse/papers/BettingAgainstBeta.pdf). We found no code by the
authors, but we use [the factor that they publish](https://www.aqr.com/Insights/Datasets/Betting-Against-Beta-Equity-Factors-Monthly).

> **Summary.** Before costs, this bet still pays. Low-beta stocks earn almost as much as high-beta stocks, so Frazzini and Pedersen buy the first with
> borrowed money and short the second. That made 0.70% a month in the paper, 0.68% in the file that the authors keep up to date, and 0.50% since April
> 2012, which may or may not be a real decline. But the paper's version holds so much of the very smallest companies that, with the average trading
> costs of 1968 to 2017, it has made −0.14% a month since 2012. The value-weighted version is cheap to trade and keeps 0.36%, but that may still be
> luck. So we can't call either of them profitable. On the other side are investors who want more than the market return, can't or won't borrow, and
> end up with high-beta stocks that pay little for their risk.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **still positive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1926-01 to 2012-03 | 1930-12 to 2012-03 | 2012-04 to 2026-10 | 2012-04 to 2014-01 | 2014-02 to 2026-10 |
| **Betting against beta, US stocks**, % per month | 0.70 (7.1)\* | 0.68 (3.7)\* | 0.50 (2.9)\* | 1.23 (8.4)\* | 0.39 (2.3)\* |
| … the same after trading costs |  | 0.042 (0.2) | −0.14 (−0.8) | 0.60 (4.1)\* | −0.24 (−1.4) |
| The same, beyond market, size, value and momentum, % per month | 0.55 (5.6)\* | 0.54 (3.4)\* | 0.46 (2.0) |  | 0.38 (1.5) |
| The same outside the US, % per month (data 1987-02 to 2026-10) | 0.64 (4.7)\* | 0.76 (3.1)\* | 0.77 (3.7)\* | 1.12 (4.0)\* | 0.72 (3.2)\* |
| The same in the US with stocks weighted by size, % per month (data 1963-07 to 2026-10) | 0.51 (5.2)\* | 0.34 (2.0) | 0.48 (1.7) | 0.79 (2.5) | 0.44 (1.4) |
| … the same after trading costs |  | 0.22 (1.3) | 0.36 (1.3) | 0.67 (2.2) | 0.32 (1.0) |
| Low-beta stocks leveraged to the risk of the market, minus the market, % per month (data 1963-07 to 2026-10) |  | 0.25 (2.6)\* | 0.23 (1.2) | 0.29 (1.4) | 0.22 (1.0) |
| Loss of the US factor when the TED spread rises by one point, % per month (data 1986-02 to 2021-12) | 1.90 (2.6)\* | 1.88 (1.6) | 6.39 (1.1) |  | 6.30 (1.1) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **74%** of the effect is left (95% interval 21% to 193%). The drop is 0.18 (t = 0.71, p = 0.24).
- If the effect decayed exponentially from the end of the sample, its half-life is 15.6 years (95% interval: 2.10 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 95%. Had half of it gone, that would have shown as a drop with probability 37%. The smallest effect found with a probability of 80% is 0.52.
- If there was one sudden break, its most likely date is 1957-07, from 0.32 to 0.78 (p = 0.68, searched from 1935-10 to 2022-01).

![Betting against beta, US stocks over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, by an agent that surveyed data sources: *Betting against beta, US stocks*. The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/betting-against-beta/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

In the CAPM, the textbook model, a stock's expected return rises in proportion to its beta. In the data it hardly does. This has been known since
1972, and so has a possible reason: many investors can't borrow, so they buy high-beta stocks instead (p. 2).

If that is right, the trade is to do what those investors can't. Buy low-beta stocks with borrowed money until the position moves as much as the
market, and short high-beta stocks, scaled down to the same market risk. In the US Frazzini and Pedersen made 0.70% a month with it until March 2012,
at a Sharpe ratio of 0.78, and the market, size, value and momentum leave 0.55% of that unexplained. The bet was positive in 18 of 19 other stock
markets as well (Table 5). The [working paper](https://doi.org/10.3386/w16601) dates from 2010.

## Reproduction

The authors' original file gives the paper's numbers exactly: 0.70%, t = 7.12, Sharpe ratio 0.78. But it stops in March 2012, and the update that we
need for the later years is not quite the same series. In the US the two are close: over the months that both cover, the update earns 0.68% instead of
0.72%, with a correlation of 0.97. Abroad they are not. For the same 19 countries and the same months the average rises from 0.53% to 1.04%, and
according to its file the authors' firm "reconstructs the full history" at each update. So the later numbers from abroad should be compared with our
0.76% and not with the published average.

Our t-value is much lower than the paper's. On the update it would be 6.3 if the months were independent of each other, but good years tend to follow
good ones and bad years bad ones, and our t of 3.7 allows for that.

The authors weight stocks by the rank of beta and ignore company size. To see what is left in larger companies, we rebuilt the bet from the ten
portfolios sorted on beta in [Kenneth French's library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), with equations
(15) to (17) of the paper, from July 1963 to March 2012. It earns 0.34% value-weighted and 0.55% equal-weighted, against 0.88% for the authors. So the
value-weighted version is not clearly above zero even in the sample (t = 2.0, interval from just below zero to 0.68%). The paper has a version by size
too, which earns 0.51%, but half of its money is in companies below the median size. When we split the money equally over five groups of companies by
size, we get 0.49%.

The bet also needs its leverage. With equal sums on both sides and no borrowing, we find nothing to earn: −0.10% in our data (t = −0.5), 0.03% in
Table B9.

## After the sample

Before costs the bet is alive. Since April 2012 the factor has made 0.50% a month (95% interval 0.13% to 0.87%), with the same Sharpe ratio as before,
0.70. Whether it has shrunk is another matter. The estimate is 74% of the old one, but anything from 21% to 193% fits the data, and if half of the
effect had gone, our test would have noticed with a probability of only 37%.

Cut at publication, the later years look more like decay. In the 22 months between the end of the sample and the article the factor made 1.23% a
month, and since then 0.39% (t = 2.3). The last block of years in the figure is close to zero, with a wide interval. But 22 months are few, and the
text had been public since 2010, so this proves little. It does show how easily the answer could change: for the months since publication the interval
begins at 0.01%, and a few bad years would be enough.

Outside the US the average did not fall (0.76% before, 0.77% after), although it did in 17 of 23 countries. The value-weighted US bet even made more
than before, 0.48% (t = 1.7). It was not clear in the sample, though, so its verdict is *nothing to follow*.

Part of the gain belongs to known factors. Beyond the market, size, value and momentum 0.46% is left, with an interval that begins just below zero.
Novy-Marx and Velikov ([2022](https://doi.org/10.1016/j.jfineco.2021.05.023), read in the [2018
version](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf)) say that two more, profitability and investment, explain much of the gain in the
sample, and we find the same. Beyond all of these, 0.20% a month (t = 1.0) is left in the sample since 1963 and 0.40% later (t = 2.0). In the
value-weighted version nothing is left, −0.12% and −0.01%.

## Can it be traded?

Since 2012 the paper's version has made 0.50% a month before costs. We charge 0.60% for trading and a little more for the interest on the borrowed
money, which leaves −0.14%. The value-weighted version made 0.48% and keeps 0.36%. We can't show a profit in either, but for different reasons: the
first costs too much, and for the second we have too few data.

The 0.60% is what Novy-Marx and Velikov measured for the authors' positions from 1968 to 2017. The factor buys 1.40 dollars of stocks and sells 0.70
short, weights all stocks by the rank of beta, and is renewed every month. For each dollar in it, 1.05 dollars are held in the very smallest
companies, those that together make up only 1% of the value of the market, and that is why it costs so much. The interest is what banks paid above the
Treasury, 0.59 percentage points a year (Table B6).

One average for all years is hard on the recent ones. From 2008 to 2017 trading cost only 0.26%, and at that cost 0.20% a month would be left (t =
1.2). That is no proven gain either. For 1968 to 2017 as a whole Novy-Marx and Velikov still found 0.48% after trading costs (t = 3.3), but in those
years the factor made about twice as much as since 2012.

For the value-weighted version costs are not the issue. It holds French's ten portfolios, renewed once a year, and since 2012 it has bought 1.42
dollars and sold short 0.58. For a similar version Novy-Marx and Velikov measured a cost of 0.08%, and a gain of 0.43% after it from 1968 to 2017 (t =
2.75). Our 0.36% comes after interest as well. But the true value may lie anywhere between −0.26% and 0.98%, and even before costs an effect as large
as in the sample would show with a probability of only 19%.

There is less to earn where large investors have room: since 2012 the bet has made 0.78% a month before costs in the smallest fifth of companies and
0.27% (t = 0.8) in the largest. Fees for borrowing shares are not included, and we have no costs for other countries. And losses can last. From June
1998 to February 2000 the factor lost 55% while the market gained 37%.

## Who pays

The investors on the other side need not lose money. They take more risk for almost no more pay: dollar for dollar, high-beta stocks earned only 0.10%
a month more than low-beta stocks in the sample, although they swing far more.

The paper names them as "investors facing borrowing constraints who take the other side" (p. 21). Individuals, pension funds and mutual funds want
more than the return of the market but can't borrow, so they buy high-beta stocks and bid up their prices. Mutual funds have an average beta of 1.08
and individuals 1.25, while buyout funds (0.83) and Berkshire Hathaway (0.91), who can borrow, buy low-beta stocks (Table 11).

Our data point the same way, but weakly. Scaled to the risk of the market, low-beta stocks beat the market by 0.25% a month in the sample (t = 2.6),
and high-beta stocks fell short of it by 0.09% (t = 1.1). Since 2012 the two numbers are 0.23% (t = 1.2) and 0.25% (t = 2.1). Neither of these is
clearly above zero, and our rough hedge may not have removed all of the rise of the market. The [TED
spread](https://fred.stlouisfed.org/series/TEDRATE), the interest that banks charge each other minus that of the Treasury bill, tells us little about
borrowing limits. In the sample a rise of one point costs the factor 1.9%, as in the paper, but this rests on a few months of crisis (t = 1.6). After
the sample the loss (t = 1.1) rests almost only on March 2020 (our own check, not in a table).

Why they stay on that side we know only from other papers. Some are bound by rules. Fewer than 8% of mutual funds borrow (a study of 2004, cited by
Boguth and Simutin, [2018](https://doi.org/10.1016/j.jfineco.2017.12.002)). The Federal Reserve changed the limit on loans for buying shares 22 times
from 1934 to 1974, and when it was tighter, high-beta stocks paid even less for their risk (Jylhä, [2018](https://doi.org/10.1111/jofi.12616)). For
fund managers there is also the job: a mandate to beat an index discourages them from holding low-beta stocks (Baker, Bradley and Wurgler,
[2011](https://doi.org/10.2469/faj.v67.n1.4)), and funds with much pension money buy more high-beta stocks (Christoffersen and Simutin,
[2017](https://doi.org/10.1093/rfs/hhx022)). And some buyers may simply like stocks that resemble lottery tickets. Bali and others
([2017](https://doi.org/10.1017/s0022109017000928)) find no effect once this taste is held constant. With two co-authors, Frazzini and Pedersen now
see signs of both borrowing limits and lottery demand ([2020](https://doi.org/10.1016/j.jfineco.2019.07.003)).

Meanwhile low-beta stocks and borrowed money can each be bought in one click. An [iShares
fund](https://www.ishares.com/us/products/239695/ishares-msci-usa-min-vol-factor-etf) that aims at low volatility began on 18 October 2011, before the
sample ends, and held 24.0 billion dollars on 23 December 2026. Its buyers may have pushed up the prices of low-beta stocks. Leveraged funds on US
exchanges are older (the paper names them, p. 2), but since 19 February 2021 those that meet set conditions need no individual permission
([SEC](https://www.federalregister.gov/d/2020-24781)). So investors who want more risk need high-beta stocks less. The bet itself has become popular
too. By 2018 Novy-Marx and Velikov wrote of "massive capital inflows" into such strategies, and when many make this bet, prices overshoot and later
turn back (Huang and others, [2024](https://doi.org/10.1287/mnsc.2023.4929)).

It is only a hypothesis that any of this moved the factor. The fall from 0.68% to 0.50% is small enough to be chance (p = 0.24), and if it is real,
our numbers can't tell us what caused it. The one thing they rule out is costs, because both averages are measured before them.

## What Lean proves

In the paper's model the bet lives off borrowing limits. If the low beta is above zero and below the high one, it never loses on average before costs,
and it pays if, and only if, a limit keeps some investor from a better portfolio. [`BettingAgainstBeta.lean`](BettingAgainstBeta.lean) derives this
from the investors' choices, for one period (Propositions 1 and 2). Each investor holds the portfolio with the best expected gain, less a penalty for
risk, that their own limit allows, and together they hold all shares. Returns then rise with beta, but more slowly than in the CAPM exactly when such
a limit binds. The gain also has a payer. Alphas add up to zero in dollars, and if betas differ, they are negative for investors who are limited more
than average and positive for those who are limited less.

Real markets break two of the assumptions: that all investors have the same, correct beliefs, and that they can lend and borrow at one and the same
interest rate. A taste for lottery tickets could also produce the same pattern without any borrowing limit.

[`BettingAgainstBetaOutcome.lean`](BettingAgainstBetaOutcome.lean) adds costs for a small trader. Dollar for dollar, low-beta stocks should earn less
than high-beta ones, so the bet must buy more than it sells. Its gain then grows with the difference between dollars bought and sold, but its cost
grows with their sum. With the paper's 1.40 and 0.70 dollars, the bet pays only if the borrowing limits add more to returns than the interest gap plus
three times the cost per dollar held. After this interest, the gain since 2012 just covers a cost of 0.22% a month per dollar held. The measured cost
lies on both sides of that: 0.12% in 2008 to 2017 (0.26% divided by 2.10 dollars) and 0.29% in 1968 to 2017. Even at the lower cost, the gain that is
left should stand out from luck only after 40 years.

## Deviations and limits

- Known before the design: the main result. An AI agent that surveyed data sources had computed the later average, 0.50% a month, and the author of
  the design read it, so this test is not blind. The later values of our other effects were not known, but the averages of Novy-Marx and Velikov
  include 2012 to 2017.
- The authors work for the firm that publishes the factor and rewrites its history. Novy-Marx and Velikov rebuilt it from single stocks up to 2017 and
  got a correlation of 98.5% with the file of the paper. Free data do not allow this: our versions have correlations of only 0.43 (value-weighted) and
  0.52 (equal-weighted) with it.
- French's betas are renewed only once a year, and our value-weighted version has a market beta of 0.14. Some of its gain may simply be the rise of
  the market.
- The update begins in December 1930 instead of April 1929, and the TED spread in 1986 instead of 1984. The TED spread itself ended in January 2022.
  We did not test bonds, credit and futures.
