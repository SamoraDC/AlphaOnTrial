# In short

Every year hundreds of papers describe ways to earn money in financial markets. This report asks four questions about {{n:studies}} well-known results.
Can somebody else repeat them from public data? Are they still there in the years after the paper? What is left once trading is paid for? And who loses
the money that the strategy wins?

**Most of the results can be repeated, most of the gains have shrunk since, and almost none of them survives the costs.**

{{chart:three_questions|The verdicts of all studies|The verdicts come from a program that applies the same rules to every study. The data of {{n:repeated:not testable}} papers are not public, so we tested their idea in another market. {{n:costs:not a strategy}} studies propose no strategy, so they have no costs.}}

Who loses the money? Where a gain lasted, the loser has a reason to go on losing: a rule, a limit, a habit, or a need to trade now. Where it went,
nobody is seen to pay any more.

## What lasts and what does not

{{inshort}}

## The one result that survived

Take a client who has to sell within the next minute and uses market orders only. Instead of trading at the end of the minute, they can wait until the
two best queues of the order book lean against them, and trade then. This saves {{v:execution-timing must_trade after_sample net.estimate}} basis points
(hundredths of a percent) on an order of 10,000 dollars, after the book and the fees: about a third of a dollar. A last test on 96 days
that had been kept apart for it gives {{v:final main}}. It is a saving and not a source of income. Somebody who does not have to trade loses {{v:execution-timing|delay|Delay, s=0.1|After regular fees}} basis points a round trip with the same signal,
and adding the signal to an order that waits in the book makes that order worse.

{{chart:final_test|The saving was confirmed on days kept apart for a last test|Gain per order, study against final test; the lines are 95% intervals. Study: 86 days from June 2023 to December 2026, eight contracts of Bybit. Final test: 96 other days of the same years.}}

## Why the others failed

**The forecast is real but smaller than the cost.** This is the rule among fast strategies. The best signals of the order book foresee at most one
and a half basis points, and a round trip costs a regular client twelve to twenty-four.

**The effect fades after the paper.** The average of {{v:publication-decay|groups|Signals=All|Number}} published stock signals earned {{v:publication-decay|groups|Signals=All|In sample %}}% a month in the papers’ samples and
{{v:publication-decay|groups|Signals=All|After publication %}}% after publication, before any cost. Part of that is luck that had to end, and part is probably money that followed the paper.

**The gain sits where money does not fit.** What remains of several stock strategies comes from the smallest companies, from shares that are hard to
sell short, or from one month of the year.

## How far these numbers can be trusted

- **The design came first.** The claim, the data, the costs and every measured effect stood in a public commit before the later data were opened. The
  history of the repository proves the order.
- **The verdicts are not opinions.** One program judges all studies by the same rules.
- **Every number has a source.** A program compares the numbers of the text with the results, and a second reader, who had not written the study, checked
  it against the article and the raw data.
- **The arguments are proved.** Each study has two proofs in Lean 4, a program that accepts a theorem only if every step follows. A proof shows what follows from its
  assumptions. It does not show that a market fulfils them; for that there are the data.

And the limits: the papers are famous, so what became of some of them was known before the designs were written. Many later samples are short, and *cannot be
told* is then the honest answer. The order books come from one exchange for crypto futures and not from the stock markets of the papers. The work was done by AI agents and has not been reviewed by a journal.
