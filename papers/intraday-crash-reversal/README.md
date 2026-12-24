# Does it pay to buy a price that has just crashed?

Zawadowski, Andor and Kertész (2006), [Short-term market reaction after extreme price changes of liquid
stocks](https://doi.org/10.1080/14697680600699894), *Quantitative Finance* 6(4), 283–295. We read the
[open working paper](https://arxiv.org/abs/cond-mat/0406696) of June 2004; tables and pages below are those of that version. We found no code by
the authors.

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, days used to write the code |
| --- | ---: | ---: |
|  | 2000-01 to 2002-12 | 2020-03 to 2020-12 |
| **Rise in the hour after a fall of more than 4%**, % | 1.93 (5.2)\* | 0.50 (2.1) |
| … the same after trading costs |  | 0.26 (1.1) |
| Fall in the hour after a rise of more than 4%, % | 1.49 (6.3)\* | 0.093 (0.6) |
| Bought in the first five minutes after the fall, sold an hour later, % | 1.27 (3.8)\* | 0.44 (2.0) |
| … the same after trading costs |  | 0.19 (0.9) |
| Rise per percent of the fall, % per % | 0.25 (5.9)\* | 0.23 (1.7) |
| Rise beyond that of Bitcoin (paper: beyond the market), % | 2.15 (5.9)\* | 0.61 (2.8)\* |
| The same buyer in every contract of a wave, not only in the first, % |  | 1.17 (5.5)\* |
| … the same after trading costs |  | 0.91 (4.3)\* |

\* the 95% interval excludes “no effect”.

![Rise in the hour after a fall of more than 4% over time](results/effect.svg)

Data: 10298 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## The claim

Sometimes a price falls by several percent within an hour. The authors collect such crashes in liquid US stocks from 2000 to 2002: falls of more
than 4% that are also more than eight times the usual move at that time of the day. In the next hour the price came back by 1.0% on the NYSE and by 1.9% on Nasdaq
(Tables 1 and 2), and after that nothing more happened. Rises were followed by a fall of similar size. The rebound grows with the crash. Whoever bought at the
asking price and sold at the bid an hour later kept 1.6% on Nasdaq (Table 8), and still 1.3% if he came two minutes late. On the NYSE the spread, the difference between the
two prices, widened to six times its usual size and took most of the gain.

## Reproduction

The minute prices of the paper are sold by the NYSE, so its numbers cannot be recomputed. We apply its rule to another market, all futures on coins that Binance has
listed against USDT since 2020, delisted ones included, in candles of five minutes. A contract counts as liquid if it was traded in nine of ten candles and for 10 million
dollars a day over the 60 days before. As in the paper only the first crash of a contract and day counts, and events of all contracts are at least an hour apart;
a day is one observation, since crashes come in groups. 2020 served to write the code, the test begins in 2021. When several contracts
crash at the same moment, the most traded one counts; the paper does not say how it chose.

In 2020 the direction was the same and the size smaller: 0.50% in the hour after 160 crashes (t = 2.1), and 0.093% after rises, which is nothing. Both intervals include
zero. Larger crashes came back by 0.23% more per percent of the fall, close to the 0.25 of Nasdaq, but with t = 1.7 this may be chance.

Crashes come in waves, and the rule keeps the first contract of a wave. The contracts that follow it down within the hour recovered much more:

<!-- table together -->
| Events that count | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| an hour apart, as in the paper | 160 | 101 | 6.46 | 0.50 | 0.44 | 0.19 | 0.91 |
| all | 698 | 102 | 7.18 | 1.24 | 1.17 | 0.91 | 4.27 |
<!-- /table -->

The second row is a hint and not a result: many of its events are one and the same crash, and it was found by looking at 2020. We made it an effect of its own before any
later day was opened, so that the days since 2021 can confirm or refute it. The verdicts above keep the rule of the paper.

## After the sample

TODO after opening

## Can it be traded?

TODO after opening

## Who pays

**In the authors' view.** They only guess, and offer two readings (p. 12). Either traders who follow the chart "simply overreact", and lose when the
error is corrected; or nobody can tell whether the sellers knew something, and a part of the fall is taken back once it is clear that some did not.

**In the data, why they accept it, what changed.** TODO after opening

## What Lean proves

[`IntradayCrash.lean`](IntradayCrash.lean) says what the slope of the rebound measures. If a move is news, which stays, plus pressure, which passes, and the two are not
correlated, the slope is the share of pressure in the variance of the moves: 0.25 would mean that a quarter of it is pressure. The second theorem is about the
other side. Buyers who dislike risk take over what others must sell exactly when the price is expected to come back by their cost plus a reward, and this
reward grows with the amount sold and with the variance, both highest in a crash, and shrinks with the number of buyers. The third is about the events. If a fixed part of
every fall is expected to come back, then the average rebound of any filter is that part of its average fall, which is why the paper finds its nine filters on a line (Figure 2),
and a filter pays when its average fall is larger than the cost divided by the part. Nothing here shows that a real crash is news plus pressure, or that the part
is the same for small and large falls. The first theorem speaks of all moves: among moves picked for their size news and pressure are related, and only the assumption of
the third theorem carries the slope over to them.

## Deviations and limits

- **Another market**, open day and night, so the paper's rules about the opening and the last hour do not apply. We compare with Nasdaq, which like Binance has
  no specialist.
- **Five minutes instead of one.** Minute 0 is the end of the first five-minute candle that completes the crash, up to five minutes later than in the paper. The late
  buyer pays the average price of the next five minutes instead of the asking price after two.
- **The slope** is a regression over single crashes. The paper fits a line through the averages of its nine filters, because it could not measure single falls exactly.
- **No bid and ask.** We charge every trade the fee of the day and half of a spread that is six times as wide as usual, as the paper saw on the NYSE. The usual spread is taken as
  one price step and one basis point. In a real crash the book may be thinner than that. Funding
  that falls due within the hour is paid or received.
- **Bitcoin instead of an index**, and without a beta: we subtract its whole return and leave out the crashes of Bitcoin itself.
- **"Usual move"** is the average absolute move over an hour at that time of the day; the paper does not say whether it uses this or a standard deviation.
- **No limit on the price step.** The paper leaves out stocks below 10 dollars, whose price steps are coarse; we keep such contracts and charge them their step.
- **Known when the design was written:** the rebound in coins after forced sales is often described, also in trade magazines. The author, an AI model, knows from its
  training that coins crashed several times after 2020. Studies of this library on [Bitcoin](../bitcoin-momentum) and on [order books](../order-flow-imbalance) had been opened;
  they do not look at crashes. Nothing after 2020 had been computed for this rule.
- **Changed by the second reader, before any later data were opened:** funding was added to the costs; Bitcoin's own crashes no longer count against Bitcoin; a price from before
  a pause of the exchange no longer makes a crash; a contract that ends right after its crash is sold at its last price instead of being lost.
