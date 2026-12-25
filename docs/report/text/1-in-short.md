# In short

Every year hundreds of papers describe ways to earn money in financial markets. This report asks four questions about {{n:studies}} well-known results.
Can somebody else repeat them from public data? Are they still there in the years after the paper? What is left once trading is paid for? And who loses
the money that the strategy wins?

**Of the {{n:tested}} results that we could repeat on the paper’s own years, {{n:repeated:reproduced}} came out as published. Most gains look smaller in later data. After
costs, one of {{n:strategies}} strategies clearly shows a gain, {{n:costs:no}} clearly lose, and for the other {{n:costs:not shown}} the data cannot tell.**

{{chart:three_questions|The verdicts of all studies|A program gives the verdicts, by the same rules for every study. For {{n:repeated:not testable}} studies the paper’s own result cannot be repeated: most of their data are not public, and one book prints no results. There we tested the idea in another market. Market making is repeated as the simulation that it is in the paper. {{n:costs:not a strategy}} studies propose no strategy. Of the {{n:later_clear}} effects that are clearly there, {{n:later:decayed}} are clearly smaller than in the paper’s sample, and being there does not mean that they can be traded.}}

Who loses the money? Where a gain lasted, somebody seems to have a reason to go on losing: a rule, a limit, a habit, or a need to trade now. Often this is a
hypothesis and not evidence, and each report says which. Where a gain went, we often find nobody who still pays.

**How to read this report.** Ten minutes: this part. Half an hour: the table [Questions and answers](#3-answers), with the finding of each study in one or two sentences, and
[What the studies teach](#5-lessons). The chapters are for looking things up; each begins with a summary and one table. The [last page](#words) explains the words.

## What lasts and what does not

{{inshort}}

## The one result that survived

An *order book* is the public list of all orders that wait to buy or to sell. Take a client who has to sell within the next minute and uses a *market order*, which trades
at once at the best price that somebody offers. Instead of selling at the end of the minute, they can watch the list and sell when few buyers are left at the best price, because the price then
tends to fall. This saves {{v:execution-timing must_trade after_sample net.estimate}} basis points (hundredths of a percent) on an order of 10,000 dollars after all costs, about a third of a dollar. A
last test on 96 days that had been kept apart for it gives {{v:final main}}.

{{chart:final_test|The saving was confirmed in a last test|Gain per order, study against final test; the lines are 95% intervals. Study: 86 days from June 2023 to December 2026, eight contracts of Bybit. Final test: 96 other days from January 2023 to December 2026. Another study had read prices of seven of them; without these days both answers of this chart stay the same.}}

It is a small saving and not an income:

- Somebody who does not have to trade loses {{v:execution-timing|delay|Delay, s=0.1|After regular fees}} basis points a round trip with the same signal.
- Somebody who can wait with an order of their own saves far more without the signal: {{v:final waiting}} in the last test, in a simulated queue.
- With 400,000 dollars instead of 10,000 only {{v:final large, BTCUSDT}} was left in Bitcoin in the last test. This is barely above zero, and no longer clear without the seven days that another study had read.
- The last test shows that the result does not depend on the chosen days. It cannot show that the saving will last: its days lie between those of the study, and in the study the saving fell
  by {{v:execution-timing fade after_sample estimate}}% of its average a year.

## Why the others failed

**The forecast is real but smaller than the cost.** This is the rule among fast strategies. The best signals of the order book foresee one and a half basis points on average, and the
surest forecasts of one study two and a half. A round trip costs a regular client twelve to twenty-four. A lower fee does not save them: with the best public fee every one of these signals still loses, between {{n:best_fee_low}} and {{n:best_fee_high}} basis points a
round trip.

**The effect is smaller after the paper.** The average of {{v:publication-decay|groups|Signals=All|Number}} published stock signals earned {{v:publication-decay|groups|Signals=All|In sample %}}% a month in the papers’ samples and
{{v:publication-decay|groups|Signals=All|After publication %}}% after publication, before any cost. Part of the fall is luck that had to end, and part is probably money that followed the paper.

**The gain is found where little money fits.** What remains of several stock strategies comes from the smallest companies, from shares that are hard to sell short, or from one month of the year.

## How far these numbers can be trusted

- **The design came first in {{n:opened_once}} of {{n:studies}} studies.** There the claim, the data, the costs and every effect stood in a public commit before the later result was computed. In the other
  {{n:not_blind}}, most of them famous studies on stocks, part of the later result was already known, or the design was corrected after the opening. The tables mark them with a dagger (†). Read them as careful
  repetitions and not as blind tests.
- **The verdicts are not opinions.** One program judges all studies by the same rules.
- **Every number has a source.** Programs write the tables. For each number in the text a program lists the results that it may come from, and a second AI agent, which had not written the study, checked
  it against the results, the raw data, and the article or its open version. Four articles have no free copy: those on [industries](../../../papers/industry-momentum/README.md), the [turn of the month](../../../papers/turn-of-the-month/README.md),
  [holidays](../../../papers/preholiday-returns/README.md) and [choosing the moment](../../../papers/execution-timing/README.md), the one result that survived. There we used abstracts, slides or papers that quote them.
- **The arguments are proved.** Each study has two proofs in Lean 4, a program that accepts a theorem only if every step follows. A proof shows what follows from its assumptions. It does not show that a
  market fulfils them; for that there are the data.

And the limits: the papers are famous, so what became of some of them was known before the designs were written. Many later samples are short, and *cannot be told* is then the honest answer. The order books come
from two crypto exchanges, nearly all of them from Bybit, and not from the stock markets of the papers. The work was done by AI agents, and no journal has reviewed it.
