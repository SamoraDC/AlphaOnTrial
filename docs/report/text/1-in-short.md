# In short

Can somebody else get the number that a famous paper reports? Is the effect still there in the years after it? What remains once the trades are paid for? And who loses the money that the
strategy wins? I put these four questions to {{n:studies}} well-known results of quantitative finance, from stock momentum to signals in the order book. AI agents did the work under my direction, and that
is the “we” in what follows.

**Of the {{n:tested}} results that could be rebuilt on the paper’s own years, {{n:repeated:reproduced}} came out as published. Of the {{n:gains}} gains that could be followed into later years, {{n:gains_smaller}} got smaller, and the
median kept {{n:gains_kept}}%. After trading costs, one of {{n:strategies}} strategies clearly gains, {{n:costs:no}} clearly lose, and for the other {{n:costs:not shown}} the data can’t tell.**

{{chart:three_questions|The verdicts of all studies|A script assigns the verdicts, with the same rules for all studies. In {{n:repeated:not testable}} studies the paper’s own result can’t be rebuilt, because the data aren’t public or, in one case, because the book prints no results. There we tested the idea on crypto markets. Market making is repeated as the simulation that it is in the paper. In {{n:costs:not a strategy}} studies there is nothing to trade. Of the {{n:later_clear}} effects that are clearly there, {{n:later:decayed}} are clearly smaller than in the paper’s sample. Being there doesn’t mean that an effect can be traded.}}

The papers themselves hold up well: most of the numbers that can be rebuilt came out as published, and more than half of the effects are still clearly there. The money is the problem. Where a gain lasted, the
losing side usually seems to have a reason to keep losing, such as a rule, a limit, a habit or a need to trade now. That is often a hypothesis and not evidence. Where a gain went away, we often found nobody who
still pays.

<!-- full -->
You need ten minutes for this part. With half an hour, add the table [Questions and answers](#3-answers), which gives the finding of each study in one or two sentences, and [the lessons](#5-lessons). The
chapters are for looking things up. The [last page](#words) explains the terms.
<!-- /full -->

## The lessons in five lines

{{inshort}}

## The one that survived

Say you have to sell within the next minute, and you will use a market order. You could simply sell when the minute is over. Or you watch the order book, the public list of all orders that wait to buy or to sell, and
sell earlier if few buyers are left at the best price, because the price then tends to fall. On an order of 10,000 dollars this saves {{v:execution-timing must_trade after_sample net.estimate}} basis points
after all costs, about 31 cents. We had kept 96 days apart for one last test of whatever survived, and on those days the saving was {{v:final main}}.

{{chart:final_test|The last test confirmed the saving|Gain per order, study against final test. The lines are 95% intervals. Study: 86 days from June 2023 to December 2026, eight contracts of Bybit. Final test: 96 other days from January 2023 to December 2026. Another study had read prices of seven of them; without these days both answers of this chart stay the same.}}

It is a small saving and not an income. A trader who doesn’t have to trade loses {{v:execution-timing|delay|Delay, s=0.1|After regular fees}} basis points a round trip with the same signal. A client who can
wait with a limit order saves far more without the signal ({{v:final waiting}} in the last test, in a simulated queue). With 400,000 dollars instead of 10,000, only {{v:final large, BTCUSDT}} was left in Bitcoin in the last test, which is
barely above zero and no longer clear without the seven days that another study had read.

The last test shows that the result doesn’t depend on the days we happened to choose. It can’t show that the saving will last, because its days lie between those of the study. In the study the saving fell by
{{v:execution-timing fade after_sample estimate}}% of its average a year.

## Why the others failed

The fast strategies fail on size. Nearly all of their forecasts are real, but the best order book signal is worth {{v:execution-timing|delay|Delay, s=0.1|At mid-prices}} basis points a round trip before costs, and the most confident forecasts in
one study {{v:next-trade-sign|worth|Probability of the model=90% or more|On average, bp}}. A round trip costs a regular client 12 to 24. A lower fee doesn’t save them: even with the best public fee, each of these signals still loses between
{{n:best_fee_low}} and {{n:best_fee_high}} basis points a round trip.

With the slow strategies, the effect is mostly smaller after the paper. The average of {{v:publication-decay|groups|Signals=All|Number}} published stock signals earned {{v:publication-decay|groups|Signals=All|In sample %}}% a month in the papers’ samples and
{{v:publication-decay|groups|Signals=All|After publication %}}% after publication, before any cost. Part of that fall is luck that had to end, and part is probably money that followed the paper. And what remains of several of them sits
where little money fits: in the smallest companies, in shares that are hard to sell short, or in one month of the year.

## How far to trust these numbers

In {{n:opened_once}} of the {{n:studies}} studies the claim, the data, the costs and every effect stood in a public commit before the later result was computed. In the other {{n:not_blind}}, most of them famous stock studies,
part of the later result was already known, or something had to be corrected after the opening. The tables mark them with a dagger (†). Even the {{n:opened_once}} are less than blind, because {{n:shared_days}} of them use the same days of
the same order books, and the later designs knew how the earlier studies had ended.

A script assigns the verdict words, with the same rules for all studies, and scripts write the tables. For the numbers in the text, a script lists the results each one may come from. A second AI agent, which hadn’t
written the study, then checked them against the results, the raw data, and the article or its open version. Four articles have no free copy, those on [industries](../../../papers/industry-momentum/README.md), the
[turn of the month](../../../papers/turn-of-the-month/README.md), [holidays](../../../papers/preholiday-returns/README.md) and [choosing the moment](../../../papers/execution-timing/README.md), which is the one that
survived. There we used abstracts, slides or papers that quote them.

Each study also has two proofs in Lean 4, a program that accepts a theorem only if every step follows. A proof shows what follows from its assumptions. Whether a market fulfils them is a question for the data.

And the limits. The papers are famous, so what became of some of them was known before the designs were written. Many later samples are short, and then “can’t tell” is the honest answer. The order books come
from two crypto exchanges, nearly all of them from Bybit, and not from the stock markets of the papers. No journal has reviewed this work, and no human has checked the interpretation yet.
