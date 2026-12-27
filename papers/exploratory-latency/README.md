# How much of a fast backtest is invented by ignoring the delay?

Albers, Cucuringu, Howison and Shestopaloff (2025), [The good, the bad, and latency: exploratory trading on Bybit and Binance](https://doi.org/10.1080/14697688.2025.2515933), *Quantitative Finance* 25(6), 919–947. We read the
whole article in the [open copy of the University of Oxford](https://ora.ox.ac.uk/objects/uuid:cdab1de2-7576-42e2-abae-ab12371eba76), without its online supplement. It names no code, and we found none on the web.

> **Summary.** In April 2023 the authors sent millions of small real orders to Bybit and saw that an order misses the price on the screen almost only
> when it would have won. A backtest that fills everything is therefore too good. We rebuilt their lead-lag rule: buy on Bybit right after Binance has
> gone up, sell after it has gone down. On paper, at the price last seen, it makes 1.43 basis points an order (2.09 in the article), and that paper
> gain kept growing, to 3.22 in late 2026. Meanwhile the share of orders that still got the price they had seen fell from 41% to 4%, and a tenth of a
> second later almost nothing of the gain is left. Traded with orders of 10,000 dollars, the rule has made nothing since the paper's week even before
> fees, and it loses about 11.5 basis points a round trip after them. The bill goes to the slow follower, who is filled mostly when the price isn't
> going their way. When a faster trader wins the race, it goes to whoever left the old quote in the book.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **partly** | **holds** | **no** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 2023-04-14 to 2023-04-21 | 2023-04 to 2023-04 | 2023-05 to 2026-12 | 2023-05 to 2025-06 | 2025-07 to 2026-12 |
| **Lead-lag orders: gain after ten trigger events, at the price last seen**, basis points per order | 2.09 (22.4)\* | 1.43 (4.9)\* | 2.35 (17.4)\* | 2.17 (22.4)\* | 2.90 (18.8)\* |
| Book imbalance orders: the same gain, basis points per order | 1.83 (20.4)\* | 1.48 (11.2)\* | 1.35 (17.4)\* | 1.37 (17.1)\* | 1.15 (4.2)\* |
| Lead-lag: gain of all orders on paper less the gain of those that are filled, basis points per order | 0.63 | 0.82 (8.2)\* | 1.58 (8.1)\* | 1.37 (7.3)\* | 2.54 (20.8)\* |
| Lead-lag as traded: round trip with orders of 10,000 dollars, 0.1 s late, through the book, basis points per round trip | 1.78 (1.8) | 1.25 (2.6)\* | −0.38 (−1.6) | −0.12 (−0.5) | −1.14 (−3.5)\* |
| … the same after trading costs |  | −10.7 (−22.5)\* | −11.5 (−62.6)\* | −11.2 (−68.6)\* | −12.1 (−36.8)\* |
| Eight other contracts: what an order 0.1 s late still catches of the lead of Binance in 2 s, at mid-prices, basis points per round trip |  |  | 0.46 (10.1)\* | 0.39 (8.3)\* | 0.56 (12.4)\* |
| The same, change per year, % of its average |  |  | 16.1 (0.9) | 0.37 (0.0) | 18.5 (0.9) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **164%** of the effect is left (95% interval 111% to 296%). The drop is −0.92 (t = −2.85, p = 0.99).
- The estimate did not fall, and no fall fits the 95% interval either, so there is no half-life.
- Had nothing changed, the effect would have come out above zero with probability 100%. Had half of it gone, that would have shown as a drop with probability 68%. The smallest effect found with a probability of 80% is 0.44.

![Lead-lag orders: gain after ten trigger events, at the price last seen over time](results/effect.svg)

Data: 2,614 public files, addresses and hashes in `results/results.json`. What is made from the data of [Binance Vision](https://data.binance.vision/) keeps its licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The design was public in commit [`371311b`](https://github.com/SamoraDC/AlphaOnTrial/blob/371311b0fa/papers/exploratory-latency/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

It takes milliseconds before an exchange handles an order. To see what they cost, the authors sent 3.1 million market orders of the smallest size to
Bybit in one week of April 2023. Only 1.354% missed the price last seen (p. 927), but almost all of these were winners. That is why a backtest that
fills every order earns too much.

Two strategies on the inverse Bitcoin contract show it (section 7.1). Both decide after a *trigger*, a millisecond in which one of nine Bitcoin
markets traded more than 9,500 dollars, and both alternate between buying and selling. The *lead-lag* rule buys when Binance rose by 1.5 basis points
in half a second and Bybit is 2.5 basis points cheaper than its usual gap to Binance implies. The *book imbalance* rule buys when the best bid holds
400,000 dollars and buying the same amount would cost 3.5 basis points more than the best ask. The gain is the change in the best price until ten
triggers later, 1.48 seconds on average. For lead-lag orders that is 2.086 basis points on paper and 1.455 for the orders that were really filled
(Table 8). Bybit's lowest public fee was 3, so both strategies lose money even on paper (p. 943).

## Reproduction

We take the contract, the week and the hours of the paper and rebuild the orders from public archives, because the real ones are private. The big
difference is the clock. Our order meets the next book that we can see, up to 0.1 second after its trigger, while the authors' orders needed only
milliseconds.

Our first version had a mistake. It let the signal see trades of Binance after the trigger and still paid the older price. That gave a larger gain and
the verdict "reproduced". A review found the error. Now the gain is 1.43 and the verdict is "partly".

<!-- table paper -->
| In the paper's week | Lead-lag, paper | Lead-lag, ours | Imbalance, paper | Imbalance, ours |
| --- | ---: | ---: | ---: | ---: |
| Orders | 624 | 4,533 | 466 | 271 |
| Gain on paper, bp | 2.09 | 1.43 | 1.83 | 1.48 |
| Filled at the price seen % | 61.1 | 41.3 | 75.5 | 65.7 |
| Gain of the filled orders, bp | 1.46 | 0.61 | 1.52 | 1.05 |
| Gain of market orders, bp | 1.37 | 0.49 | 1.44 | 0.86 |
| … one book later, bp |  | 0.17 |  | 0.66 |
| Round trip on paper, bp | 3.69 | 4.25 | 3.87 | 6.45 |
| … of market orders, bp | 1.78 | 2.37 | 2.32 | 5.18 |
| … of 10,000 dollars, 0.1 s late, bp |  | 1.25 |  | 3.89 |
<!-- /table -->

For lead-lag the gain on paper is there but smaller, and the delay takes more of it. 41% of our orders got the price seen, against 61% of theirs, and
those that did earned 0.82 less than the average on paper (0.631 in the paper). One book later 0.17 of the 1.43 is left. We also send seven times as
many lead-lag orders as the authors, 4,533 instead of 624, perhaps because our prices are older and coarser.

As in the paper, it is the winners that get away. If we send a buy and a sell order at every trigger, 9.2% miss the price seen: 48% of those that
would have gained and 0.20% of the others. (For these others the paper's model has 0.088%, Table 6.)

Our own choices matter too. Depending on how we set the clocks, the price seen and the later price, the lead-lag gain is anywhere between 0.30 and
1.60 on paper, and between 0.11 and 0.28 one book later ([table](results/variants.csv)).

## After the sample

The verdict *holds* needs care here, because it belongs to the gain on paper and nobody can earn that. It says that more than half is left of a gain
that counts every order at the price last seen. That gain is 164% of ours in the paper's week (interval 111% to 296%). Next to the paper's own 2.09,
the later 2.35 is only a little more.

What a trader would really get went the other way. In the table, "filled" means that the next book has the price seen or a better one, and "0.1 s
late" is a trade at the book after that:

<!-- table years -->
| Half-year | Days | Lead-lag orders a day | On paper, bp | Filled % | Filled orders, bp | 0.1 s late, bp | Round trip after fees, bp | Imbalance orders a day | Imbalance on paper, bp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| the paper's week | 8 | 567 | 1.43 | 41.3 | 0.61 | 0.17 | −10.7 | 33.9 | 1.48 |
| 2023, first half | 4 | 298 | 1.79 | 35.2 | 0.89 | 0.17 | −10.2 | 51.0 | 1.46 |
| 2023, second half | 13 | 452 | 2.00 | 37.4 | 1.01 | 0.13 | −11.3 | 66.7 | 1.46 |
| 2024, first half | 12 | 676 | 2.33 | 19.3 | 0.75 | 0.082 | −11.5 | 26.3 | 1.14 |
| 2024, second half | 12 | 254 | 2.36 | 14.7 | 0.73 | 0.098 | −11.4 | 7.00 | 1.15 |
| 2025, first half | 12 | 407 | 2.10 | 14.4 | 0.25 | 0.13 | −10.9 | 7.75 | 1.41 |
| 2025, second half | 12 | 178 | 2.51 | 7.36 | 0.28 | 0.11 | −11.6 | 2.00 | 1.66 |
| 2026, first half | 12 | 213 | 2.86 | 6.82 | 0.32 | −0.051 | −12.6 | 2.25 | 0.14 |
| 2026, second half | 12 | 231 | 3.22 | 4.22 | 0.52 | 0.018 | −12.2 | 8.92 | 1.28 |
<!-- /table -->

In early 2023, 35% of the orders were filled. A year later it was 19%, and in late 2026 it was 4.2%. What the backtest invents, the gain of all orders
minus that of the filled ones, went from 0.82 in the paper's week to 1.37 until publication and 2.54 after it. One book later, 0.17 basis points were
left in the paper's week and about nothing in 2026. The backtest got better while the trade got worse.

As traded, the effect is *mostly gone*: not above zero, and less than half is left. Before fees a round trip went from 1.25 basis points to −0.38,
which may be zero (interval −0.95 to 0.19). Since publication it is −1.14 (−2.06 to −0.23).

It would be a mistake to read the growth on paper as a stronger signal. The thresholds of the rule are fixed and it fires less often in 2026, so it
may simply pick rarer events. With thresholds that adapt to the market, over nine contracts, the two seconds after an event brought 2.42 in early 2023
and 0.84 in late 2026 ([table](results/calendar.csv)).

On eight other contracts an order that comes 0.1 second late still catches 0.46 of the lead (0.35 to 0.56), before the book and the fees. We can't say
whether this is fading: the change per year, on 89 days, is 16%, with an interval from −27% to 59%.

So why did the traded version shrink? Not because of fees, which fell a little; the gain is gone even before them. The fall of 1.63 is more than
chance (t = 3.1), but the paper's week may have been a good one, so part of the 1.25 can be luck. And we can't tell whether there are more rivals now,
or dealers who withdraw their old prices in time.

## Can it be traded?

No, and more data wouldn't change that: after fees the interval is −11.9 to −11.0 basis points a round trip. (We always hold 5,000 dollars, long or
short, and switch between the two with orders of 10,000.)

There is nothing left even before fees. Over all days, the paper's week included, a round trip 0.1 second late gained 0.94 at mid-prices and paid 1.13
to walk through the book, so a discount on fees doesn't help. The two fees of a regular client are 12, later 11 ([our list](../../catalogue/fees.csv)),
which is about ten times the gain of the paper's week. Even an order that meets the first book after the trigger, one book earlier, still loses 10.7
([table](results/late.csv)).

Holding on for longer doesn't rescue it. On the eight other contracts the price goes on moving, from 1.25 after two seconds to 2.24 after a minute
([table](results/horizon.csv)), but that is still far below two fees. Small contracts are worse. In ROSEUSDT and ENJUSDT 10,000 dollars is a large
order, and book and fees leave −52 and −53, against −11.1 in BTCUSDT ([table](results/contracts.csv)).

## Who pays

The authors point to the maker who left an old price in the book. A public signal jumps, everybody races for the same quote, and "Any maker(s) who
failed to cancel in time have a corresponding negative instantaneous return" (p. 931). They do not measure the loss of any maker. Their second payer is
the trader who believes the backtest: "obvious" signals are "more crowded" and fail more often (p. 944).

We see both in our data. The slow follower is filled mostly when the price does not move the right way: with a buy and a sell at every trigger of the
paper's week, 48% of the winners miss their price, and only 0.20% of the others. On top of that the follower pays for the way through the book and
about 11 in fees. The owner of the old quote lost the 0.61 that filled orders gained in that week, measured seconds later. What this owner loses on
the orders that missed, we don't know. A faster buyer may have taken the quote, or it was withdrawn in time and nothing was lost. So the 3.22 on paper
is not anybody's measured loss.

Why do they put up with it? A dealer earns the spread from everybody who trades without such a signal, and loses some races on the way. Two studies of
other markets fit this picture (we read their abstracts only). Foucault, Kozhan and Tham ([2017](https://doi.org/10.1093/rfs/hhw103)) find that
currencies are less liquid on days when such gaps are frequent and arbitrageurs relatively fast, so other traders share the cost. In London, Aquilina,
Budish and O'Neill ([2022](https://doi.org/10.1093/qje/qjab032)) see that six firms account for over 80% of all wins and losses in these races. As for
the follower, our guess is that they go on because the backtest shows a gain that keeps growing.

More and faster rivals for the same public signal would explain the falling fills. That is a hypothesis, because we do not see who sends the orders. Of the
[changes at the exchange](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) none is shown to be a cause. Most of the fall in filled orders came before
Bybit's faster connections of December 2025, and only our last three days come after its engines moved to Tokyo, where Binance is (p. 925). The lowest fee
for a market order fell from 3 in 2023 to 1.8 in 2024 and 1.5 in December 2026, that of a regular client only from 6 to 5.5 ([our
list](../../catalogue/fees.csv)). With the lower fee the largest traders can race for smaller gaps.

## What Lean proves

Think of the race as a shuffle. Our message, those of our rivals and those that withdraw the quote can arrive in any order (section 5.1), and
[`ExploratoryLatency.lean`](ExploratoryLatency.lean) counts these orders. If they are all equally likely and at least one message withdraws the quote, our
chance to be filled is equation 16 of the paper, and every further rival lowers it. So if a larger gain never brings fewer rivals, the filled orders earn
at most what the backtest says, and less once a larger gain brings more rivals. The strategy earns money if, and only if, its paper gain exceeds the cost
of a trade plus what the backtest invents. Three assumptions carry this: luck and not speed decides who is first (not true for a slow trader), larger gains
never bring fewer rivals, and the number of withdrawals is always the same.

Would more speed help? [`ExploratoryLatencyOutcome.lean`](ExploratoryLatencyOutcome.lean) asks how many of the lost races a faster trader must win, if they
win good and bad races equally often. If the rule loses today, more speed can make it pay exactly when the paper gain exceeds the cost. In other words, the
backtest is a ceiling and not a forecast. The share of lost races that the trader must win is more than *today's loss / (today's loss + profit on paper)*, and no
less if the best races are the hardest to win.

With our numbers: by late 2026 the paper gain had more than doubled, but what the filled orders earned, per order sent, had fallen to less than a
tenth of its first value. A regular client pays 5.5 or more per order, above the paper gain of every half-year, so no speed helps them, unless the
best races are the easier ones. The lowest public fee was 1.8 in most of 2026. A trader who closes the position a few seconds later pays it twice, and
that is too much as well. At the 1.5 of December 2026, paid twice, about 32% of the lost races would be enough, before any spread. A trader who waits
for the next opposite order (as on p. 943) pays the fee once per order, and then about 4% of the lost races are enough in late 2026, again before any
spread. All of this assumes that the missed orders would have kept their gain.

## Deviations and limits

- Known before the design: the shared days from January to April 2023, and the paper's later experiments (July 2023, October 2024), where good orders also
  failed more often. We did not use these later experiments for any choice.
- Our delay is longer than the paper's. Its few milliseconds lie between two of our books, so we can't expect to match its 0.631 (what the backtest
  invents) and 1.782 (a round trip of market orders). We also use the last trades of Binance in place of its quotes. The published t-values are ours,
  computed from Tables 8 and 9.
- The clocks could change the picture more than anything else. We assume that news from Binance needs 35 milliseconds, half of [Amazon's round trip of
  68](https://aws.amazon.com/blogs/industries/ultra-low-latency-cross-region-crypto-trading-with-avelacom-and-aws/), and that is too long since Bybit
  moved to Tokyo. The share of filled orders depends on this number, and no table here shows how its fall would look with another delay.
- Which price is the one last seen? We take the book before the trigger, the last one received (section 7.1); with the one after it the gain is 0.51.
  The later price is the first book after the later trigger; with the one before it, 0.80.
- We use three of the nine markets, those of 62% of the paper's triggers (Table 3), and so we read the later price after six triggers instead of ten.
  Ten would give 1.60. Our triggers are more frequent (1.6 million instead of 0.96), and we do not know why.
- The main effect was chosen on the sample. We first meant to take book imbalance. After four days of the paper's week we switched to lead-lag, because
  it was then closer to the paper and has more orders. With the full week imbalance is closer, but we did not switch again.
- On the other contracts, an event is a lead larger than 99% of the leads on the four sampled days before. Where the price step is large, a part of
  this lead is really book imbalance. Funding is not counted.
