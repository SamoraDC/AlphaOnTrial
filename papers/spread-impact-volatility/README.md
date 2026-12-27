# Is the spread just wide enough to pay for the impact of trades?

Wyart, Bouchaud, Kockelkoren, Potters and Vettorazzo (2008), [Relation between bid–ask spread, impact and volatility in order-driven
markets](https://doi.org/10.1080/14697680701344515), *Quantitative Finance* 8(1), 41–57. We read version 3 on
[arXiv](https://arxiv.org/abs/physics/0603084), of March 2007, and not the journal version. We found no code by the authors.

> **Summary.** In theory the spread is just wide enough to pay fast market makers for the price moves that trades cause, and in Paris in 2002 it was.
> At Bybit it is far too narrow. On eight crypto futures, from June 2023 to December 2026, the quoted spread is only 26% of what a market maker needs,
> and the verdict *reversed* means no more than that. The passive side as a whole does better than this sounds, because large orders walk the book and
> pay worse prices, at which the spread comes to 77%. The loss falls on orders at the best price: at the end of the queue ours lose 1.76 basis points
> a fill in our simulation, before any fee. Why do the owners of such orders stay? Fees may explain it, because for a trader who has to trade anyway a
> market order costs more.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **reversed** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  |  | 2023-06 to 2026-12 |
| **Spread against the line on which fast market making earns nothing**, % of the line | 108 | 26.4 (−24.3)\* |
| When the line of an hour is 1% higher, the spread of that hour is higher by, hundredths of 1% |  | 37.1 (4.1)\* |
| Correlation of the hourly spread with volatility per trade, less that with volatility per hour, hundredths |  | −8.05 (−10.1)\* |
| Paper's market maker who turns over with every trade, less one who holds for 100 trades, basis points of the value taken |  | 0.75 (17.2)\* |
| Resting order at the end of the queue after an hour with a wide spread, 10 s after its fill, basis points per fill |  | −1.76 (−16.3)\* |
| … the same after trading costs |  | −14.7 (−16.4)\* |
| Change per year of the spread against its line, % of the average |  | −14.2 (−1.1) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- The distance from "no effect" (100) is −887% of the same distance in the paper (95% interval −973% to −801%). It comes from another market or period, so a difference need not be decay.

![Spread against the line on which fast market making earns nothing over time](results/effect.svg)

Data: 1,569 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`00b3cfc`](https://github.com/SamoraDC/AlphaOnTrial/blob/00b3cfcf18/papers/spread-impact-volatility/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

When a market order buys, the price goes up. The maker on the other side has earned half the spread and now loses that move. If the bargain paid, more
orders would wait and the spread would shrink, until a market maker just survives the impact of trades. The authors turn this into a line:

> spread = 2 R₁ / (1 − C₁)

R₁ is how far the mid-price moves on average from one trade to the next, in the direction of the trade. C₁ is the correlation between the sides of two
trades in a row, and both spread and impact are weighted by the value traded. On this line a fast market maker, who takes a share of every trade,
breaks even, and a slow one loses. Below it, they expect, a market "would not be sustainable in the absence of any incentive to provide liquidity" (p.
14).

Paris in 2002 was close. Across 68 stocks the slope of the spread on the impact was 2.86, where the line has 2.64 (Figure 4). One consequence is that
the spread goes with the volatility *per trade*, at 1.58 times (Figure 10), and not with the volatility per hour.

## Reproduction

The authors' trades aren't public, but Table 2 of the article lists yearly averages for the 68 stocks, and those are enough to rebuild the results.
Only two of our values are more than 1% away from the printed ones.

<!-- table paper -->
| Across stocks or contracts | Paper prints | Its Table 2 gives | Development | Later days |
| --- | ---: | ---: | ---: | ---: |
| Slope of spread on impact, by value traded | 2.86 |  | 2.12 | 1.35 |
| The line 2/(1-C1) | 2.64 | 2.65 | 2.73 | 3.57 |
| Slope of spread on impact, every trade alike |  | 5.18 | 3.17 | 2.31 |
| Impact later over impact at once | 1.75 | 1.82 | 1.87 | 1.95 |
| Variance per trade over squared impact | 10.9 | 11.0 | 5.04 | 4.33 |
| Spread over volatility per trade | 1.58 | 1.58 | 1.37 | 1.09 |
| … its R2 | 0.96 | 0.90 | 0.83 | 0.96 |
| Spread rises, % per 1% of the line |  | 1.01 | 0.77 | 1.18 |
<!-- /table -->

Then we moved to [eight perpetual futures](../../docs/EXCHANGES.md) at Bybit. With only eight points, the two thinnest contracts would decide a slope,
so we use a simpler main number: the spread in percent of its line, worked out for each contract and day and then averaged. In the paper that is 108.

<!-- table law -->
| Spread, % of the line | Development | Later days | t against 100 | Fine steps | Coarse steps | Bitcoin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| As in the paper: quoted spread, weighted by value | 51.2 | 26.4 | −24.3 | 14.5 | 38.3 | 3.84 |
| Correlation of signs weighted by value as well | 45.7 | 25.5 | −26.0 | 14.2 | 36.9 | 3.71 |
| Spread really paid, not the quoted one | 92.6 | 77.1 | −9.01 | 73.0 | 81.2 | 70.6 |
| Only orders that the best price could serve | 94.4 | 468 | 0.94 | 869 | 66.0 | 3,343 |
| Every order alike | 262 | 80.1 | −1.02 | 64.8 | 95.4 | 64.6 |
| Mid-price of the last book, up to 0.1 s old | 110 | 61.5 | −5.51 | 45.3 | 77.8 | 23.1 |
<!-- /table -->

On the ten development days, the ones we designed the study on, the spread came to 51% of its line, and in [Bitcoin](results/development.csv) to just
14%. One big difference from Paris is that large orders walk the book here. In the paper this happens in a few percent of all cases (footnote 11). At
Bybit only 63% of the value came from orders that would have fitted into the best price, and if you take the spread that was really paid, the average
goes up to 93%. The price step plays a part too. Where it is large, the authors expect the spread to stand above the line. Our coarser half does stand
higher, at 77% against 25%, but doesn't get there. (Ignore the fourth row for the later days. By our check the 468 comes from a single day of Bitcoin,
on which the line was almost zero.)

The weak point is our mid-price. Bybit sends a book only every 0.1 second, so we read the mid-price off the trade itself. To see how far off that is,
we took two days of Binance, where every quote is on record. The exact mid-price gives 44% there, and less than 100 in all eight contracts. Our method
gives 38%, and the mid-price of the last book 77%. So our number is probably too low.

## After the sample

Later the quoted spread was at 26% of the line (interval 19% to 34%, 86 days). No contract reaches the line ([they lie between 3% and
49%](results/contracts.csv)), and neither does any [half-year](results/calendar.csv). Chance doesn't explain a distance like that (t = −24, measured
against 100). Nor does our method, which missed by only 6 to 7 points on Binance. (The −887% under the results table is our distance from 100 divided
by the paper's.)

But it depends on which resting orders you look at. At the prices really paid the average is 77% (t = −9.0). That formula takes the next order to be
as expensive as this one, so we also counted the money directly. A maker who takes a share of every fill, at every price, and holds it for one trade
makes 0.09 basis points, which isn't clearly above zero (t = 1.6). Before fees, then, the passive side *as a whole* is nearly in balance, as the
authors say. Paid only the best price, the same maker loses 1.20. And with every order counted alike, large or small, the spread is at 80%, which we
can't tell from the line (t = −1.0).

Speed helps, also as they say. Holding for one trade beats holding for 100 by 0.75 basis points (t = 17). The slow maker loses at both prices, 1.94 at
the best price and 0.52 at the prices really paid ([table](results/speed.csv)).

The rule about volatility survives in one respect only. Compare the contracts with each other, and the spread is still proportional to the volatility
per trade, now at 1.09 times. This explains 96% of the differences, the same as in the paper, though from eight points. Compare the hours of a day,
and the rule breaks down. An hour whose line is 1% higher has a spread that is 0.37% higher (0.59% at the top of the interval). The spread even goes
along with the volatility per *hour* a little better than with the volatility per *trade*, with correlations of 0.54 and 0.46 (t = −10 for the
difference). That is evidence against the paper.

We see no clear trend. The estimate is −14% of the average per year, but anything from −45% to +17% fits. All our days come long after the
publication, so we have no earlier ones to compare them with.

## Can it be traded?

Waiting at the best price loses money before any cost. Ten seconds after the fill, an order from the end of the queue is down 1.76 basis points, and
42% of the orders were filled ([table](results/maker.csv)). Add the [fees](../../catalogue/fees.csv) of a regular client, 2 for the resting order and
5.5 for the market order that closes the position, and the way through the book for 10,000 dollars, and the loss is 14.7. So it loses, and that has
nothing to do with the costs or with too few data.

Picking the hours doesn't help. An order loses 1.76 after an hour with a wide spread and 1.75 after the others. The rule that follows from the paper,
to wait only where the spread was above its line, loses 2.21 at the end of the queue. At the front it makes 0.29, which comes mostly from XRP by our
check and is less than the maker's fee. What we don't have are exact quotes and queue positions, and they could overturn this. A maker who is first in
the queue and gets a rebate, or who cancels in time, may earn money.

Going along with the market orders is no better. If you copy them 0.1 second late and hold for ten seconds, you gain 0.34 at mid-prices and lose 21.5
after costs ([table](results/delay.csv)).

## Who pays

Orders at the best price lose in every contract. By our simulation, the end of the queue costs between 1.04 a fill in Bitcoin and 3.31 in ENJ, and
even the front loses 0.82 on average. Deeper in the book makers are paid better, because large market orders use up the best price and go on to worse
ones. The taker wins the move against the best price, but it is less than their fee. A regular client therefore loses on either side, and the exchange
earns.

The authors found the slow limit orders on the losing side as well. A market order gives up half a spread and wins it back as the price goes on, and
the fast market maker is just paid. "This implies that a significant fraction of limit orders cannot be due to market makers, since limit orders as a
whole are in arrears" (arXiv version, p. 20). Who else is waiting they don't say there, but their introduction (p. 4) speaks of traders who choose
between the two kinds of order. Fees they leave out, as very small compared with the spread (p. 13).

At Bybit the fees may be the answer. A market maker compares waiting with doing nothing, but a trader who has to trade anyway compares it with a
market order. That costs half a spread and a fee of 5.5 instead of 2, and this difference of 3.5 alone is more than the average loss of a fill in any
of our contracts. Without a view of the next move, then, waiting was cheaper even if a market order had cost nothing but its fee. [Our study of
realized spreads](../realized-spread-term/README.md) puts the saving at 20% to 30%, and that counts the orders that were never filled. The sizes are
evidence from simulated orders. That many owners are such traders is a hypothesis.

We know from stocks that fees move the spread. When the exchange of Toronto split its fees differently between makers and takers, quoted spreads fell,
and a market order together with its fee cost the same as before (Malinova and Park [2015](https://doi.org/10.1111/jofi.12230), abstract only).
Bybit's largest makers also get a [rebate](https://www.bybit.com/en/help-center/article/Introduction-to-the-Market-Maker-Incentive-Program) of up to
0.50 basis points in the most traded contracts, which may be enough for the first in the queue.

What separates Bybit from Paris we can't say, because both the market and the years are different. Inside our own years, the gap between the taker's
and the maker's fee fell from 5 basis points in March 2023 to 3.5 by August ([our list](../../catalogue/fees.csv)), too early in our data to see an
effect. In Bitcoin the price step no longer keeps the spread wide. The spread is one step in 96% of the trades and still only 0.056 basis points on
average, while a trade moves the price by 0.39. On the development days it was 0.18 against 0.46.

Within 2026 the spread rose from 21% to 30% of its line. Hidden offers are one suspect. Until [15 December
2026](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) chosen makers could show prices [to people
only](https://www.bybit.com/en/help-center/article/Retail-Price-Improvement-RPI-Order), and not to programs. Orders that met them went from 0% of the
value until 2024 to 4.5% in late 2026, all in ETC and ENJ, and for these orders we take the mid-price from the last book, which gives higher values.
But the spread also rose on average in the other six contracts, so this is hardly the main reason.

## What Lean proves

A spread on the line means that the next price is a fair bet. The authors derive the line for one family of market makers and with approximations.
[`SpreadImpact.lean`](SpreadImpact.lean) needs neither. It takes all rules that deal at the prices of trades and know only the past. None of them
earns on average if, and only if, the best forecast of the next price is always the last one (`nobody_earns_iff`). The spread then sits on the line at
every horizon (`spread_on_the_line`): spread = 2 R<sub>n</sub> / (1 − C<sub>n</sub>), for the next trade as well as for the hundredth, even when the
spread changes from trade to trade. Here R<sub>n</sub> and C<sub>n</sub> compare a trade with the *n*-th one after it. A fee moves the line up by
twice its size. With a constant spread, nearly true in most of our contracts, the fast market maker earns exactly when the spread is wider than two
fees plus 2 R₁ / (1 − C₁), whatever moves the prices (`earns_after_fee_iff`).

All this assumes that you may deal at the price of any trade, and in a real market you can't. You first wait in the queue, or you pay the other side
of the spread, and an order may be filled just when the price runs through it. Only data can show that. Both files contain examples in which the
assumptions hold together.

How can a market sit so far below its line, then? The authors get the line by setting the cost of waiting to zero.
[`SpreadImpactOutcome.lean`](SpreadImpactOutcome.lean) sets it against the cost of a market order instead, for any distribution of prices and fills. A
trader who must trade and has no view of the next move waits exactly when the loss of a fill plus the maker's fee is less than the cost of a market
order with its fee. The chance of a fill doesn't matter (`who_must_trade_waits_iff`). So a gap between the fees can be the incentive that the
quotation asks for, and the paper's market has *two* lines (`two_lines`). Market making ends when the spread falls below the paper's line plus two
maker's fees. Waiting ends only below half of the paper's line less the gap between the fees. In between, the paper's market makers leave and those
who must trade still wait. We haven't proved who sends the market orders then, or that the spread stays there.

At 26% of the line, the fast maker earns nothing without a rebate, while those who must trade keep waiting if the line is not above 14.8 basis points
(`at_a_quarter_of_the_line`). At the average loss per fill that we measured, they wait in all eight contracts. If both fees were equal, a small order
would be better off as a market order in seven of them (`fees_keep_them_waiting`), though a larger one might still wait.

Our data don't show everything that this takes. We assume that the owners must trade and have no view, that the price moves against their fills by the
average move of the paper (for `two_lines`), that a market order costs the same later, that the loss at the end of their wait is the one we saw 10
seconds after the fill, and that losses would stay the same under other fees. In ROSE and ENJ the margin is so small that it may be chance.

## Deviations and limits

- Known before the design: the ten development days. Earlier studies had also shown us that the place in the queue decides what a resting order earns,
  that the best price in thin books holds less than 10,000 dollars, and that ETC and ENJ have hidden offers from 2025 on.
- Our spreads are mostly one price step wide, a case that the authors treat separately (section 3.3). We average over a day where they average over a
  year, and a day with fewer than 1,000 trades gets no line.
- The traded version is ours. A newcomer can't take a share of every trade as the paper's market maker does, so we send a buy and a sell order every
  10.1 seconds and leave each in the book for 10 seconds.
- In the arXiv version, equation 14 has twice the impact that follows from equations 11 and 13. This seems to be a misprint. We use what follows from
  those two, because only that gives the authors' line.
