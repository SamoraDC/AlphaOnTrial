# Does it pay to buy right after a crash?

Zawadowski, Andor and Kertész (2006), [Short-term market reaction after extreme price changes of liquid
stocks](https://doi.org/10.1080/14697680600699894), *Quantitative Finance* 6(4), 283–295. We read the [open working
paper](https://arxiv.org/abs/cond-mat/0406696) of June 2004, and the tables and pages cited below are those of that version, not of the journal. We
found no code by the authors.

> **Summary.** We looked for a rebound after 8,108 crashes in crypto futures and found none. The paper had seen one on Nasdaq from 2000 to 2002, where
> a stock that fell by more than 4% rose by 1.9% on average in the next hour. On Binance, from 2021 to 2026, the price fell on average by another
> 0.13% instead, which is small enough to be chance. A buyer who came in the first five minutes lost 0.38% a trade after costs, most of it in fees and
> spread. One good year had suggested otherwise. In 2020, buying every contract that crashed, where the paper's rule takes only the first of a wave,
> made 0.91% a trade after costs (t = 4.3); in the years after, it lost 0.18%. The price did rise in the most traded contracts, but the 0.27% left
> there after costs may be luck as well.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **absent** | **no** |

| Estimate (t) | Published | Ours, days used to write the code | Ours, all other days |
| --- | ---: | ---: | ---: |
|  | 2000-01 to 2002-12 | 2020-03 to 2020-12 | 2021-01 to 2026-11 |
| **Rise in the hour after a fall of more than 4%**, % | 1.93 (5.2)\* | 0.50 (2.1) | −0.13 (−1.7) |
| … the same after trading costs |  | 0.26 (1.1) | −0.44 (−5.5)\* |
| Fall in the hour after a rise of more than 4%, % | 1.49 (6.3)\* | 0.093 (0.6) | 0.14 (3.3)\* |
| Bought in the first five minutes after the fall, sold an hour later, % | 1.27 (3.8)\* | 0.44 (2.0) | −0.070 (−1.0) |
| … the same after trading costs |  | 0.19 (0.9) | −0.38 (−5.1)\* |
| Rise per percent of the fall, % per % | 0.25 (5.9)\* | 0.23 (1.7) | −0.095 (−1.8) |
| Rise beyond that of Bitcoin (paper: beyond the market), % | 2.15 (5.9)\* | 0.61 (2.8)\* | −0.14 (−2.0) |
| The same buyer in every contract of a wave, not only in the first, % |  | 1.17 (5.5)\* | 0.14 (1.7) |
| … the same after trading costs |  | 0.91 (4.3)\* | −0.18 (−2.1)\* |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is −7% of the published one (95% interval −15% to 1%). It comes from another market or period, so a difference need not be decay.

![Rise in the hour after a fall of more than 4% over time](results/effect.svg)

Data: 45,576 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`72256b7`](https://github.com/SamoraDC/AlphaOnTrial/blob/72256b73ce/papers/intraday-crash-reversal/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

The authors collect crashes of liquid US stocks from 2000 to 2002. A crash is a fall of more than 4% within an hour that is also more than eight times
as large as the usual move at that time of the day. In the next hour the price came back by 1.0% on the NYSE and by 1.9% on Nasdaq (Tables 1 and 2),
and after that nothing clear happened. The rebound grows with the size of the crash. After rises of the same size the price fell back by less, 0.56%
on the NYSE and 1.49% on Nasdaq.

They also count what a trader would keep. Buying at the ask and selling at the bid an hour later left 1.6% on Nasdaq (Table 8), and still 1.3% for a
buyer who came two minutes late. On the NYSE the spread widened to six times its usual size and took most of the gain.

## Reproduction

The paper uses minute prices that the NYSE sells, so we can't recompute its numbers. We took its rule to another market instead: all futures on coins
that Binance has listed against USDT, a digital dollar, since 2020, delisted ones included. Our data are five-minute candles. A contract counts as
liquid if, over the 60 days before, it was traded in nine of ten candles and for 10 million dollars a day. As in the paper, only the first crash of
each contract on a day counts, and events are at least an hour apart, whatever the contract. When several contracts crash at the same moment, we count
only the most traded one, which is our own rule. Crashes come in groups, so each day is one observation. We used 2020 to write the code, and the test
begins in 2021.

In 2020 the direction was the paper's and the size smaller. In the hour after 160 crashes the price rose by 0.50%, and after rises it fell by 0.093%,
which is practically nothing. Both 95% intervals include zero. That may look odd for the first number, with its t of 2.1, but the year is short and
its days may depend on each other, so our test asks for more than the usual 2. Larger crashes came back more, by 0.23% per percent of the fall. This
is close to the 0.25 of Nasdaq, but with t = 1.7 it may be chance.

One version looked much better. Crashes come in waves, and the paper's rule keeps only the first contract of a wave. A trader who bought all of them
would have earned 0.91% after costs in 2020 (t = 4.3), against 0.19% with the paper's rule. We picked this version because it looked good in 2020, so
2020 can't confirm it. We added it to the design as a separate effect before any later day was opened.

## After the sample

There was no rebound to buy. In 8,108 crashes on 1,807 days, from 2021 to November 2026, the price fell on average by another 0.13% in the next hour.
That may be chance (t = −1.7, interval −0.28% to 0.02%), but a rebound of 1.93%, or even a tenth of it, does not fit these data. Larger crashes did
not rebound more (−0.095% per percent, t = −1.8). The average is below zero for each of the paper's nine filters
([`filters.csv`](results/filters.csv)), and also when Bitcoin's move is subtracted. After rises the price did fall back, by 0.14% (t = 3.3). That is
clearly there, but it is a tenth of the published size and less than the costs below.

The version that had looked so good in 2020 lost money too. Buying every crash had earned 0.91% after costs. Since then it has lost 0.18% (t = −2.1),
and even its gain before costs, 0.14%, isn't clearly above zero:

<!-- table together -->
| Events that count | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| an hour apart, as in the paper | 8,108 | 1,807 | 8.02 | −0.13 | −0.070 | −0.38 | −5.14 |
| all | 30,948 | 1,808 | 7.71 | 0.13 | 0.14 | −0.18 | −2.09 |
<!-- /table -->

How can a t of 4.3 say so little about the years that follow? It only measures how much luck there can be in the days of one year. It can't tell us
whether the next year will be similar, and it doesn't take into account that we picked this version because of its result. Year by year, with the rule
of the paper:

<!-- table years -->
| Year | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | 428 | 202 | 8.19 | 0.60 | 0.44 | 0.26 | 1.04 |
| 2022 | 623 | 249 | 6.58 | −0.34 | −0.32 | −0.64 | −3.85 |
| 2023 | 1,167 | 328 | 5.47 | −0.051 | 0.095 | −0.26 | −2.08 |
| 2024 | 1,320 | 336 | 6.53 | −0.17 | −0.16 | −0.48 | −3.10 |
| 2025 | 2,010 | 358 | 8.80 | −0.29 | −0.18 | −0.53 | −3.18 |
| 2026 | 2,560 | 334 | 9.66 | −0.28 | −0.14 | −0.42 | −2.28 |
<!-- /table -->

In 2021 the price still rose, but we can't show a profit after costs (t = 1.0). Since 2022 the average of the next hour has been below zero in every
year. If there ever was something to earn, it was gone by then.

Our test differs from the paper in both the period and the market, so we can't say which of the two took the rebound away. Within coins we can at
least compare the later years with 2020. Luck in that first year is probably a part of the difference, above all for the version that we picked
because 2020 was good, but one year can't tell how large a part. Costs are not the reason, since the rebound is missing even before costs. Buyers may
have learned of the effect, which candles can't show us, and we did not study changes in the rules of the exchange.

The crashes themselves may also have changed. The archive has files of 86 contracts for January 2021 and of 906 for November 2026, some of them no
longer traded ([list](../../catalogue/futures.csv)), and the crashes we count grew from 428 in 2021 to 2,560 in 2026. A small coin that falls by 8%
within an hour may do so for a lasting reason, while the paper took the most liquid stocks. This hypothesis is only half supported. The most traded
contracts did best, but the middle group did no better than the group with the least trading.

## Can it be traded?

No. The buyer who comes in the first five minutes lost 0.070% before costs, paid about 0.31% for the two trades, and ended up 0.38% down (t = −5.1).
The 0.070% may be chance (t = −1.0, interval −0.21% to 0.07%). So the trade already fails before costs, because the rebound is missing. Of the 0.31%,
fees are 0.08% until May 2023 and 0.10% since then ([fee table](../../catalogue/fees.csv)). Almost all the rest is the spread, which we assume to be
six times as wide as usual. Without this assumption the answer is still no, but only narrowly, because the fees alone are larger than the gain at the
upper end of the interval. Selling after the crash doesn't pay either, since the 0.070% is less than the fees.

The contracts are not all alike, though. Grouped by how much they are traded:

<!-- table liquidity -->
| Traded a day, dollars | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 to 50 million | 5,334 | 1,511 | 7.83 | −0.18 | −0.070 | −0.41 | −5.29 |
| 50 to 250 million | 2,178 | 1,223 | 8.58 | −0.26 | −0.29 | −0.56 | −4.20 |
| above 250 million | 596 | 468 | 7.63 | 0.49 | 0.45 | 0.27 | 1.17 |
<!-- /table -->

Only above 250 million dollars a day did the price rise, by 0.49%, and the buyer of the first five minutes kept 0.27% there after costs. With t = 1.2
this may be chance, and it is the best of the three groups we looked at.

## Who pays

The buyer who comes at once pays, and what they surely pay are the costs, to the exchange and to the makers who quote the prices. That they also lost
to the sellers is not shown, because the 0.070% may be chance. In the hour that ended with the crash, takers who bought made 46.6% of the traded value
instead of the usual 49.7%, so more was sold in a hurry than bought. In the hour after the crash their share was back at 49.8%
([`takers.csv`](results/takers.csv)), but the price was not back. So on average the sellers did not sell too cheaply, and the buyers got no reward for
their risk within the hour.

We don't know who these buyers are, and we can only guess why they buy. In 2020 it seemed to pay, and that is easy to remember. Others may not choose
the moment at all: they have a limit order waiting in the book, and the crash fills it.

The authors guess as well, and offer two explanations of the rebound (p. 12). Either traders who follow the chart "simply overreact", and lose when
the error is corrected. Or nobody can tell at first whether the sellers knew something, and a part of the fall is reversed once it is clear that some
of them did not.

## What Lean proves

Buying a crash pays on average if, and only if, the part of the fall that comes back is larger than the cost divided by the fall
([`IntradayCrashOutcome.lean`](IntradayCrashOutcome.lean)). With our fall of 8.0% and costs of 0.31%, about a twenty-fifth would have been enough.
(This is approximate, because costs are averaged over days and falls over crashes.) The paper had found a quarter on Nasdaq. We measured slightly less
than nothing.

A better choice among the crashes would pay exactly when the buyer can recognise, at the moment of the purchase, crashes whose expected rise exceeds
the expected cost. Our only candidate is the group of the most traded contracts, where 5.9% of the fall came back and 2.4% was needed, but with t =
1.2 this may be chance. If the same part of every fall is expected to come back, and that part is not above zero, no choice among the falls helps. We
have not shown that this is the case: our average has an error, and the part may differ between contracts.

[`IntradayCrash.lean`](IntradayCrash.lean) is about where a rebound would come from. Suppose that a move is news, whose effect stays, plus pressure,
whose effect passes, and that the two are not correlated. Then the slope of the rebound (the rise per percent of the fall) is the share of pressure in
the variance of the moves, and 0.25 would mean that a quarter of the variance is pressure. Buyers who dislike risk, with equal costs and the same view
of the risk, together take over what others must sell exactly when the price is expected to come back by their cost plus a reward. This reward grows
with the amount sold and with the variance, both highest in a crash, and shrinks with every further buyer.

The last theorem is about filters. If the same part of every fall is expected to come back, the average rebound of any filter that uses only what is
known at minute 0 is that part of its average fall, and the filter pays if its average fall exceeds its average cost divided by that part. This would
explain why the paper's nine filters lie close to a line (Figure 2). Nothing here shows that a real crash is news plus pressure, however. Among moves
that are picked for their size, news and pressure are related, so the slope can be used for them only under the assumption of this last theorem.

## Deviations and limits

- Known before the design: the author of this study, an AI model, knew from its training that many texts describe rebounds in coins after forced
  sales, and that coins crashed several times after 2020. The later data of our studies of [Bitcoin](../bitcoin-momentum) and [order
  books](../order-flow-imbalance) had already been opened, but those studies do not look at crashes. Nothing after 2020 had been computed for this
  rule.
- Our data have no bid and ask. We charge every trade the fee valid on that day and half of a spread six times as wide as usual, as the paper saw on
  the NYSE (on Nasdaq it saw no change). The usual spread is taken as one price step and one basis point. In a real crash the book may be thinner.
  Funding is counted when it falls due within the hour.
- We see prices every five minutes, the paper every minute. Minute 0 is the end of the first candle that completes the crash, up to five minutes later
  than in the paper. The late buyer pays the average price of the next five minutes instead of the asking price after two.
- Our market is open day and night, so the paper's rules about opening and closing hours do not apply. We compare with Nasdaq, because it has, like
  Binance, no single specialist who sets the prices.
- The review changed four things before any later data were opened. Funding was added to the costs. Bitcoin's own crashes are no longer compared with
  Bitcoin. A gap between the prices before and after a pause of the exchange no longer counts as a crash. A contract that stops trading right after
  its crash is sold at its last price instead of being dropped from the data.
- In place of an index we subtract the whole return of Bitcoin, without a beta, and we leave out the crashes of Bitcoin itself.
- The slope comes from a regression over single crashes, while the paper fits a line through the averages of its nine filters.
- Our usual move is the average absolute move over an hour at that time of the day, while the paper may use a standard deviation. The paper leaves out
  stocks below 10 dollars, whose smallest price step is large compared with the price. We keep such contracts and charge that step as a cost.
