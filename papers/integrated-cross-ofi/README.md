# Does the order flow of other assets forecast the next minute?

Cont, Cucuringu and Zhang (2023), [Cross-impact of order flow imbalance in equity markets](https://doi.org/10.1080/14697688.2023.2236159),
*Quantitative Finance* 23(10), 1373–1393; [draft](https://arxiv.org/abs/2112.13213) of December 2021. We read the journal version, open in the
[Oxford archive](https://ora.ox.ac.uk/objects/uuid:c9693e75-bd08-458d-b6ea-90e8a25651e2). We found no code by the authors, only exercises by others.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published |
| --- | ---: |
|  | 2017-01 to 2019-12 |
| **Gain of a next-minute forecast from others' flow, LASSO for both models**, points of R² | 27.0 |
| The same as published: LASSO with all assets, least squares with own flow, points of R² | 27.0 |
| What ten levels of the book explain of the same minute beyond the best level, points of R² | 19.2 |
| Loss of the quotes hit by a strong forecast, one minute later, net of the half-spread, basis points |  |
| Profit of an order at the market 0.1 second after a strong forecast, held for a minute, basis points per round trip |  |
| Change of the share of the same minute that ten levels explain, % per year |  |

\* the 95% interval excludes “no effect”.

![Gain of a next-minute forecast from others' flow, LASSO for both models over time](results/effect.svg)

Data: 160 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

*Order flow imbalance* (OFI) adds up what joins and leaves the best queues of an order book: more waiting buyers or fewer waiting sellers count as
plus. The authors measure it at ten price levels of about 100 US stocks from 2017 to 2019 and make two claims.

1. **Same minute.** One weighted average of the ten levels, the *integrated* OFI, explains 83.83% of the variance of the return of that minute, the
   best level alone 64.64% (R² out of sample, Table 5, p. 1381). Other stocks add 1.39 points to the best level and nothing to the ten levels.
2. **Next minute.** Here the flow of other stocks helps. The R² is negative for every model (a forecast of zero would do better), but less so with
   all stocks: −0.10 against −0.37 with the own flow (Table 8, p. 1384). A portfolio of the forecasts earns 0.43 a year instead of 0.21, before
   costs (Table 11, p. 1386), and the advantage is gone after some minutes (Figure 10).

## Reproduction

The paper's order books are sold. We use eight crypto futures of Bybit on ten days of January to June 2023, the development days. "Noise" is
the same regressions on random numbers, for eight assets as here and for 100 as in the paper.

<!-- table comparison -->
| R² out of sample % | Paper | Development | Noise, 8 assets | Noise, 100 assets |
| --- | ---: | ---: | ---: | ---: |
| Same minute: own flow, best price | 64.6 | 58.3 |  |  |
| … best price, all contracts | 66.0 | 60.6 |  |  |
| … own flow, ten levels | 83.8 | 71.5 |  |  |
| … ten levels, all contracts | 83.6 | 74.3 |  |  |
| Next minute: own flow, least squares | −37.0 | −75.4 | −50.4 | −50.1 |
| … all contracts, LASSO | −10.0 | −14.8 | −12.8 | −14.2 |
| … own flow, LASSO |  | −11.6 | −10.5 | −10.7 |
| … own flow, the others' from 12 hours away, LASSO |  | −13.1 | −12.8 | −14.2 |
<!-- /table -->

- **The first claim carries over.** Ten levels explain 71.5%, the best level 58.3%. But other contracts still add 2.7 points to the ten levels, all
  of it in bitcoin and ether, whose price steps are so small that ten levels cover very little.
- **The gain of the second claim appears too, and larger:** 61 points against 27. **But it has another cause.** The paper estimates the own flow by
  least squares but all stocks by LASSO, which shrinks slopes and drops predictors (p. 1384). With seven predictors and 30 minutes, least squares
  forecasts too boldly. With LASSO for both, other contracts take away 3.2 points. They need not point the wrong way: random numbers for eight
  assets lose too, from −10.5% to −12.8%, because more predictors offer more to be wrong about.
- **Random numbers show the paper's gain too.** For 100 assets least squares scores −50% and LASSO −14%; if a span means one minute so long ago,
  not all minutes since, −39% and −11%, nearly the −37% and −10% in print. So its Table 8 does not show that any predictor knows something.
- **Ten days say little.** LASSO on four earlier days gives 0.20% with all contracts and 0.25% with the own flow. The portfolio of equation (18)
  made 0.31% a day at mid-prices, with a t of 0.2.

## After the sample

TODO after opening

## Can it be traded?

After each forecast (all contracts) in the strongest tenth, an order of 10,000 dollars comes 0.1 second later, walks through the book, stays a
minute and pays the fee of a regular client twice.

TODO after opening

## Who pays

**In the authors' view.** They name no loser and take off no costs, "as this is not the focus of our paper" (p. 1386). They suspect a delay "between
when the OFIs of a given stock are formed […] and the actual time when traders notice this change of flow" (p. 1387). Then those pay who leave an
old quote standing: when a strong forecast hits it, it should lose more in a minute than the half-spread it earned.

**In the data. Why they accept it. What changed.** TODO after opening

## What Lean proves

[`IntegratedCrossOfi.lean`](IntegratedCrossOfi.lean) has one theorem for each step of the argument. None shows that its assumptions hold in a market.

1. **A gain without information.** Two forecasts are independent of a return that is zero on average. The smaller one still has the higher R², by
   exactly the difference of their average squares over that of the return. So a better R² below zero shows caution, not knowledge.
2. **Cross-impact as a measurement error.** A price moves only with its own flow, but we see that flow with an error. Then the regression gives the
   other asset a slope: the true impact, times what the two flows share, times the variance of the error, over a positive number. Without the
   error it is zero. This makes the authors' explanation (p. 1382) exact; that the error has no relation to the flows is assumed.
3. **What trading needs.** Orders at the market pay exactly when the average move they catch exceeds the cost of a round trip. For that, the average
   square of what can be known of the move must exceed the squared cost times the share of minutes traded.

## Deviations and limits

- **Another market, fewer assets.** Eight contracts replace about 100 stocks, which weakens the cross part.
- **Our main effect** has one estimator for both models; the 27 beside it is the paper's, with two. Table 8 prints −0.37, which we read as −37%.
- **Open in the paper, chosen by us:** predictors divided by their standard deviation in the window; a penalty from five folds of consecutive
  minutes (cross-validation, p. 1378); weights of the levels from the last 30 minutes; one R² per contract and day.
- **Batches of 0.1 second** hide what happens inside. A decision waits for the first book after the minute is over everywhere.
- **Not repeated:** models for 2 to 30 minutes ahead (Figure 10; `results/horizon.csv` shows how far ours sees), portfolios (Table 7).
- **Known when the design was written:** the development days, and the study of [order flow imbalance](../order-flow-imbalance) on other days.
