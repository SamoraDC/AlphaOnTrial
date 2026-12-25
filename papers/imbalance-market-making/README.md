# Can a market maker earn by reading the queues, or only by standing first in them?

Cartea, Donnelly and Jaimungal (2018), [Enhancing trading strategies with order book signals](https://doi.org/10.1080/1350486X.2018.1434009), *Applied Mathematical Finance* 25(1), 1–35. We read the [accepted manuscript](https://ora.ox.ac.uk/objects/uuid:006addde-3a03-4d75-89c1-04b59026e1c0) (its tables and pages); a [working
paper](https://doi.org/10.2139/ssrn.2668277) was public in 2015. No code by the authors was found, also not in the [notebooks of their book](https://sebastian.statistics.utoronto.ca/books/algo-and-hf-trading/code/).

> **Resumo.** O artigo (11 ações da Nasdaq, 2014) mostra que o formador de mercado, que deixa ordens de compra e de venda no livro, ganha mais se olhar qual das duas filas é a maior: isso soma 13,0 ao índice de Sharpe anual (lucro médio sobre o risco), desde que toda ordem a mercado execute a dele. Aqueles dados são pagos; em futuros de
> criptomoedas da Bybit, de junho de 2023 a dezembro de 2026, a mesma suposição dá 15,1 (ou 9,1, se todas as sessões entram numa conta só, como no artigo). Mas quem entra no fim da fila perde 1,52 ponto-base (centésimo de 1%) por execução antes das taxas e 4,14 depois. Não dá para operar com as taxas comuns, nem sendo o primeiro da fila; sem taxa, o primeiro talvez empate, e estes dados não decidem.
> Quem paga é o dono da ordem parada: ela costuma ser executada quando o preço está para passar por ela, sobretudo se a fila dela ficou curta (perda de 1,92 até para o primeiro).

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

\* the 95% interval excludes “no effect”.

- Size against the published number: 116% (95% interval 84% to 148%). Another market or period is used, so a difference may come from the market and not from time.

![What the imbalance adds to the best quoting rule, when every market order fills the quote over time](results/effect.svg)

Data: 1536 public files, addresses and hashes in `results/results.json`. The design was public in commit `371311b` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

A *market maker* waits with a buy order at the best bid and a sell order at the best ask to earn the *spread* between them. His enemy is *adverse selection*: orders are filled just when the price is about to pass them. The authors watch the *imbalance*, the size waiting at the best bid minus that at the best ask, over their sum. When
most waits at the bid, the next market order is more often a purchase and moves the price more. They put five levels of the imbalance and two of the spread into a model, solve for the best rule (quote bid, ask, both or neither, given the units held) and run it in half-hour sessions on eleven Nasdaq stocks, July to December 2014. On
average, at the strongest penalty for holding units, the annual Sharpe ratio (mean profit over its standard deviation) is 19.8 with the imbalance and 6.8 without it; always quoting gives −10.1 (Tables 5, 3 and 2). There every market order fills the quote; with cautious chances 3.5 is left (Table 7). Fees and delay are left out.

## Reproduction

Nasdaq sells the messages of 2014, so the numbers cannot be recomputed. We rebuilt the model and ran it on crypto futures of Bybit: ten development days of 2023 (the rules need the first four), averages over the four contracts a day with the widest price step. The last three rows look 0.01 s ahead in the paper (Table B.10), 0.1 s here.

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

- **The mechanism is there.** Orders that come with the imbalance move the price more and more often take the whole queue. On the development days, with certain fills, the imbalance added 17.6 to the Sharpe ratio, on average over single days. All sessions of a contract in one ratio, the paper's way, gave 11.6 (published 13.0), for the
  difference between good and bad days then counts as risk too. Cautious fills cost most of it, as in the paper.
- **Always quoting earned on the development days** (16.4), unlike in the paper (−10.1). Only 1.92% of the market orders against the imbalance took the whole queue then; on the later days it was 11.0%, and always quoting lost. Why the books changed we did not test.
- **The solver** gives the pattern of Figure 6 with the parameters of Appendix C.1.

## After the sample

**The verdict *present* answers one question only: does the imbalance help a maker whom every market order fills?** Yes, it adds 15.1 to his Sharpe ratio (interval 11.0 to 19.3; paper 13.0). These ratios are averages of single days on the paper's scale and cannot be compared with those of other studies. Counted
the paper's way, all sessions of a contract in one ratio, the gain is 9.12 against 13.0, without a test: large, but "116%" above flatters it. And nobody is always filled. The same rule on the same 86 days, with six answers to the question who is:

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
*Basis points per fill (bp, 0.01%), per contract. The first two rows are the paper's, without delay; the others wait in the book, 0.1 s late. "After" also takes off the closing of what is left after half an hour.*

- **Knowing and being in front are two things.** The imbalance does tell the direction: ten seconds after a strong one the price is 1.20 bp further that way (t = 12.6), half of it after one second. Every row knows this and earns the same half-spread, about 1.8. What differs is the move against the filled order: 0.81 if every market
  order fills, 1.43 for the first in the queue, 3.31 for the last. On average, untested, reading the book and limiting the position beats always quoting everywhere, 0.38 against −1.04 in front and −1.52 against −2.14 at the end ([table](results/naive_fills.csv)); at the end that is not enough.
- **A trader meets the other verdicts.** With the paper's cautious chances −1.02 is left of 3.49 (interval −3.05 to 1.01, so even half of 3.49 is excluded: *absent*). At the end of real queues the rule is *reversed*: below zero, not a profit that time turned into a loss. For the first in the queue 0.38 cannot be told from zero.
- **Contracts and years.** With certain fills the imbalance adds something on average in all eight contracts, though in ROSE on only 41% of the days; at the end of the queue the rule loses in all eight ([table](results/contracts.csv)). A fading is not shown: −19% of the average per year, interval −43% to 5%. All our days come after the article.

## Can it be traded?

Not with a new order and the [public fees](../../catalogue/fees.csv) of each day: 2 bp per filled resting order for a regular client, nothing in the best tier. A regular client would lose 1.45 per fill even if every market order filled him.
- **Middle or end of the queue: the size of the loss.** It is there before any fee. After regular fees the end loses 4.14 (interval −4.57 to −3.72), after the best ones 2.01. The highest rebate we know of at Bybit is 1.25, for its largest makers in the least traded contracts ([sources](../realized-spread-term)).
- **First in the queue: costs, then data.** 0.38 does not pay a fee of 2. Without that fee 0.095 is left after closing, which we did not test. Most of the 0.38 comes from one contract: the first place made 1.19 in ENJ and lost 0.26 in ETC and 0.31 in ROSE. Public books show sizes and no places, so these data cannot say whether somebody who is often first, or gets a rebate, earns.
- **Taking instead of waiting loses more** ([table](results/delay.csv)). An order at the market 0.1 s after a strong imbalance still catches 1.22, pays 11.6 to walk through the book in and out, and loses 21.4 after regular fees, 14.3 after the best ones.
- **Capacity.** Every fill counts as 10,000 dollars. In LTC, ETC, ENJ and ROSE, the contracts most often in our four, the best price usually held less than that on every sampled day from 2024 on; in LTC and ENJ it usually held more in 2023 (our look at the saved books, in no table). The true result would be worse there, and a first place is worth little money.

## Who pays

**In the authors' view.** Senders of market orders pay the spread to trade at once. Whoever quotes without looking pays them back: he is "driven out of business due to the strategy's exposure to severe adverse selection costs" (p. 6). The authors do not say who fills the maker when the imbalance is on his side, nor why.

**In the data** the loser is the owner of a resting order, above all one who waits while his own queue is the short one. Even as the first in it he loses 1.92 bp until ten seconds after the fill (t = 14.9; orders that wait one second), on average in every contract and every half-year. His order is also filled most easily: 16% within a
second, against 8.6% in a queue that is much the longer one, where the first gains 0.41. At the back everybody loses about 2, whatever the imbalance ([table](results/states.csv)). *Evidence.* A newcomer who follows the paper's rule joins the losers. The winners are the senders of the market orders, before their own fee, and perhaps the
first in a long queue. Our other studies agree: the average dollar taken from the book of these contracts leaves its owner [0.6 bp poorer after a second](../realized-spread-term), and the quotes of [Avellaneda and Stoikov](../market-making) lose on Binance.

**Others saw it with real orders and names.** On Binance's bitcoin future Albers and others ([2025](https://arxiv.org/abs/2502.18625), Tables 1 and 2) lost 0.06 bp within a second of a fill in the first tenth of a long queue with the imbalance on its side, and 0.78 in its last quarter. Following the imbalance with resting orders lost 0.47 to 0.49 per trade after fees, no better than quoting without it (0.43). In AstraZeneca
on Nasdaq's Nordic market, where members' names were public, it was the clients' brokers whose resting orders were filled most against the imbalance in 2013 (it stood at −0.52 on average when they bought); fast traders were more careful (−0.33) (Lehalle and Mounjid, [2017](https://arxiv.org/abs/1610.00261), Table 2). *Evidence from other markets.*

**Why they accept it.**
- *They have to trade, or do not look.* Lehalle and Mounjid give both reasons for the brokers (p. 6). For somebody who must buy anyway, waiting is [cheaper than a market order](../realized-spread-term) although the filled order loses. *That our losers are such traders is a hypothesis.*
- *A place in front has to be earned.* A new order stands at the end of a long queue. Whoever is first there came when it was short and the imbalance was against him (Albers and others, pp. 24–25). A good place can be worth about as much as the spread in some stocks with a wide price step (Moallemi and Yuan,
  [2017](https://moallemi.com/ciamac/papers/queue-value-2016.pdf), abstract). *That our losses are the price of good places is a hypothesis.*

**What changed.** Between our 15.1 and the trader's loss lies an assumption, who is filled, and not the passing of time: both are of the same days. Why the cautious version earned 3.49 in the paper and nothing here, the market or the years, we cannot separate. Of the four usual reasons for a loss, *luck* is not what we see, since the same assumption gives a gain of similar size in another market; the *loser* is still there, with 1.45 to 2.35 bp per fill in the half-years; *costs* are not the
reason at the end of the queue, where the loss comes before them. What *readers* took away we cannot see: the idea was public before our first day. Dated changes at Bybit, none shown to be a cause ([half-years](results/calendar.csv)):
- *The front place* earned 1.64 in the second half of 2023, 0.23 to 0.39 in the next three half-years and about nothing since (−0.24, −0.04, 0.06). The move after a strong imbalance fell too, from 1.73 to 1.04. We tested neither; calmer prices could explain both. The end of the queue always lost, since mid-2023 0.89 to 2.05 a half-year.
- *Fees* ([our list](../../catalogue/fees.csv)). A regular client paid 1 per filled resting order in March 2023 and 2 by August. The lowest fee for a market order fell from 3 (March 2023) to 1.8 (August 2024), 1.5 (August 2025) and 1.25 (December 2026), so the largest traders can hit an old quote for less. *That this took the front's profit is a hypothesis.*
- *Speed.* On [9 December 2025](https://www.aap.com.au/aapreleases/cision20251209ae42250) Bybit announced an access for market makers with 5 milliseconds for a round trip, down from 30; ours is 0.1 s. The front's average was near zero before. How little such signals leave a slow follower is [another study](../exploratory-latency).

## What Lean proves

[`ImbalanceMarketMaking.lean`](ImbalanceMarketMaking.lean) has three theorems.
1. *The best rule* (`no_rule_earns_more`, the paper's Theorem 3 in steps of time). In a book with finitely many states that decide the chances of the next orders and price moves, equation (12) gives the best expected value, and no way of quoting beats it, even with a full memory. It is as good as its picture of the market.
2. *Who is filled decides the profit* (`fills_choose_the_moves`). If a coin decides, the profit per fill is the same as with certain fills. Table 7 throws such a coin, but its chance is highest with the imbalance against the order (Table 6). If fills are likelier before larger moves against the order, the profit per fill is never
   higher.
3. *Gain or loss* (`quoting_gains_iff`). A session gains exactly when the half-spread earned per fill exceeds what the price took back, plus the fee, plus the share of the closing cost: the columns of `results/fills.csv`.

Not proved: that the book is such a chain, that its chances last for sixty days, or that the last in the queue meets the larger moves, which the table above measures.

**What went wrong.** [`ImbalanceMarketMakingOutcome.lean`](ImbalanceMarketMakingOutcome.lean) asks how early in the queue an order must be. An order is filled once the size before it is gone. *If* the price moves further against it the more of the queue goes, then whoever stands further back meets a larger average move. So one place
decides: those before it earn, those behind it do not, and a wider spread, a lower fee or a rebate can only move it back. With the best public fee our averages put it between the first place (half-spread 1.80, move 1.43) and the middle (move 3.19). With the regular fee no place paid, and even a rebate of 1.25 would not have reached the
middle. The data support the order of the places (1.43, 3.19, 3.31). They do not show the assumption, for no public file has the places and "middle" is an estimate; nor that the first place pays, for its average may be luck.

## Deviations and limits

- **Another market and clock.** Crypto trades day and night, 48 sessions a day. The scale of the Sharpe ratios is 11 sessions on 252 days (our reading: the paper prints no factor). A rule that never trades gets zero, and the one without the imbalance stayed out on most later days in ETC and ROSE; there the gain is over not quoting. Published t-values are ours: the average of the stocks over its error across them.
- **Contracts.** The paper chose stocks with a wide price step; each day we take the four of eight with the widest step against the price. Its own test, a spread of one step, would let in Bitcoin, whose step is below 0.1 bp.
- **An older model in larger steps.** The paper forecasts each half-hour from the one before; we count on the four sampled days before, 15 to 60 days old, or those with the same price step. At most one unit is filled per side and 0.1 s. The paper looks 0.01 s ahead and says that up to 0.1 s changes nothing (p. 9).
- **Our queues.** The paper has neither delay nor queue. Here an order starts at the end again whenever the best price moves, and the rule still counts on certain fills, as in Table 7. Nobody reacts to us.
- **The penalty** for units held is the paper's strongest and its best, read as dollars a second at a step of one cent; the paper names no unit.
- **What could overturn the result:** old places kept deep in the book, as the authors suggest (p. 15), a delay under 0.1 s, a rebate for the first in the queue, or a rule solved for the end of it.
- **Known when the design was written:** the development days, where the place in the queue decided the sign; our studies of [order flow](../order-flow-imbalance) and [market making](../market-making), which show later data; and that live makers on Binance lost (Albers and others, [2025](https://arxiv.org/abs/2502.18625)). The effects
  without a published number were chosen after a look at the development days; the last place in the queue because a newcomer can count on it.
