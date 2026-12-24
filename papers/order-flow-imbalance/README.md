# Do all orders move the price, or only trades?

Cont, Kukanov and Stoikov (2014), [The Price Impact of Order Book Events](https://doi.org/10.1093/jjfinec/nbt003),
*Journal of Financial Econometrics* 12(1), 47–88. We read the [open working paper](https://arxiv.org/abs/1011.6402) (third
version, April 2011); tables and pages below are those of that version. We searched and found no code by the authors.

> **Resumo.** O preço se move quando o equilíbrio entre ordens de compra e de venda no livro muda, mesmo sem negócio. No artigo esse
> fluxo explicava 65% das variações de preço em dez segundos em ações dos EUA. Em futuros de criptomoedas explica 67,7% de 2023 a 2024 na
> Binance e 62,2% até dezembro de 2026 na Bybit: a lei continua valendo, sem sinal de desgaste. Mas ela explica o mesmo intervalo, não o
> próximo. Quem segue o fluxo com ordens a mercado ganha 0,41 ponto-base antes de pagar 10 em taxas. Quem espera com ordens no livro perde
> 0,62 ponto-base por negócio, porque é atendido justamente quando o preço vira contra ele.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **not testable** | **present** | **not a strategy** |

| Estimate (t) | Published | Ours, all other days |
| --- | ---: | ---: |
|  | 2010-04 to 2010-04 | 2023-06 to 2024-03 |
| **Price changes explained by order flow imbalance**, R² in % | 65.0 (56.9)\* | 67.7 (68.1)\* |
| Explained beyond what trades alone explain, points of R² | 33.0 (28.8)\* | 26.1 (25.8)\* |
| Fall of the impact with depth (1 = half the impact at twice the depth), exponent | 0.98 (40.8)\* | 1.15 (27.9)\* |
| Part of the move still there a minute later, % |  | 107 (77.5)\* |
| Loss of a filled resting order in ten seconds, net of the half-spread it earned, basis points |  | 0.62 (8.4)\* |
| Price changes explained on Bybit, ten quotes a second, R² in % (data 2023-07 to 2026-12) | 65.0 (56.9)\* | 62.2 (27.9)\* |

\* the 95% interval excludes “no effect”.

- Size against the published number: 104% (95% interval 100% to 108%). Another market or period is used, so a difference may come from the market and not from time.

![Price changes explained by order flow imbalance over time](results/effect.svg)

Data: 942 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

A price can move without a trade: it is enough that the orders waiting at the best price are withdrawn. The authors therefore
add up everything that changes the two best queues of the order book. Shares that join the best bid or leave the best ask count
as plus, the opposite as minus, whether by new orders, cancellations or trades. The sum is the *order flow imbalance* (OFI).
In 50 US stocks in April 2010 it explained 65% of the variance of price changes over ten seconds (the R² of a regression, Table 2);
the imbalance of trades alone, the usual measure until then, 32% (Table 4). The impact of one share falls with depth, the number of
shares waiting at the best prices, with an exponent of 0.98 (Table 3), where 1 means that twice the depth halves the impact.

## Reproduction

The New York Stock Exchange sells the paper's quotes, so its number cannot be recomputed. We checked the code on two substitutes:
quotes of Bank of America and Chevron in March 2011, one per second, which Stoikov [published](https://github.com/sstoikov/microprice)
with a later paper, and three days of May and June 2023, the development days, in ten crypto futures of Binance, with
every quote. The table shows averages over half-hour regressions, as in Tables 2 to 4.

<!-- table comparison: Average, Paper, BAC and CVX 2011, Binance development -->
| Average | Paper | BAC and CVX 2011 | Binance development |
| --- | ---: | ---: | ---: |
| Half-hours | 13,650 | 572 | 1,240 |
| R² of order flow, every quote % | 65.0 |  | 68.7 |
| … ten quotes a second % |  |  | 62.7 |
| … one quote a second % |  | 58.3 | 53.9 |
| … without the quotes that change a price % |  |  | 58.9 |
| R² of trades alone % | 32.0 |  | 49.4 |
| R² of both % | 67.0 |  | 79.4 |
| Exponent of depth | 0.98 | 1.12 | 0.91 |
<!-- /table -->

- **Similar size.** The OFI explained 69% in crypto futures. One quote per second costs 15 points there, which fits the 58% in US stocks.
- **Not all arithmetic.** A quote that changes a price is itself part of the OFI. Without such quotes 59% is left; the paper reports
  35% to 60% for some of its stocks (footnote 3).
- **Trades matter more here.** They explain 49% alone and add 11 points to the OFI, not 2. One likely reason: the OFI counts only the
  first of the price levels that a large order sweeps.
- **The line bends.** A curve explains 4 points more, 3 in the paper (p. 9), but is significant in 53% of the half-hours, not 9%.

## After the sample

The later data are every eighth day of the same contracts from 10 June 2023 to 24 March 2024, when Binance's files end, and every
48th day of five of them on Bybit until December 2026. Bybit sends about ten books per second: compare "ten quotes a second".

*Present*: the relation is there, ten and more years later and in another market. On Binance the order flow explained 67.7% of the price changes over
ten seconds, with a 95% interval from 65.0% to 70.4%. On Bybit it was 62.2% (55.1% to 69.2%), about as much as on Binance with ten quotes a
second (61.2%). Nor does it fade: half-years on Bybit run from 57% to 68%, in no order.

<!-- table calendar -->
| Half-year | Binance days | Binance % | Bybit days | Bybit % |
| --- | ---: | ---: | ---: | ---: |
| 2023, first half | 6 | 62.9 | 1 | 61.7 |
| 2023, second half | 23 | 63.3 | 4 | 58.9 |
| 2024, first half | 11 | 63.9 | 4 | 59.6 |
| 2024, second half |  |  | 4 | 67.2 |
| 2025, first half |  |  | 4 | 67.9 |
| 2025, second half |  |  | 3 | 65.7 |
| 2026, first half |  |  | 4 | 59.8 |
| 2026, second half |  |  | 4 | 57.1 |
<!-- /table -->

The other findings hold as well. Order flow explains 26 points more than trades alone. Twice the depth cuts the impact by a little more than half: the exponent is
1.15 (1.04 to 1.27), but only because of Bitcoin (2.08) and Ethereum and Solana; for the seven contracts with coarser prices it is close to 1
([table](results/contracts.csv)). And the move stays: a minute later 107% of it is there (103% to 111%), so the price is not pushed away for a moment
and then comes back. What the flow does to the price is lasting.

**It explains, it does not forecast.** All these numbers relate the flow of ten seconds to the price change of the same ten seconds. Nobody knows that flow
before they are over.

## Can it be traded?

The paper proposes no trade, so there is no verdict. The table shows both ways to use the law in the later days on Binance, in basis points of the value traded:

<!-- table sides -->
| Who | Share of value % | Half-spread earned | Price moves against it | Result | t |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resting order, any trade | 100 | 2.31 | 2.93 | −0.62 | −8.40 |
| … hit by a trade with the last imbalance | 56.0 | 2.43 | 3.20 | −0.77 | −4.89 |
| … hit by a trade against it | 44.0 | 2.16 | 2.60 | −0.44 | −3.68 |
| Follower of a strong imbalance, one minute |  |  |  | 0.41 | 4.32 |
| Fee of a market order |  |  |  | −5.00 |  |
| Fee of a resting order |  |  |  | −2.00 |  |
<!-- /table -->

Whoever follows a strong imbalance at the end of the ten seconds is right on average: the price goes on by 0.41 basis points in the next minute (t = 4.3). But two
market orders cost 10 in fees alone. Whoever waits with a resting order earns the half-spread of 2.31 when somebody trades with him, and ten seconds
later the price has moved 2.93 against him. That is a loss of 0.62 before a fee of 2, in every one of the ten contracts (0.41 to 0.83).

## Who pays

**In the authors' view.** The paper proposes no trade and measures nobody's loss. It says who is exposed: the owner of a
resting order, a standing offer that others can accept before it is withdrawn. Such "limit order traders may avoid being
'picked off' only by lowering the number of submitted orders" (p. 15). The book then becomes thinner, and the next order moves the
price more. The other payer is whoever must sell a large block of shares in a given time (p. 2).

**In the data** it is indeed the owner of the resting order. His loss of 0.62 basis points (t = 8.4) is the gain of those who trade against him, before fees. It is
larger when the trade goes with the flow of the last seconds (0.77) than when it goes against it (0.44). The gain does not stay with the other side either: a
market order pays 5 to the exchange. *Evidence.*

**Why they accept it.** For somebody who has to trade anyway, waiting is the cheaper way: 0.62 and a fee of 2 make 2.62 basis points, against 4.38 for a
market order (a fee of 5 less the same 0.62). That leaves out the times when the price runs away and the order is never filled. Professional dealers pay less or receive a
rebate, and may hedge elsewhere; our data show no names. *Hypothesis.*

**What changed.** Nothing that we can see. The law held in US stocks in 2010, in crypto futures in 2023 and 2026, at different prices, speeds and fees. The paper derives it from
how a book works, not from a mistake of anybody that could be learned from. *That may be why it lasts (hypothesis).*

## What Lean proves

[`OrderFlowImbalance.lean`](OrderFlowImbalance.lean) takes the stylised book of section 2.2: every price level behind the best
one holds the same number of shares *D*, and orders arrive only at the best prices.

1. If the best bid holds *D* shares at the start, it moves by the net number of shares added there, divided by *D* and rounded up (p. 6).
2. The mid-price changes by OFI/(2*D*) ticks with an error below one tick, for any orders in any sequence (equation 1).
3. A regression on such data finds a slope that differs from 1/(2*D*) by at most one over the standard deviation of the OFI, with an R²
   of at least one minus one over the variance of the price changes in ticks.

So such a book must show a slope that falls with depth and, once prices move by several ticks, a good fit. Real books are not like that,
as the unexplained part shows. Nor does the theorem say that orders *cause* prices: here the two are tied by arithmetic.

**Why the law pays nobody.** [`OrderFlowImbalanceOutcome.lean`](OrderFlowImbalanceOutcome.lean): the flow of now forecasts the next price change only as far as the flow
repeats itself. Where it does not, even an exact law forecasts nothing. The measured gain of the follower is less than a twentieth of his two fees. The resting
order would have needed a rebate of 0.62 basis points to come out even. The theorem assumes that the rest of the price change cannot be foreseen from the flow.

## Deviations and limits

- **Another market.** A difference from 65% mixes the market with the years. Only the days of 2023 to 2026 on Bybit show time alone.
- **The journal version was not read**, only its [abstract](https://ideas.repec.org/a/oup/jfinec/v12y2014i1p47-88..html). Tables may differ.
- **The published t-values are ours**: the average of the 50 printed stocks over its standard error. For an R² they start from the
  0.56% that pure chance explains. That is a low bar: what counts is the distance to 65%.
- **The contracts decide the average.** On the development days it ran from 49% for Ethereum, whose price step is 0.055 basis points,
  to 82% for XRP with 2.1. They are the ten with the largest traded value in April 2023, before the first quote file.
- **Few days.** In simulations with as many, the 95% intervals of the depth exponent hold the truth 98% to 99% of the time: too wide.
- **Holes.** Half-hours that touch a minute without any quote are left out: on 17 May 2023 the files have no quotes until 08:46, but
  they do have trades. We skip the paper's filter that drops the 5% of quotes with the widest spreads (p. 26).
- **Known when the design was written**: the US quotes of 2011, the development days and 1 June 2023, on which we chose the effects
  without a published number; and two abstracts. On BitMEX trades explain more than the OFI (Silantyev,
  [2019](https://doi.org/10.1007/s42521-019-00007-w)); in stocks an OFI from several price levels explains more (Cont, Cucuringu and
  Zhang, [2023](https://doi.org/10.1080/14697688.2023.2236159)). A search showed a page on Binance futures; we did not open it.
