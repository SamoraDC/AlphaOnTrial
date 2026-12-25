# What is proved

Every study has two proofs. The first is the argument of the paper: why the strategy should work, and under which assumptions. The second is about the
outcome: the condition that decides between gain and loss, and on which side of it the market was. Together the studies list {{n:listed}} theorems, each with a
sentence in plain words. With all steps in between there are {{n:theorems}} theorems and lemmas in about {{n:lines}} lines.

## What it means that Lean accepts a proof

Lean 4 is a programming language in which mathematics can be written so that a small program checks every step. A theorem is accepted only if its proof has no gap. The
proofs use *mathlib*, the common library of formal mathematics, for integrals, probability and linear algebra. Nothing is assumed beyond the three axioms on which ordinary
mathematics in Lean rests, and a program refuses proofs with gaps (`sorry`), with new axioms, or by trusted computation (`native_decide`).

Lean checks that a statement follows. It cannot check that a statement says something useful, or that a market fulfils its assumptions. So a second
reader looked at every statement with three questions: is this really the argument of the paper, can all assumptions hold together, and do the words say no more than the theorem?

## A complete proof

The best of many worthless rules looks good. How good, at most? If each of *n* rules is worthless, the chance that at least one of them shows a p-value of at most
*a* is at most *n* times *a*, however the rules move together. This is why a search over many rules needs a higher bar. Here is the whole proof as Lean reads it:

{{proof:papers/trading-strategies-151/TradingStrategiesOutcome.lean#luck_of_the_best}}

The first line names the rules (`ι`), their p-values (`p`) and the chance (`μ`). The hypothesis `worthless` says what a worthless rule is. The line after the colon is the
claim. After `:= by` come the steps, and Lean checks each of them.

## Ideas that return in many studies

**Whoever beats the market is paid by the others, to the cent.** For any returns and any portfolios that together hold the market:

{{lean:lean/Common.lean#gain_is_paid_by_the_others}}

**Competition closes a gap down to its cost and no further.** So a well-known effect can stay visible for ever and pay nobody:

{{lean:lean/Common.lean#competition_leaves_the_cost}}

**A forecast can pay exactly when it exceeds the cost at some moments.** How good it is on average does not decide:

{{lean:papers/bitcoin-lead-lag/BitcoinLeadLagOutcome.lean#pays_iff_forecast_beats_cost}}

**Waiting orders earn exactly when the spread earned and the rebate exceed the move against them.** Nothing is assumed about how the two are distributed:

{{lean:papers/realized-spread-term/RealizedSpreadTermOutcome.lean#resting_pays_iff}}

**A rule that leaves the market for most days wins exactly when it keeps a larger share of the premium than of the swings:**

{{lean:papers/turn-of-the-month/TurnOfTheMonthOutcome.lean#rule_wins_iff}}

**Acting on a forecast pays exactly when the foreseen move exceeds the hurdle,** that is, what its user gives up. The hurdle is small for somebody who trades anyway, and
large for everybody else. This theorem explains why one strategy survived and its relatives did not:

{{lean:papers/execution-timing/ExecutionTimingOutcome.lean#the_hurdle_decides}}

## How measured numbers enter

Lean cannot know a measurement. Where a theorem uses one, its file says from which result it comes, and a program compares the two at every check. The general statement always comes first, for
any numbers; the measured ones then show on which side of the condition the market was.

In the chapters that follow, the box *Proved in Lean 4* holds the sentences and, under each of them, the statement as Lean checks it. The names in a statement are
defined in the file that the box links to, where the full proof stands.
