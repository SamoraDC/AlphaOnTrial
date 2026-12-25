# Does it pay to buy a price that has just crashed?

Zawadowski, Andor and Kertész (2006), [Short-term market reaction after extreme price changes of liquid
stocks](https://doi.org/10.1080/14697680600699894), *Quantitative Finance* 6(4), 283–295. We read the
[open working paper](https://arxiv.org/abs/cond-mat/0406696) of June 2004; tables and pages below are those of that version, not of the journal. We found no code by
the authors.

> **Resumo.** Em ações da Nasdaq, de 2000 a 2002, o preço subia 1,9% na hora seguinte a uma queda de mais de 4%. Aplicamos a mesma regra aos futuros de
> criptomoedas da Binance. De 2021 a 2026 houve 8.108 dessas quedas e o preço não voltou: em média caiu mais 0,13% na hora seguinte, o que pode ser acaso.
> Quem comprou nos primeiros cinco minutos perdeu 0,38% por operação depois dos custos. Comprar todas as quedas parecia ótimo em 2020 (ganho de 0,91%
> depois dos custos) e deu prejuízo de 0,18% nos anos seguintes: um ano bom não prova uma estratégia. Só nos contratos mais negociados o preço subiu; os 0,27%
> que sobraram ali depois dos custos também podem ser acaso.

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

\* the 95% interval excludes “no effect”.

- Size against the published number: −7% (95% interval −15% to 1%). Another market or period is used, so a difference may come from the market and not from time.

![Rise in the hour after a fall of more than 4% over time](results/effect.svg)

Data: 45576 public files, addresses and hashes in `results/results.json`. The design was public in commit `72256b7` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

The authors collect crashes of liquid US stocks from 2000 to 2002: falls of more than 4% within an hour that are also more than eight times the usual move at that time of the day. In
the next hour the price came back by 1.0% on the NYSE and by 1.9% on Nasdaq (Tables 1 and 2), and after that nothing clear happened. Rises were followed by a smaller fall, 0.56% and
1.49%. The rebound grows with the crash. Whoever bought at the asking price and sold at the bid an hour later kept 1.6% on Nasdaq (Table 8), and still 1.3% when two minutes late.
On the NYSE the spread, the difference between the two prices, widened to six times its usual size and took most of the gain.

## Reproduction

The minute prices of the paper are sold by the NYSE, so its numbers cannot be recomputed. We apply its rule to all futures on coins that Binance has listed against USDT since 2020,
delisted ones included, in candles of five minutes. A contract counts as liquid if it was traded in nine of ten candles and for 10 million dollars a day over the 60 days before. As in
the paper only the first crash of a contract and day counts, and events of all contracts are at least an hour apart; a day is one observation, since crashes come in groups. 2020 served
to write the code, the test begins in 2021. When several contracts crash at the same moment, the most traded one counts, a rule of ours.

In 2020 the direction was the same and the size smaller: 0.50% in the hour after 160 crashes (t = 2.1), and 0.093% after rises, which is nothing. Both intervals include zero. Larger
crashes came back by 0.23% more per percent of the fall, close to the 0.25 of Nasdaq, but with t = 1.7 this may be chance.

Crashes come in waves, and the rule keeps only the first contract of a wave. A buyer of all of them would have earned 0.91% after costs in 2020 (t = 4.3), against 0.19% with the rule
of the paper. We picked this version because it looked good in 2020, so 2020 cannot confirm it. It became an effect of its own before any later day was opened.

## After the sample

*Absent* means: not shown to be above zero, and less than half of the published size. In 8108 crashes on 1807 days from 2021 to November 2026 the price fell on average by another 0.13%
in the next hour. That may be chance (t = −1.7, interval −0.28% to 0.02%), but a rebound of 1.93%, or of a tenth of it, does not fit these data. Larger crashes did not rebound more
(−0.095% per percent, t = −1.8). The average is below zero for each of the paper's nine filters ([`filters.csv`](results/filters.csv)), and also when Bitcoin's move is taken off. After
rises the price fell by 0.14% (t = 3.3): clearly there, but a tenth of the published size and less than the costs below.

**2020 misled us.** Buying every crash had earned 0.91% after costs. Afterwards it lost 0.18% (t = −2.1), and before costs its 0.14% cannot be told from zero:

<!-- table together -->
| Events that count | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| an hour apart, as in the paper | 8108 | 1807 | 8.02 | −0.13 | −0.070 | −0.38 | −5.14 |
| all | 30948 | 1808 | 7.71 | 0.13 | 0.14 | −0.18 | −2.09 |
<!-- /table -->

A t-statistic measures the luck of the days within a year. It knows neither whether the next year will be like it nor that we picked the version for its result. Year by year, with the
rule of the paper:

<!-- table years -->
| Year | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2021 | 428 | 202 | 8.19 | 0.60 | 0.44 | 0.26 | 1.04 |
| 2022 | 623 | 249 | 6.58 | −0.34 | −0.32 | −0.64 | −3.85 |
| 2023 | 1167 | 328 | 5.47 | −0.051 | 0.095 | −0.26 | −2.08 |
| 2024 | 1320 | 336 | 6.53 | −0.17 | −0.16 | −0.48 | −3.10 |
| 2025 | 2010 | 358 | 8.80 | −0.29 | −0.18 | −0.53 | −3.18 |
| 2026 | 2560 | 334 | 9.66 | −0.28 | −0.14 | −0.42 | −2.28 |
<!-- /table -->

In 2021 the price still rose, but a profit after costs is not shown (t = 1.0). Since 2022 the average of the next hour has been below zero in every year. If there was something to
earn, it was gone by then.

## Can it be traded?

No, and the reason is the missing rebound, not the costs or a lack of data. The buyer who comes in the first five minutes lost 0.38% after costs (t = −5.1). Before costs it was 0.070%,
which may be chance (t = −1.0, interval −0.21% to 0.07%). Both trades together cost about 0.31%. Of this, fees are 0.08% until May 2023 and 0.10% since ([fee
table](../../catalogue/fees.csv)); almost all the rest is a spread that we assume to be six times as wide as usual. The verdict stands without that guess, if only just: the fees alone
are more than the best end of the interval. The opposite trade does not pay either, since those 0.070% are less than the fees. By size of the contract:

<!-- table liquidity -->
| Traded a day, dollars | Events | Days | Fall % | Next hour % | Late buyer % | After costs % | t after costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 to 50 million | 5334 | 1511 | 7.83 | −0.18 | −0.070 | −0.41 | −5.29 |
| 50 to 250 million | 2178 | 1223 | 8.58 | −0.26 | −0.29 | −0.56 | −4.20 |
| above 250 million | 596 | 468 | 7.63 | 0.49 | 0.45 | 0.27 | 1.17 |
<!-- /table -->

Only in contracts traded for more than 250 million dollars a day did the price rise, by 0.49%. The late buyer kept 0.27% there after costs, with t = 1.2: that may be chance, and we
looked at three groups to find it.

## Who pays

**In the authors' view.** They only guess, and offer two readings (p. 12). Either traders who follow the chart "simply overreact", and lose when the error is corrected; or nobody can
tell whether the sellers knew something, and a part of the fall is taken back once it is clear that some did not.

**In the data** the buyer who comes at once pays, and what is surely paid are the costs, to the exchange and to those who quote the prices. That this buyer also lost to the sellers is not
shown: the 0.070% may be chance. In the hour that ended with the crash, buyers in a hurry made 46.6% of the traded value instead of the usual 49.7%, so sellers in a hurry weighed more.
In the hour after it the share was back at 49.8% ([`takers.csv`](results/takers.csv)), but the price was not. So sellers did not, on average, sell too cheaply, and buyers got no reward
for their risk within the hour. *Evidence.*

**Why they accept it.** In 2020 buying a crash seemed to pay, and this is easy to remember. Others do not choose: a buying order that waits in the book is filled by the crash. Our data
do not show who the buyers are. *Hypothesis.*

**What changed.** Between US stocks and coins both time and market differ, and our numbers cannot separate them. Within the coins there are four possible sources of the loss since
2020:

- *Luck of the first sample:* likely a part, above all for the version that we picked because 2020 was good. How large a part, one year cannot tell.
- *Costs and rules:* costs are not the reason, since the rebound is missing before them too. Changes of the rules were not studied.
- *Buyers who learned of it:* possible, but candles do not show who trades.
- *Another kind of crash:* the archive has files of 86 contracts for January 2021 and of 906 for November 2026, some of them no longer traded ([list](../../catalogue/futures.csv)). The
  crashes we count grew from 428 in 2021 to 2560 in 2026. A small coin that falls by 8% within an hour may do so for a reason that stays, while the paper took the most liquid stocks.
  *Hypothesis*, and only half supported: the most traded contracts did best, but the middle group did no better than the smallest.

## What Lean proves

[`IntradayCrash.lean`](IntradayCrash.lean) says what the slope of the rebound measures. If a move is news, which stays, plus pressure, which passes, and the two are not correlated,
the slope is the share of pressure in the variance of the moves: 0.25 would mean that a quarter of it is pressure. Second: buyers who dislike risk, with equal costs and the same
view of the risk, together take over what others must sell exactly when the price is expected to come back by their cost plus a reward, which grows with the amount and the
variance, both highest in a crash, and shrinks with every further buyer. Third: if the same part of every fall is expected to come back, the average rebound of any filter that uses
only what is known at minute 0 is that part of its average fall. This would explain why the paper's nine filters lie close to a line (Figure 2). A filter pays if its average fall
exceeds its average cost divided by the part. Nothing here shows that a real crash is news plus pressure. Among moves picked for their size the two are related, so only the
assumption of the third theorem carries the slope over.

**What went wrong.** [`IntradayCrashOutcome.lean`](IntradayCrashOutcome.lean): buying pays exactly when a larger part of the fall comes back than the cost divided by the fall, all
on average. With a fall of 8.0% and costs of 0.31% about a twenty-fifth would have been enough (roughly: costs are averaged over days, falls over crashes); the paper had found a
quarter on Nasdaq, we measured slightly less than nothing. If the same part of every fall is expected and it is not above zero, no choice of falls helps. That is not shown: our
average has an error, and the part may differ between contracts.

**Could a better choice pay?** Exactly when the buyer can recognise, at the purchase, crashes whose expected rise exceeds the expected cost. Our only candidate is the most traded
contracts: 5.9% of the fall came back, 2.4% was needed, but t = 1.2.

## Deviations and limits

- **Another market**, open day and night: the paper's rules about opening and closing hours do not apply. We compare with Nasdaq, which like Binance has no single specialist who sets
  the prices.
- **Five minutes instead of one.** Minute 0 is the end of the first five-minute candle that completes the crash, up to five minutes later than in the paper. The late buyer pays the
  average price of the next five minutes instead of the asking price after two.
- **The slope** is a regression over single crashes. The paper fits a line through the averages of its nine filters.
- **No bid and ask.** We charge every trade the fee of the day and half of a spread six times as wide as usual, as the paper saw on the NYSE; on Nasdaq it saw no change. The usual
  spread is taken as one price step and one basis point (0.01%). In a real crash the book may be thinner. Funding, the payment between buyers and sellers of a future every few hours,
  is paid or received when it falls due within the hour.
- **Bitcoin instead of an index**, and without a beta: we subtract its whole return and leave out the crashes of Bitcoin itself.
- **"Usual move"** is the average absolute move over an hour at that time of the day; the paper may use a standard deviation. It leaves out stocks below 10 dollars, whose price steps
  are coarse; we keep such contracts and charge them their step.
- **Known when the design was written:** the author, an AI model, knows from its training that rebounds in coins after forced sales are often described and that coins crashed several
  times after 2020. Our studies of [Bitcoin](../bitcoin-momentum) and [order books](../order-flow-imbalance) had been opened; they do not look at crashes. Nothing after 2020 had been
  computed for this rule.
- **Changed by the second reader, before any later data were opened:** funding was added to the costs; Bitcoin's own crashes no longer count against Bitcoin; a price from before a
  pause of the exchange no longer makes a crash; a contract that ends right after its crash is sold at its last price instead of being lost.
