# Can a market maker make money by reading the queues, or only by being first in them?

Cartea, Donnelly and Jaimungal (2018), [Enhancing trading strategies with order book signals](https://doi.org/10.1080/1350486X.2018.1434009), *Applied
Mathematical Finance* 25(1), 1–35. We read the [accepted manuscript](https://ora.ox.ac.uk/objects/uuid:006addde-3a03-4d75-89c1-04b59026e1c0) and cite
its tables and pages. A [working paper](https://doi.org/10.2139/ssrn.2668277) was public in 2015. We found no code by the authors, not even in the
[notebooks of their book](https://sebastian.statistics.utoronto.ca/books/algo-and-hf-trading/code/).

> **Summary.** Knowing where the price goes next doesn't save a market maker who stands at the back of the queue. On 86 days of Bybit's crypto futures
> (June 2023 to December 2026) the paper's rule, which watches which of the two best queues is longer, makes 1.03 basis points a fill before fees if
> every market order fills the quote, as the paper assumes. From the end of a real queue it loses 1.52 before fees and 4.14 after them. We couldn't
> recompute the paper's own number, a gain of 13.0 in the yearly Sharpe ratio on 11 Nasdaq stocks in 2014, because the data have to be bought; under
> the same assumption we get 15.1, or 9.1 if all sessions go into one calculation, as in the paper. At the usual fees not even the front of the queue
> pays, and whether it breaks even without a fee is more than these data can decide. The losers are the owners of resting orders, which tend to be
> filled when the price is about to pass through them. If their queue has become the short one, even the first in it loses 1.92.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **no** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2014-07 to 2014-12 | 2023-06 to 2026-12 |
| **What the imbalance adds to the best quoting rule, when every market order fills the quote**, Sharpe ratio a year | 13.0 (3.4)\* | 15.1 (8.6)\* |
| The same rule with the paper's cautious fills, Sharpe ratio a year | 3.49 (2.9)\* | −1.02 (−1.2) |
| Loss of the maker who always quotes on both sides, minus the Sharpe ratio a year | 10.1 (21.1)\* | 11.3 (2.8)\* |
| Loss of the first order in a queue that is the short one, ten seconds after its fill, basis points per fill |  | 1.92 (14.9)\* |
| Profit of the rule at the end of real queues, 0.1 s late, basis points per fill |  | −1.52 (−10.3)\* |
| … the same after trading costs |  | −4.14 (−23.3)\* |
| Change per year of what the imbalance adds, % of the average |  | −19.2 (−1.9) |

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- Our number is 116% of the published one (95% interval 84% to 148%). It comes from another market or period, so a difference need not be decay.

![What the imbalance adds to the best quoting rule, when every market order fills the quote over time](results/effect.svg)

Data: 1,536 public files, addresses and hashes in `results/results.json`. The design was public in commit [`371311b`](https://github.com/SamoraDC/AlphaOnTrial/blob/371311b0fa/papers/imbalance-market-making/study.toml) before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A market maker rests a buy order at the best bid and a sell order at the best ask to earn the spread. The danger is adverse selection, because such
orders get filled just when the price is about to pass them. The authors look for a warning in the book itself. Their *imbalance* is the size waiting
at the best bid minus the size at the best ask, divided by the sum of the two. When most of the size waits at the bid, the next market order is more
often a purchase, and it moves the price more.

They put five levels of the imbalance and two of the spread into a model and solve for the best rule: quote the bid, the ask, both or neither, given
the units held. Then they run it in half-hour sessions on eleven Nasdaq stocks, July to December 2014. At the strongest penalty for holding units, the
average yearly Sharpe ratio is 19.8 with the imbalance and 6.8 without it, while a maker who always quotes ends at −10.1 (Tables 5, 3 and 2). But
these numbers assume that every market order fills the quote. With more cautious chances of a fill, 3.5 is left (Table 7), and fees and delay are left
out altogether.

## Reproduction

Nasdaq sells its messages of 2014, so the paper's numbers can't be recomputed. We rebuilt the model and ran it on crypto futures of Bybit instead, and
the effect that the paper describes is there. Our columns are averages over the four contracts with the widest price step on each day. "Development"
means the ten days of 2023 on which the code was written.

<!-- table paper -->
| Average | Paper, Intel | Paper, 11 stocks | Development | Later |
| --- | ---: | ---: | ---: | ---: |
| Sharpe ratio, always quoting | −12.0 | −10.1 | 16.4 | −11.3 |
| … best rule without the imbalance | −9.42 | 6.77 | 33.4 | 8.57 |
| … best rule with five imbalance states | 24.4 | 19.8 | 51.0 | 23.7 |
| … the same with cautious fills | 2.40 | 3.49 | 1.46 | −1.02 |
| What the imbalance adds, all sessions of a contract in one ratio | 33.9 | 13.0 | 11.6 | 9.12 |
| Market orders that take the whole queue, imbalance against them % | 5.00 | 13.4 | 1.92 | 11.0 |
| … imbalance with them % | 32.0 | 54.9 | 38.8 | 61.3 |
| Price change after a market order, imbalance against it, steps | 0.044 |  | 0.14 | 0.52 |
| Price change after a market order, imbalance neutral, steps | 0.21 |  | 0.29 | 0.77 |
| Price change after a market order, imbalance with it, steps | 0.46 |  | 0.79 | 1.23 |
<!-- /table -->

*The last three rows measure the price 0.01 s later in the paper (Table B.10) and 0.1 s later here.*

Market orders that come with the imbalance move the price further and take the whole queue more often, as in the paper. On the development days the
imbalance added 17.6 to the Sharpe ratio if every market order fills the quote, as an average over single days. The paper puts all sessions of a stock
into one ratio. Calculated like that the gain is 11.6 (published: 13.0), because the difference between good and bad days then counts as risk too.
With cautious fills most of the gain is lost, again as in the paper.

Always quoting is where the two differ. In the paper it loses, but on the development days it earned (16.4). Only 1.92% of the market orders against
the imbalance took the whole queue then. On the later days it was 11.0%, and always quoting lost. We did not test why the books changed. As a check,
our solver gives the pattern of the paper's Figure 6 with the parameters of Appendix C.1.

## After the sample

For a maker whom every market order fills, the imbalance adds 15.1 to the Sharpe ratio (interval 11.0 to 19.3, paper 13.0). That is all that the
verdict *present* says. The "116%" above is too favourable, because our ratios are averages of single days, which also means that you can't compare
them with those of other studies. Calculated as in the paper, the gain is 9.12 (we made no test of this number). And in reality no maker is filled by
every market order. So here is the same rule on the same 86 days, with six answers to the question of who is filled:

<!-- table fills: Filled, Fills a day, Half-spread, Price moves against it, Before fees, t, After regular fees, After the best fees -->
| Filled | Fills a day | Half-spread | Price moves against it | Before fees | t | After regular fees | After the best fees |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| every market order (paper) | 12,258 | 1.83 | 0.81 | 1.03 | 3.80 | −1.45 | 0.65 |
| cautious, by chance (paper) | 1,127 | 1.85 | 1.75 | 0.10 | 0.82 | −3.45 | −1.02 |
| first in the queue | 10,392 | 1.80 | 1.43 | 0.38 | 1.44 | −1.98 | 0.095 |
| middle of the queue | 4,257 | 1.80 | 3.19 | −1.39 | −11.9 | −3.98 | −1.85 |
| end of the queue | 4,159 | 1.79 | 3.31 | −1.52 | −10.3 | −4.14 | −2.01 |
| only when the price passes | 4,026 | 1.79 | 3.49 | −1.70 | −10.2 | −4.40 | −2.25 |
<!-- /table -->

*Basis points per fill, per contract. The first two rows are the assumptions of the paper, without delay. In the others the order waits in the book
and arrives 0.1 s late. "After" also subtracts the cost of closing what is left after half an hour.*

The signal works in every row. Ten seconds after a strong imbalance the price is 1.20 basis points further that way (t = 12.6), and half of this move
comes within one second. The half-spread earned is about the same too, 1.8. The rows differ in how far the price moves against the filled order: 0.81
if every market order fills, 1.43 for the first in the queue, 3.31 for the last. Reading the queues does help. In front the rule makes 0.38 where
always quoting loses 1.04, and at the back it loses 1.52 instead of 2.14. On average it beats always quoting in all five rows that we compared, which
leaves out the cautious one ([table](results/naive_fills.csv); we did not test the difference). But at the back that isn't enough.

So for a trader the other verdicts matter more. With the paper's cautious chances the Sharpe ratio is −1.02 instead of 3.49 (interval −3.05 to 1.01),
and the gain counts as *absent*. The rule at the end of real queues is *reversed*. That word means that the result is below zero, and not that time
turned a profit into a loss. Our 15.1 and this loss come from the same days, and what separates them is an assumption about who is filled. With a
t-value of 1.44, the 0.38 of the first in the queue may be luck.

When every market order fills the quote, the imbalance adds something on average in all eight contracts, though in ROSE on only 41% of the days. At
the end of the queue the rule loses in all eight ([table](results/contracts.csv)). Luck doesn't explain the paper's gain, since the same assumption
gives one of similar size in our market. We can't show that the gain fades either: it changes by −19% of the average per year, with an interval from
−43% to 5%. How much the paper's readers took away we can't see, because the idea was public before our first day.

The front of the queue did get worse with time. It earned 1.64 in the second half of 2023, 0.23 to 0.39 in the next three half-years and about nothing
since (−0.24, −0.04, 0.06; [half-years](results/calendar.csv)). The move after a strong imbalance fell as well, from 1.73 to 1.04. We tested neither
fall, and calmer prices could explain both. The lowest fee for a market order also fell, from 3 in March 2023 to 1.25 in December 2026, so the largest
traders pay less to hit a stale quote. That this took the profit away from the front is a hypothesis, and none of the [changes at the
exchange](../../docs/EXCHANGES.md#what-changed-at-the-exchanges) is shown to be a cause. Bybit's faster connections of December 2025 came when the
average at the front was already near zero.

## Can it be traded?

Not with a new order at the [public fees](../../catalogue/fees.csv) of each day. A regular client pays 2 basis points for a filled resting order and
would lose 1.45 a fill even if every market order brought a fill.

A new order starts at the end of the queue, and there the rule loses before any fee. After regular fees the loss is 4.14 (interval −4.57 to −3.72).
The best tier pays nothing for a filled resting order and still loses 2.01. In the middle of the queue it is hardly better. The highest rebate we know
of at Bybit, 1.25 for its largest makers in the least traded contracts ([sources](../realized-spread-term)), would not cover this.

At the front the costs are too high, and without them the data are too few. A gain of 0.38 doesn't cover a fee of 2. Without that fee 0.095 is left
after closing (not tested), and most of the 0.38 comes from a single contract: the first place made 1.19 in ENJ and lost 0.26 in ETC and 0.31 in ROSE.
Public books show sizes but not places in the queue, so these data can't say whether a maker who is often first, or gets a rebate, earns money. Nor
did we try old places kept deep in the book, as the authors suggest (p. 15), a delay under 0.1 s, or a rule that is computed for the end of the queue.
Any of these could change the answer.

Taking instead of waiting loses more. A market order 0.1 s after a strong imbalance still gains 1.22 at mid-prices, but it pays 11.6 to go through the
book on the way in and out, and loses 21.4 after regular fees and 14.3 after the best ones ([table](results/delay.csv)). [Another
study](../exploratory-latency) shows how little such signals leave for a slow follower.

All of this counts every fill as 10,000 dollars. In LTC, ETC, ENJ and ROSE the best price usually held less than that on every sampled day from 2024
on (our own check, not in a table). There the true result would be worse, and a first place is worth little money.

## Who pays

The owner of a resting order loses, above all one who waits while their own queue is the short one. Even the first in such a queue has lost 1.92 basis
points ten seconds after the fill (t = 14.9). The average is a loss in every contract and in every half-year, where it runs from 1.45 to 2.35. These
orders are also filled most easily, 16% of them within a second, against 8.6% in a queue that is much longer than the other one. There the first order
gains 0.41. At the back, orders lose 1.9 to 2.5 on average, whatever the imbalance ([table](results/states.csv)). The winners are the senders of the
market orders, before their own fee, and perhaps the owners of the first orders in a long queue.

In the paper, senders of market orders pay the spread to trade at once, and makers who quote without looking at the imbalance pay it back. Such a
maker is "driven out of business due to the strategy's exposure to severe adverse selection costs" (p. 6). The authors do not say who fills the maker
when the imbalance is on the maker's side, nor why.

Our other studies point the same way. The average dollar taken from the book of these contracts leaves its owner [0.6 basis points poorer after a
second](../realized-spread-term), and the quotes of [Avellaneda and Stoikov](../market-making) lose on Binance. Others saw it with real orders. On
Binance's bitcoin future Albers and others ([2025](https://arxiv.org/abs/2502.18625), Tables 1 and 2) lost 0.06 basis points within a second of a fill
in the first tenth of a long queue with the imbalance on its side, and 0.78 in its last quarter. Following the imbalance with resting orders lost 0.47
to 0.49 per trade after fees, no better than quoting without it (0.43).

One study even has names. For AstraZeneca on Nasdaq's Nordic market in 2013, the resting orders filled most against the imbalance were those of
brokers who trade for clients, with an imbalance of −0.52 on average when they bought. Fast traders were more careful, at −0.33 (Lehalle and Mounjid,
[2017](https://arxiv.org/abs/1610.00261), Table 2). The brokers have to trade, or they do not look at the book; Lehalle and Mounjid give both reasons
(p. 6). In our simulation a client who must buy anyway does pay [less by waiting](../realized-spread-term) than with a market order, even though the
filled order loses. That our losers are such clients is a hypothesis.

Or they are paying for a good place. The first in a long queue joined it when it was short and the imbalance was against this side (Albers and others,
pp. 24–25), and in some stocks with a wide price step a good place can be worth about as much as the spread (Moallemi and Yuan,
[2017](https://moallemi.com/ciamac/papers/queue-value-2016.pdf), abstract). Whether this explains our losses we can't check.

## What Lean proves

Whether a resting order earns money can come down to how far forward it stands. An order is filled once the size in front of it is gone. If the price
moves further against the order when more of the queue goes, an order further back meets a larger average move, and
[`ImbalanceMarketMakingOutcome.lean`](ImbalanceMarketMakingOutcome.lean) shows that a single place then decides. Orders in front of it earn money,
orders behind it do not, and a wider spread, a lower fee or a rebate can only move this place back. With the best public fee our averages put it
between the first place (half-spread 1.80, move 1.43) and the middle (move 3.19). With the regular fee no place earned money, and even a rebate of
1.25 would not have reached the middle.

The data agree with the order of the places. But they do not show that the assumption is true, because no public file contains the places and our
"middle" is an estimate. They also do not show that the first place pays, because its average may be luck.

The paper's own argument is in [`ImbalanceMarketMaking.lean`](ImbalanceMarketMaking.lean). Its Theorem 3, here in steps of time, is
`no_rule_earns_more`. If only finitely many things can happen in a step and the state of the book decides the chances of the next orders and price
moves, equation (12) gives the best expected value, and no way of quoting beats it, even one that remembers everything. The rule is only as good as
its model of the market, though. We have not proved that a real book has such states, or that its chances stay the same for sixty days.

`fills_choose_the_moves` is about who gets filled. If a coin decides, the profit per fill is the same as when every market order fills the quote. If
fills are likelier before larger moves against the order, it is never higher. The paper's Table 7 uses such a coin, but its chance of a fill is
highest when the imbalance is against the order (Table 6). That the last in the queue meets the larger moves is measured in the table above and not
proved. The last theorem, `quoting_gains_iff`, is the account of a session. It gains if, and only if, the half-spread earned per fill exceeds what the
price took back, plus the fee, plus the share of the closing cost. These are the columns of `results/fills.csv`.

## Deviations and limits

- Known before the design: the development days, where the place in the queue decided the sign; our studies of [order flow](../order-flow-imbalance)
  and [market making](../market-making), which show later data; and that live makers on Binance lost (Albers and others). We chose the effects without
  a published number after a look at the development days, and the last place in the queue because it is the one that a newcomer can be sure to get.
- The paper has neither delay nor queue. Here an order starts at the end again whenever the best price moves, and the rule still assumes that every
  market order fills it, as in Table 7. The market doesn't react to our orders.
- Our model is older and works in larger steps. The paper estimates its model for each half-hour from the one before. We estimate ours from the four
  sampled days before, 15 to 60 days old, or from those of them with the same price step. At most one unit is filled per side and 0.1 s; the paper
  says that up to 0.1 s changes nothing (p. 9).
- Crypto trades day and night, 48 sessions a day. We scale the Sharpe ratios to a year of 252 days with 11 sessions each, which is our reading, since
  the paper prints no factor. A rule that never trades gets zero. The rule without the imbalance did not trade on most later days in ETC and ROSE, so
  there the gain is measured against not quoting at all.
- The paper chose stocks with a wide price step. Each day we take the four of the eight contracts whose step is widest relative to the price.
- The penalty for units held is the strongest in the paper and the one with its best results. We read it as dollars per second at a step of one cent,
  because the paper names no unit.
- The published t-values are ours: the average of the stocks divided by its standard error across them.
