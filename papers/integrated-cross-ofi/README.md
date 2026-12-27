# Does the order flow of other assets help predict the next minute?

Cont, Cucuringu and Zhang (2023), [Cross-impact of order flow imbalance in equity markets](https://doi.org/10.1080/14697688.2023.2236159),
*Quantitative Finance* 23(10), 1373–1393; [draft](https://arxiv.org/abs/2112.13213) of December 2021. We read the journal version, open in the [Oxford
archive](https://ora.ox.ac.uk/objects/uuid:c9693e75-bd08-458d-b6ea-90e8a25651e2), and found no code by the authors.

> **Summary.** This paper finds that the order flow of other stocks improves a forecast of the next minute by 27 points of R². Run the same comparison
> on random numbers and the gain is 36 to 38, because the two models that it compares are estimated by different methods. With one method for both,
> the flow of other contracts makes the forecast worse, by 4.1 points in eight crypto futures. That doesn't prove that the authors' models know
> nothing, but it means that this comparison can't tell us. Their other finding does appear in our data: within the same minute, the flow at ten price
> levels explains 61.3% of the variance of the price move, the best level alone 43.3%. There is nothing to trade in any case. After a strong forecast
> the price does not go its way (−0.07 basis points), and a round trip costs 22, which a trader who follows the forecast pays to the makers and the
> exchange.

In the table below, *reversed* means that with one method for both models the flow of other contracts makes the forecast worse. It does not mean that
this flow points the wrong way, because random numbers in its place already cost 2.4 of the 4.05 points. *Not testable* means that the paper's order
books have to be bought, so we could not compute its own numbers again.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **reversed** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2017-01 to 2019-12 | 2023-06 to 2026-12 |
| **Gain of a next-minute forecast from others' flow, LASSO for both models**, points of R² | 27.0 | −4.05 (−4.5)\* |
| The same as published: LASSO with all assets, least squares with own flow, points of R² | 27.0 | 67.2 (8.5)\* |
| What ten levels of the book explain of the same minute beyond the best level, points of R² | 19.2 | 18.0 (13.9)\* |
| Loss of the quotes hit by a strong forecast, one minute later, net of the half-spread, basis points |  | −1.24 (−6.2)\* |
| Profit of an order at the market 0.1 second after a strong forecast, held for a minute, basis points per round trip |  | −0.072 (−0.7) |
| … the same after trading costs |  | −22.0 (−11.9)\* |
| Change of the share of the same minute that ten levels explain, % per year |  | −3.93 (−2.1) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is −15% of the published one (95% interval −23% to −7%). It comes from another market or period, so a difference need not be decay.

![Gain of a next-minute forecast from others' flow, LASSO for both models over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`72256b7`](https://github.com/SamoraDC/AlphaOnTrial/blob/72256b73ce/papers/integrated-cross-ofi/study.toml) before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

*Order flow imbalance* (OFI) adds up what joins and leaves the best queues of an order book, with more waiting buyers or fewer waiting sellers counted
as plus. The authors measure it at ten price levels of about 100 US stocks, from 2017 to 2019.

First they explain the same minute. One weighted average of the ten levels, the *integrated* OFI, explains 83.83% of the variance of the return of
that minute out of sample, the best level alone 64.64% (Table 5, p. 1381). Other stocks add a little to the best level and nothing to the ten levels.

Then they predict the next minute, and here the flow of other stocks helps. Every R² is negative, so a forecast of zero would do better. But with the
flow of all stocks it is less negative, −0.10 against −0.37 with a stock's own flow only (Table 8, p. 1384). The authors warn that a negative R² does
not make a forecast worthless, and they add a test with a portfolio. With the flow of all stocks it earns 0.43 a year instead of 0.21, before costs
(Table 11, p. 1386). The advantage is gone after some minutes (Figure 10).

## Reproduction

Both findings appear in our data. The second one also appears in random numbers.

We use eight crypto futures of Bybit. This section is about the ten development days, January to June 2023, and the two columns called noise run the
same regressions on random numbers.

<!-- table comparison -->
| R² out of sample % | Paper | Development | Later | Noise, 8 assets | Noise, 100 assets |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same minute: own flow, best price | 64.6 | 58.3 | 43.3 |  |  |
| … best price, all contracts | 66.0 | 60.6 | 54.6 |  |  |
| … own flow, ten levels | 83.8 | 71.5 | 61.3 |  |  |
| … ten levels, all contracts | 83.6 | 74.3 | 68.0 |  |  |
| Next minute: own flow, least squares | −37.0 | −75.4 | −84.6 | −50.4 | −50.1 |
| … all contracts, LASSO | −10.0 | −14.8 | −17.4 | −12.8 | −14.2 |
| … own flow, LASSO |  | −11.6 | −13.3 | −10.5 | −10.7 |
| … own flow, the others' from 12 hours away, LASSO |  | −13.1 | −14.3 | −12.8 | −14.2 |
<!-- /table -->

For the same minute, ten levels explained 71.5% of the variance and the best level 58.3%. For the next minute, the flow of the other contracts
improved the forecast by 61 points, against 27 in the paper.

The trouble with that gain is how it is measured. The paper estimates the model with a stock's own flow by least squares and the model with all stocks
by LASSO, a regression that shrinks slopes and drops weak predictors (p. 1384). With seven predictors and only 30 minutes of data, least squares gives
forecasts that are far too large. When we used LASSO for both models the gain was gone, and the other contracts took away 3.2 points.

So was it the flow or the method? We ran the same comparison on random numbers, where there is no flow to learn from, and the gain was still there.
For 100 assets least squares scores −50% and LASSO −14%. In this test each predictor adds up the flow of the last minutes, from one minute to 30. If
each is instead the flow of one single past minute, the scores are −39% and −11%, close to the published −37% and −10%.

There is a formula for this, too. Take *p* useless predictors (normally distributed and unrelated from minute to minute), a constant and *n* minutes.
The squared error is that of a zero forecast times (1 + 1/*n*)·(1 + *p*/(*n* − *p* − 2)), where the fraction measures how far new predictors lie from
old ones (as in the proof of Theorem 2 of [Rosset and Tibshirani](https://arxiv.org/abs/1704.08160)). For 30 minutes and seven predictors this gives
an R² of −37.8%. The paper prints −37%, so its benchmark scores about what a model without any information scores. Its Table 8 points the same way:
least squares gets −0.37, −0.36 and −0.36 with the best level, ten levels and past returns, and LASSO gets −0.10 all three times. The score follows
the method and not the predictors.

None of this proves that the authors' models know nothing. If their predictors add up the flow over several minutes, as equations (1) and (12)
suggest, random numbers score −50%, and the published −37% leaves room for real information. But a comparison of two different methods can't show it.

## After the sample

On 85 later days, June 2023 to December 2026, we find the first result again, but not the second.

<!-- table differences: Points of R², Development, Later, Later t, Later days above zero % -->
| Points of R² | Development | Later | Later t | Later days above zero % |
| --- | ---: | ---: | ---: | ---: |
| Others added, as published | 60.7 | 67.2 | 8.50 | 100 |
| Others added, both by LASSO | −3.17 | −4.05 | −4.47 | 4.71 |
| … with ten levels | −2.81 | −3.19 | −7.98 | 9.41 |
| … against the others' flow from 12 hours away | −1.64 | −3.09 | −1.35 | 35.3 |
| … both by LASSO on four earlier days | −0.055 | 0.060 | 1.42 | 61.2 |
| LASSO instead of least squares, own flow | 63.8 | 71.2 | 8.25 | 100 |
| Same minute: ten levels against the best price | 13.2 | 18.0 | 13.9 | 98.8 |
| … others added to the best price | 2.29 | 11.2 | 9.71 | 98.8 |
| … others added to ten levels | 2.74 | 6.71 | 10.8 | 96.5 |
<!-- /table -->

Within the same minute, ten levels add 18.0 points to the best level, close to the paper's 19.2. But here other contracts still add 6.7 points to the
ten levels (t = 10.8), most of it in Bitcoin (from 44.6% to 58.4%) and Ether (from 36.8% to 58.8%). Their price steps are so small, 0.016 and 0.042
basis points, that ten levels cover only a very small part of the book. In ENJ, with steps of 5.3, the others add nothing. This fits the authors' own
explanation, in which other assets stand in for the part of a stock's own flow that isn't seen. It also fits their Table 6 (p. 1381): in the quarter
of stocks with the smallest steps, other stocks add something even to ten levels, 72.01% instead of 68.14%. Still, Dogecoin and Ethereum Classic gain
too ([by contract](results/contracts.csv)), so the price step doesn't explain everything.

For the next minute, the comparison of the paper would credit the other contracts with 67.2 points, but it also credits random numbers with 36 to 38
([table](results/noise.csv)). With LASSO for both models the other contracts take away 4.05 points (1.9 to 6.2). They do so on average in every
[half-year](results/calendar.csv) and in seven of the eight contracts. The exception, XRP, gains on average, but on only 27% of the days.

Part of this loss may just be the price of more predictors, which cost something even if they are useless. Random numbers for eight assets lose 2.4
points (−10.5% to −12.8%). Whether the true flow is even worse than a useless predictor is open. The others' flow taken from twelve hours away costs
1.0 point, and the true flow does 3.1 points worse than that, but with t = −1.4. One day, the crash of 17 August 2023, makes this estimate so
uncertain. In a later check, which is not in the results, we left out that day. The gap is then smaller but clear, and the forecasts with the true
flow are larger, not worse in direction.

Could we have missed a gain? Not one of 27 points or half of it. But a small one could hide behind the cost of learning from only 30 minutes, so we
also trained the models on four earlier days, 15 to 60 days old. Their R² is then close to zero (−0.19% with the own flow, −0.13% with all contracts),
and the others add 0.06 points (t = 1.4). The gain is therefore at most a small fraction of a point. The same test on the paper's stocks could still
overturn this.

The draft was public before our first day, so we can't compare the time before and after publication. The share that ten levels explain falls by 3.9%
a year, but the interval (−8.3% to 0.4%) also allows for no fall. In the forecast there is no fall to explain, because with one method for both models
even our first days showed no gain.

## Can it be traded?

There is no move to catch. After each forecast in the strongest tenth we trade 10,000 dollars, 0.1 second later, and hold the position for a minute.
On 81 later days such a round trip made −0.07 basis points at mid-prices (t = −0.7). Walking through the book costs 10.8, and after regular
[fees](../../catalogue/fees.csv) the result is −22.0, or −14.9 with the best public fee ([table](results/delay.csv)). Even in Bitcoin the trade loses
11.3, nearly all of it fees.

The portfolio of the paper is better evidence than its R², because random numbers earn nothing on average before costs. Each minute it spreads its
capital over the contracts whose forecast exceeds the spread, and in the paper it earned 0.17% a day before costs (0.43 a year over 252 days). We
can't test it on stocks. On our contracts it lost 0.26% a day at mid-prices (t = −0.8). It also trades 1,630 times its capital a day, all contracts
together, which is more than the whole capital every minute, and after spreads and fees 98.5% of the capital is lost in one day
([table](results/strategy.csv)).

An hour after a forecast the price had moved 4.6 basis points against it (t = −3.7). We wouldn't read much into that, because it is only one of
[twelve horizons](results/horizon.csv) and we had no hypothesis about it.

## Who pays

The trader who acts on the forecast. The 22 basis points that a round trip costs them go to the makers in the book and to the exchange, about half to
each.

The authors name no loser, but they suspect a delay "between when the OFIs of a given stock are formed […] and the actual time when traders notice
this change of flow" (p. 1387). In that case the maker with an old quote would pay: hit by a trader with a strong forecast, the quote should lose more
in a minute than the half-spread that it earned. In our data it is the other way round. If every strong forecast leads to a trade against the best
quote at once, the maker is ahead by 1.24 basis points a minute later (t = −6.2 for a loss), at the mid-price and before the fee. This is half of the
2.20 that a round trip pays for the spread, plus 0.14 because the price moved in the maker's favour.

We can say this only about these forecasts. The average quote does lose when it is hit, [0.62 in ten seconds](../order-flow-imbalance/README.md).
These quotes don't, because the traders who hit them show no sign of knowing anything about the next move.

Traders may follow the forecast all the same, because they see a gain of 27 points and no costs, and only a test with one method for both models, or
with random numbers, shows the mistake. This is a guess, since we don't know who trades like this.

And the slow trader whom the authors suspect? In this market they may react in less than a minute, since news between markets may be used up in
seconds. Books and trades of 14 Bitcoin markets together explained 10% to 37% of the next half second ([Albers and others,
2021](https://arxiv.org/abs/2108.09750), one of them also an author of this paper), and in our contracts a contract's own book predicts [5.1% of the
next second and 1.2% of the next minute](../predictable-horizon/README.md). But that this trader is so fast is a hypothesis. We can't even say that
anything has changed since the paper, because US stocks and coins differ in more than the year.

## What Lean proves

Of two forecasts that know nothing, the smaller one gets the better score. Take a return that is zero on average and two forecasts that are
independent of it. The smaller forecast still has the higher R², by exactly the difference between their mean squares, as a share of the mean square
of the return. This is how LASSO can beat least squares without any information, and [`IntegratedCrossOfi.lean`](IntegratedCrossOfi.lean) proves it
for any distribution.

The same file makes exact how the authors explain the role of other stocks in the same minute (p. 1382). Suppose a price moves only with its own flow,
but we see that flow with an error that is unrelated to the flows. Then the regression gives the other asset a slope, but only if there is such an
error and the two flows have something in common. Without the error the slope is zero. A last theorem says what trading needs: market orders can pay
only if the average square of the part of the move that can be known exceeds the squared cost times the share of minutes traded.

[`IntegratedCrossOfiOutcome.lean`](IntegratedCrossOfiOutcome.lean) works out what a model without any information scores. Take 31 minutes, any seven
predictors that differ, and a constant, and forecast each minute from the other 30 by least squares. If the returns have equal variance and are
unrelated to each other, the average R² is at most −8/23, about −35%. The published −37% is not above this limit, and the published gain is smaller
than that of random numbers. Real returns do not have equal variance, though, and the last minute scores like the average one only if any minute could
have been the last. The lesson that we take from this is to ask first what a model scores on random numbers.

The rest of the file is about money. The forecasts trained on four days know about 0.31 basis points of a minute's usual move of 13.4
([table](results/needed.csv)). (Their R² is −0.13% as an average of days, but slightly above zero when days with large moves count more.) A minute
with a position costs 14.2, which is less than a round trip, because a position kept into the next minute pays only once. So fewer than one minute in
a thousand could be worth a trade, while the rule held a position in 10.8% of all minutes. For that, a forecast would have to know 5.3 basis points of
the move. Another forecast may know more than ours.

## Deviations and limits

- Known before the design: the development days, and [order flow imbalance](../order-flow-imbalance/README.md) on other days.
- Eight contracts replace about 100 stocks, which makes our test of the flow of other assets weaker.
- Our main effect uses one estimator for both models. The published 27 beside it comes from the paper, which uses two. Table 8 prints −0.37 and Table
  11 0.43, which we read as −37% and 43% a year.
- The paper does not fix every detail, so some choices are ours: predictors are divided by their standard deviation in the window, the weights of the
  levels come from the last 30 minutes, and there is one R² per contract and day. The LASSO penalty comes from five folds of consecutive minutes
  (cross-validation, p. 1378), which influences its score on random numbers.
- We did not repeat the portfolios of Table 7 or the models for 2 to 30 minutes ahead (Figure 10).
