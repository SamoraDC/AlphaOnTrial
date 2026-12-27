# The proofs

A proof separates what must be true from what we only measured. That a rule pays only if its forecast exceeds the cost is certain. How large the forecast is in Bitcoin is a measurement.

Each study has two proofs. The first is the argument of the paper: why the strategy should work, and under which assumptions. The second is about the outcome: the condition that decides between gain and loss, and on
which side of it the market was. Together they list {{n:listed}} theorems, each with a sentence in plain words, so you can skip the formulas and read only the sentences. Counting the steps in between there are
{{n:theorems}} theorems and lemmas in about {{n:lines}} lines.

## What it means that Lean accepts a proof

Lean 4 is a programming language in which mathematics can be written so that a small program checks every step. It accepts a theorem only if its proof has no gap. We use *mathlib*, the common
library of formal mathematics, for integrals, probability and linear algebra. Nothing is assumed beyond the three axioms on which ordinary mathematics in Lean rests, and a script refuses proofs with gaps (`sorry`), with new axioms,
or by trusted computation (`native_decide`).

What Lean can’t check is whether a statement says something useful, or whether a market fulfils its assumptions. So a second AI agent went through the statements with three questions: is this really the argument of
the paper, can all assumptions hold together, and do the words say no more than the theorem?

## A complete proof

The best of many worthless rules looks good. How good, at most? If each of *n* rules is worthless, the chance that at least one of them shows a p-value of at most
*a* is at most *n* times *a*, however the rules move together. This is why a search over many rules needs a higher bar. Here is the whole proof as Lean reads it:

{{proof:papers/trading-strategies-151/TradingStrategiesOutcome.lean#luck_of_the_best}}

The first two lines name the rules (`ι`), the chance (`μ`) and the p-values (`p`). The hypothesis `worthless` says what a worthless rule is. The line after the colon is the
claim. After `:= by` come the steps, and Lean checks each of them.

## Ideas that return in many studies

If you beat the market, the others pay for it, to the cent. For any returns and any portfolios that together hold the market:

{{lean:lean/Common.lean#gain_is_paid_by_the_others}}

Competition closes a gap down to its cost and no further. So a well-known effect can stay visible for ever and pay nobody:

{{lean:lean/Common.lean#competition_leaves_the_cost}}

Four more return in the chapters, where you find their statements:

- A forecast can pay exactly when it exceeds the cost at some moments. How good it is on average does not decide ([slow Bitcoin markets](../../../papers/bitcoin-lead-lag/README.md)).
- Resting orders earn on average exactly when the average spread earned and the rebate exceed the average move against them, however the two are distributed ([realized spreads](../../../papers/realized-spread-term/README.md)).
- A rule that leaves the market for most days has the higher Sharpe ratio exactly when, after its costs, it keeps a larger share of the premium than of the swings ([turn of the month](../../../papers/turn-of-the-month/README.md)).
- Acting on a forecast pays exactly when the foreseen move exceeds what its user gives up. This is little for a client who trades anyway, and much for everybody else, which is why one strategy survived and its relatives did
  not ([choosing the moment](../../../papers/execution-timing/README.md)).

“Exactly when” means if, and only if.

## How measured numbers enter

Lean can’t know a measurement. Where a theorem uses one, its file names the result it comes from, and a script compares the two at every check. The general statement always comes first, for any
numbers. The measured ones then show on which side of the condition the market was.

In the chapters that follow, the box *Proved in Lean 4* holds the sentences and, under each of them, the statement as Lean checks it. The names in a statement are defined in the file that the box links to, with the full proof.
