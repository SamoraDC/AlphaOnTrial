# Does the order flow of other assets forecast the next minute?

Cont, Cucuringu and Zhang (2023), [Cross-impact of order flow imbalance in equity markets](https://doi.org/10.1080/14697688.2023.2236159),
*Quantitative Finance* 23(10), 1373–1393; [draft](https://arxiv.org/abs/2112.13213) of December 2021. We read the journal version, open in the
[Oxford archive](https://ora.ox.ac.uk/objects/uuid:c9693e75-bd08-458d-b6ea-90e8a25651e2). We found no code by the authors.

> **Summary.** The paper measures the order flow of about 100 US stocks: what enters and leaves the queues of the order book. Its first finding also
> holds in eight crypto contracts: the flow at ten price levels explains 61.3% of the variance of the price move in the same minute, the best level
> alone 43.3%. The second finding, that the flow of other assets helps to forecast the next minute, is not confirmed. A gain larger than the published
> one appears even with random numbers, because the comparison mixes two estimation methods. With one method for both models, the other contracts make
> the forecast worse by 4.1 points. The forecast cannot be traded: when it is strong, the price does not move in its direction (−0.07 basis points,
> hundredths of a percent), and a round trip, buying and selling again, costs 22. The loser is whoever follows the forecast; they pay the owners of
> waiting orders and the exchange.

**What the words mean here.** *Reversed*: with one method for both models, the flow of other contracts makes the forecast of the next minute worse. It
does not mean that this flow points the wrong way: random numbers in its place already cost 2.4 of the 4.05 points. *Not testable*: the paper's order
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

\* the 95% interval excludes “no effect”.

- Size against the published number: −15% (95% interval −23% to −7%). Another market or period is used, so a difference may come from the market and not from time.

![Gain of a next-minute forecast from others' flow, LASSO for both models over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit `72256b7` before the later data were opened on 2026-12-25.
<!-- /results -->

## The claim

*Order flow imbalance* (OFI) adds up what joins and leaves the best queues of an order book. More waiting buyers or fewer waiting sellers count as
plus. The authors measure it at ten price levels of about 100 US stocks, 2017 to 2019.

1. **Same minute.** One weighted average of the ten levels, the *integrated* OFI, explains 83.83% of the variance of the return of that minute, the
   best level alone 64.64% (Table 5, p. 1381). This share of the variance is the R², here out of sample: measured on minutes that the model had not
   seen. Other stocks add a little to the best level and nothing to the ten levels.
2. **Next minute.** Here the flow of other stocks helps. The R² is negative for every model (a forecast of zero would do better), but it is less
   negative with the flow of all stocks: −0.10 against −0.37 with a stock's own flow only (Table 8, p. 1384). The authors warn that a negative R² does
   not make a forecast worthless, and add a test with a portfolio: with the flow of all stocks it earns 0.43 a year instead of 0.21, before costs
   (Table 11, p. 1386). The advantage is gone after some minutes (Figure 10).

## Reproduction

**The published gain appears here too, but it also appears with random numbers.** We use eight crypto futures of Bybit. The numbers in the text are
those of the ten development days, January to June 2023. "Noise" means random numbers.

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

- **The first claim also holds here:** ten levels explained 71.5%, the best level 58.3%.
- **The gain of the second claim appears as well,** 61 points against 27 in the paper, **but it has another cause.** The paper estimates the model
  with the own flow by least squares and the model with all stocks by LASSO, a regression that shrinks slopes and drops weak predictors (p. 1384).
  With seven predictors and only 30 minutes of data, least squares gives forecasts that are far too large. With LASSO for both models, the other
  contracts took away 3.2 points.
- **Random numbers show the paper's gain.** For 100 assets least squares scores −50% and LASSO −14%. Each of these predictors adds up the flow of the
  last minutes, from one minute to 30. If each is instead the flow of one single past minute, the scores are −39% and −11%, close to the published
  −37% and −10%.
- **The benchmark scores about what a model without any information scores.** Take *p* useless predictors (normally distributed and unrelated from
  minute to minute), a constant and *n* minutes. The squared error is that of a zero forecast times (1 + 1/*n*)·(1 + *p*/(*n* − *p* − 2)). The
  fraction measures how far new predictors lie from old ones (as in the proof of Theorem 2 of [Rosset and
  Tibshirani](https://arxiv.org/abs/1704.08160)). For 30 minutes and seven predictors this gives an R² of −37.8%. The paper prints −37%.
- **The score follows the method, not the predictors.** In Table 8 least squares gets −0.37, −0.36 and −0.36 with the best level, ten levels and past
  returns; LASSO gets −0.10 all three times.

This does not prove that the authors' models know nothing. If their predictors add up the flow over several minutes, as equations (1) and (12)
suggest, random numbers score −50%, and the published −37% leaves room for real information. But a comparison of two different methods cannot show it.

## After the sample

**The finding about the same minute also holds here; the forecast of the next minute does not.** We use 85 days, June 2023 to December 2026.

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

**Same minute.** Ten levels add 18.0 points to the best level (t = 13.9; the t-value is the estimate divided by its standard error); the paper has
19.2. But other contracts still add 6.7 points to the ten levels (t = 10.8), most of it in bitcoin (from 44.6% to 58.4%) and ether (36.8% to 58.8%).
Their price steps are so small, 0.016 and 0.042 basis points (bp, hundredths of a percent), that ten levels cover only a very small part of the book.
For ENJ, with steps of 5.3, the others add nothing. This fits the authors' own explanation: other assets stand in for the part of a stock's own flow
that is not seen. It also fits their Table 6 (p. 1381): in the quarter of stocks with the smallest steps, other stocks add something even to ten
levels, 72.01% instead of 68.14%. But Dogecoin and Ethereum Classic gain too ([table](results/contracts.csv)), so the price step does not explain
everything.

**Next minute.** Compared as in the paper, the other contracts "add" 67.2 points, but random numbers already "add" 36 to 38
([table](results/noise.csv)). With LASSO for both models the others take away 4.05 points (95% interval 1.9 to 6.2). They do so on average in every
[half-year](results/calendar.csv) and in seven of eight contracts. The exception, XRP, gains on average, but on only 27% of the days. Two things may
explain this loss:

- *More predictors cost something even if they are useless.* Random numbers for eight assets lose 2.4 points (−10.5% to −12.8%).
- *Is the true flow even worse than a useless predictor?* This is open. The others' flow taken from twelve hours away costs 1.0 point; the true flow
  does 3.1 points worse than that, with t = −1.4. One day, the crash of 17 August 2023, makes this estimate so uncertain. In a later check, which is
  not in the results, we left out that day: the gap is then smaller but clear, and the forecasts with the true flow are larger, not worse in
  direction.

**Could we have missed a gain?** Not one of 27 points or half of it. But a small gain could hide behind the cost of learning from only 30 minutes.
When the models are instead trained on four earlier days, 15 to 60 days old, their R² is close to zero (−0.19% with the own flow, −0.13% with all
contracts), and the others add 0.06 points (t = 1.4). So the gain is at most a small fraction of a point.

**Over time.** The draft was public before our first day, so we cannot compare the time before and after publication. The share that ten levels
explain falls by 3.9% a year, but the interval (−8.3% to 0.4%) also allows for no fall. Four things could end such an effect: luck in the first
sample, traders who learned of it, new costs, or a loser who left. We cannot tell these apart, because even our first days showed no gain. But we show
a fifth cause, the comparison itself.

## Can it be traded?

**No, because there is no move to catch, and the costs come on top.** After each forecast in the strongest tenth we trade 10,000 dollars, 0.1 second
later, and hold the position for a minute. The trade pays for its way through the book and a regular client's fee, both twice.

On 81 later days a round trip gained −0.07 bp at mid-prices, halfway between best bid and best ask (t = −0.7). The way through the book costs 10.8 bp.
After [fees](../../catalogue/fees.csv) the result is −22.0, or −14.9 with the best public fee ([table](results/delay.csv)). Even in bitcoin the loss
is 11.3, nearly all of it fees.

**The paper's portfolio** spreads its capital each minute over the contracts whose forecast exceeds the spread. It earned 0.17% a day in the paper,
before costs; here it lost 0.26% at mid-prices (t = −0.8). It trades 1,630 times its capital a day, all contracts together, which is more than the
whole capital every minute. After spreads and fees 98.5% of the capital is lost in one day ([table](results/strategy.csv)). Still, random numbers earn
nothing on average before costs, so the paper's 0.17% (0.43 a year over 252 days) is better evidence than its R². We cannot test it on stocks.

An hour after a forecast the price had moved 4.6 bp against it (t = −3.7). This is only one of [twelve horizons](results/horizon.csv), and we had no
hypothesis about it.

## Who pays

**In the authors' view.** They name no loser but suspect a delay "between when the OFIs of a given stock are formed […] and the actual time when
traders notice this change of flow" (p. 1387). Then the owner of an old quote pays: if a trader with a strong forecast hits such a quote, it should
lose more in a minute than the half-spread that it earned (half the gap between best bid and best ask).

**In the data** it is the other way round. If every strong forecast leads to a trade against the best quote at once, the owner of the quote is ahead
by 1.24 bp a minute later (t = −6.2 for a loss), at the mid-price and before the fee. This is half of the 2.20 that a round trip pays for the spread,
plus 0.14 because the price moved in the owner's favour. The loser is the one who trades on the forecast. They pay the owners of quotes, and about as
much again to the exchange. *Evidence, for these forecasts.* The average quote does lose when it is hit, [0.62 in ten
seconds](../order-flow-imbalance/README.md). These quotes do not, because those who hit them show no sign of knowing anything about the next move.

**Why they accept it.** Somebody who follows the forecast sees a gain of 27 points and no costs. Only a test with one method for both models, or with
random numbers, shows the mistake. We do not know who trades like this. *Hypothesis.*

**What changed.** We cannot say that anything did, because US stocks and coins differ in more than the year.
- *Speed.* News between markets may be used up in seconds. Books and trades of 14 Bitcoin markets together explained 10% to 37% of the next half
  second ([Albers and others, 2021](https://arxiv.org/abs/2108.09750), one of them also an author of this paper). In our contracts a contract's own
  book foresees [5.1% of the next second and 1.2% of the next minute](../predictable-horizon/README.md). *Hypothesis: in this market the slow trader
  of the paper reacts in less than a minute.*
- *Fees.* A market order on Bybit cost 6 bp in March 2023 and 5.5 by August ([list](../../catalogue/fees.csv)). There is no gain before fees either.

## What Lean proves

[`IntegratedCrossOfi.lean`](IntegratedCrossOfi.lean) takes the argument in three steps, for any distribution.

1. **A gain without information.** Take a return that is zero on average and two forecasts that are independent of it. The smaller forecast still has
   the higher R², by exactly the difference between their mean squares, as a share of the mean square of the return.
2. **Cross-impact as a measurement error.** A price moves only with its own flow, but we see that flow with an error. Then the regression gives the
   other asset a slope, but only if there is such an error and the two flows have something in common; without the error the slope is zero. This makes
   the authors' explanation (p. 1382) exact, if the error is unrelated to the flows.
3. **What trading needs.** Market orders can pay only if the average square of the part of the move that can be known exceeds the squared cost times
   the share of minutes traded.

**What went wrong.** [`IntegratedCrossOfiOutcome.lean`](IntegratedCrossOfiOutcome.lean) shows what R² a model without any information gets. Take 31
minutes, any seven predictors that differ, and a constant, and forecast each minute from the other 30 by least squares. If the returns have equal
variance and are unrelated to each other, the average R² is at most −8/23, about −35%. The published −37% is not above this limit, and the published
gain is smaller than that of random numbers. The lesson for a trader: first ask what a model scores on random numbers. Two limits remain: real returns
do not have equal variance, and the last minute scores like the average one only if any minute could have been the last.

The second part is about money. The forecasts trained on four days know about 0.31 bp of a minute's usual move of 13.4 ([table](results/needed.csv)).
Their R² is −0.13% as an average of days, but slightly above zero when days with large moves count more. A minute with a position costs 14.2 bp (less
than a round trip, because a position kept into the next minute pays only once). So fewer than one minute in a thousand could be worth a trade. The
rule held a position in 10.8% of all minutes; for that, a forecast would have to know 5.3 bp of the move. Another forecast may know more than ours.

## Deviations and limits

- **What could overturn this:** the same test on the paper's stocks. Eight contracts replace about 100 stocks, which makes our test of the flow of
  other assets weaker.
- **Our main effect** uses one estimator for both models; the published 27 beside it comes from the paper, which uses two. Table 8 prints −0.37 and
  Table 11 0.43, which we read as −37% and 43% a year.
- **Not fixed in the paper, chosen by us:** predictors divided by their standard deviation in the window; the LASSO penalty from five folds of
  consecutive minutes (cross-validation, p. 1378), which influences its score on random numbers; weights of the levels from the last 30 minutes; one
  R² per contract and day.
- **Not repeated:** portfolios (Table 7) and models for 2 to 30 minutes ahead (Figure 10).
- **Known when the design was written:** the development days, and [order flow imbalance](../order-flow-imbalance/README.md) on other days.
