# How to write a study

One paper, one directory: `papers/<two-or-three-words>/`. Read [`papers/momentum`](../papers/momentum) first; it is a
complete example. [`papers/publication-decay`](../papers/publication-decay) shows a study with many series.

| File | Content |
| --- | --- |
| `study.toml` | the design: claim, published numbers, sample, data, costs, effects; later the proof |
| `replicate.py` | `effects(study)`, one `Effect` per entry of the design, and optionally `tables(study)` |
| other code | in the language of the authors when they published code; `replicate.py` calls it |
| `README.md` | the report |
| `<Module>.lean` | the proof |
| `results/` | written by the program, never by hand |
| `paper/` | a local copy of the article, ignored by git |

## Order of work

1. Read the article. Take the published numbers from its tables, not from an abstract or from memory.
2. Write `study.toml` and `replicate.py`. Run `python -m paperlab run <study>`: it shows only the paper's sample.
3. Compare with the published number. Fix real mistakes. Do not tune: a choice needs a reason that would stand without
   seeing its effect on the result. What cannot be matched is reported.
4. Commit and push the design. Then, and only then, `python -m paperlab finalize <study>` opens the later data.
   Publish the opened numbers at once, before anybody interprets them: while the README holds a line "TODO after opening", the pages say that the
   report is being written.
5. Write the report from the results. Prove the theorem. Run `report`, `numbers`, `prove` and the tests. A second reader, who did not
   write the study, checks it against the article and the raw data.

Nobody computes, plots or prints a number from after the sample before step 4, not even to check the code. Test code on
the paper's own sample or on made-up data.

**The seal.** Until step 4 the study is sealed: `study.visible` and the readers of `paperlab.library` cut every table at the end of the sample, and a
run stops when an effect or a table reaches further. Any change to `study.toml` or to a code file seals the study again, until the new version is
pushed and `finalize` runs once more. Only `[summary]`, `[proof]`, Markdown and Lean files may change freely. A change after opening is allowed when
it fixes an error; the program records it and the report explains it under "Deviations and limits". Commit `results/openings.json` right after an
opening. A change to `src/paperlab` does not seal a study again, but the results of all studies that use the changed file must be computed again with
`run`.

If the numbers of the sample move when the later data are opened, the report says so in bold: something looked ahead. The reverse is not true: numbers
that stay the same do not prove that nothing looked ahead. The seal is a safety net, not a proof. If you parse a file yourself and take a mean, a
quantile or a coefficient from it before `visible`, the value is the same whether the study is sealed or open, and nobody notices. So `visible` is the
first thing that happens to every table, a return belongs to the day on which it is known, and a program in another language gets a file that is
already cut.

If somebody saw later results before the design existed, `results/openings.json` says so:
`{"inherited": true, "opened": "2026-12-23", "effects": ["main_effect"], "note": "in the old project"}`.

## Getting the article

- `python -m paperlab article <DOI>` confirms the reference and lists legal open copies (OpenAlex, NBER, RePEc, universities).
- Articles in Wiley journals from about 1999 on, such as *The Journal of Finance*, can be searched passage by passage, tables
  included, with the Scholar Gateway connector when the session has it. Check that a passage has the DOI of the paper.
- **Prefer the journal version.** Working papers often have another sample and other numbers. Say which version was read.
- SSRN refuses programs. A paper that is only there must be opened by a person.

## The design

- **One main effect**, the number the paper is known for, and at most six others: parts of the claim, the two sides of a spread, a version that can be
  traded, a test of the explanation. (If the source is a book that lists strategies and gives no result, the design says so under `no_result`.) Decide
  all of them before opening the later data.
- Write every effect so that **a larger number agrees with the paper**. `where` names the table and the panel. When "no effect" is not zero, say so,
  for example `null = 100.0` for an error measured as a percentage of the benchmark's error.
- `fidelity`: `same` (the authors' data or the same source), `similar` (same idea, other construction or provider),
  `transfer` (the paper's data are not public; another market or period is used). A transfer has
  `development = [first, last]`, a short stretch for writing the code, instead of `in_sample`.
- `published` is the month of the journal issue. If the idea was public long before, say so in the report.
- **Costs** need a source and must be on the safe side. `net` is the return of the same positions minus their costs, never another version of the
  strategy. When the version that can be traded is not the main effect, it is an effect of its own with `tradable = true`, and its `net` decides the
  answer; a run stops if the effect that decides has none. If the paper proposes no strategy, give no `net`.
- `[figure] block_years` sets the blocks of the figure: 5 by default, less for short samples.

```toml
[paper]          # title, short, authors, year, journal, journal_short, reference, doi, published = "1993-03", topic
[windows]        # in_sample = ["1965-01", "1989-12"]
[data]           # sources = [...], fidelity, note
[costs]          # whatever replicate.py needs, with the source in a comment
[[effect]]       # id, label, unit, published, published_t, where, main = true, tradable = true, null = 0.0
[proof]          # module, theorems = ["Module.name"], says = ["one plain sentence per theorem"]
[summary]        # after the opening: note, who_pays, kind = "momentum", horizon = "10 seconds", why = "why it worked or failed"
```

The `[summary]` fills the line of the study in the [library of strategies](../library/README.md). Each sentence must follow from the report.

Topics: `Stock selection`, `Market timing and calendar`, `Market microstructure`, `Crypto`, `Volatility and risk`,
`Bonds, currencies and commodities`, `Portfolio choice`, `Statistical arbitrage`, `The effect of publication`.

## The code

- Public data only. Use the readers in `paperlab.library`, `paperlab.crypto` and `paperlab.books`, or `paperlab.sources.fetch` for another
  address. Everything read goes through `study.visible` at once.
- No look-ahead: a position may use only what was known when it was taken. Lag the signal, not the return. Beware of
  series that are revised or estimated on the full sample, of prices that are monthly averages, and of assets that
  appear in the data because they survived.
- `mean_effect(id, returns, net=...)` covers a mean return. For anything else build an `Effect` whose `estimate` takes a mask over `dates` and returns
  a `stats.Test`, or `None` when the window says nothing. Use the tests of `paperlab.stats`: `mean_test`, `regression`, `ratio_test` for one sum over
  another (errors of two forecasts, a share of something), `sharpe_test`, `sharpe_difference`, `influence_test` for anything else whose error is a sum
  over dates. Slopes and ratios often depend on a few weeks, such as those of a crisis. `regression` and `ratio_test` allow for that; a formula of
  your own does not. If the paper needs another test, write it, give `make_test` its degrees of freedom and check it against a reference.
- **Overlapping returns and slow predictors** (a dividend yield, an interest rate) make every standard error too small. Show with
  made-up data like the paper's that a false claim appears about 5% of the time, or use non-overlapping returns.
- Missing values stay missing. Never fill a gap with zero, and never let a day without data count as a day without a return.
- `paperlab.sorts.sides` splits a spread into its long and its short side.
- Keep nothing on the study object (`study.rows = …`). `finalize` estimates twice with the same object, first sealed and then open, and the second
  pass would find the rows of the first. A cache on a function of the module (`lru_cache`) is safe: the module is loaded anew for every pass.
- Keep the whole run under two minutes and 2 GB. Reduce large files day by day with `paperlab.sources.cached(name, make, keep_raw=False)`,
  which keeps their addresses and hashes on record. Put `make` in a file of its own, for example `reduce.py`, and load it with
  `study.module("reduce")`: the table is made again whenever that file changes. `make` sees whole files, also while the study is
  sealed, so it may only reduce them row by row or day by day. Cut the result with `study.visible`.
- Random numbers need a fixed seed. Two runs must give the same `results.json`.
- A return that spans several days, such as that of a three-day holding period, is dated by its last day. If it were dated by its first, the last one
  in the sample would contain days from after the sample.
- Do not edit `src/paperlab` for one study.

## Studies on order books

All studies of market microstructure use the same days, contracts, delays and costs, so that their strategies can be compared.

- **Data.** `paperlab.books` has the order books and trades of Bybit in steps of 0.1 second, `paperlab.tapes` the trades of Binance with
  their times. The shared calendar is every 15th day from 2023-01-19 to 2026-12-14 (`arena.CALENDAR`), for eight USDT perpetuals, the
  inverse Bitcoin contract and, from 2025-05-08, three spot pairs. The contracts were chosen by criteria from outside this project, before any result was known.
- **Windows.** If the paper's own days are free, they are `in_sample`. Otherwise `development = ["2023-01-19", "2023-06-08"]`, ten shared
  days for writing the code; the 86 days after them are the test. A second calendar, seven days later (`arena.RESERVE`), is refused by
  the readers. It is kept for one last test of whatever survives.
- **The tools** are in `paperlab.arena`: how far a signal sees, how fast it is used up, what an order at the market or a resting order earns. Read the
  text at the top of that file first: a delay of zero, a signal made from trades, and two contracts whose steps begin at different moments all have
  traps.
- **The yardstick.** `yardstick.measure(study, signal, seconds)` asks every signal the same questions on every contract and day. Every study
  shows the answers in `tables(study)`: `horizon_table` (how far it sees), `delay_table` (what a taker keeps), `calendar_table` (half-years: does it
  fade?) and `contract_table`. The paper's own numbers come first; these tables follow.
- **Observations are days**, not trades or seconds: average within a contract and day, then over the contracts, then test the days. A day counts when
  at least half of the contracts have a value. A threshold comes from the four sampled days before that day, never from the day itself.
- **Costs.** An order is worth 10,000 dollars and walks through the book. Most papers subtract half of the spread, but after a strong signal
  the best price often holds only a few dollars. `paperlab.fees` has the fee of each day (`catalogue/fees.csv`), with sources. Where the day of a
  change is unknown, the higher fee counts. One simplification helps the strategy: a turn from long to short is charged as two such orders at the same
  prices, as if the book had filled up again in between. In thin books the second order would pay more, so a small gain there needs a closer look,
  while a loss remains a loss.
- **Can it be traded?** The effect with `net` has at least 0.1 second of delay and the fee of a regular client (`yardstick.after_fees`); the
  best public fee goes into a table. Our data show no queue, so a resting order gets four answers (`arena.rest`), from the front of the
  queue to a trade beyond its price. If zero lies between them, the answer is that these data cannot decide.
- The same days serve many studies. A design says which results on them its author already knew.

## The report

Sections, in this order. Aim at 2,000 to 3,000 words without the tables, in lines of about 150 characters. Every section begins with its
answer. Write for a reader who trades but has not read the paper: a sentence that is clear is worth more than one that is short. When a report has
changed, `python docs/report/build.py` makes the [PDF of all studies](report/AlphaOnTrial.pdf) again.

1. **Title** as a question or a claim. Citation with DOI, link to a legal open copy, link to the authors' code or a note that none was found.
2. **Summary**: four or five sentences without jargon: what the paper found, what we found, what is left, whether it can be traded, who pays.
3. The generated results: leave the two `results` marks in place, the program fills them.
4. **The claim**: what the authors found and why it mattered.
5. **Reproduction**: what was matched, what was not, and why.
6. **After the sample**: what the later data say. Read the verdict together with its interval and its power (the chance to find an effect that is
   there): *inconclusive* is not *dead*, and a wide interval is a result too. *Holds* means that more than half is left, not that nothing was lost.
7. **Can it be traded?** Costs, capacity, borrowing, the size of the companies. Leave it out if no strategy is proposed.
8. **Who pays**, with these parts:
   - *In the authors' view*: who is on the other side and why, with a quote of at most 25 words and its page. If they do not say, write that.
   - *In the data*: what our numbers show about it, such as the two sides of the spread.
   - *Why they accept it*: a reward for risk, a constraint, a habit, a need to trade.
   - *What changed*: dated changes of the market, each with a source. Say which are evidence from the data and which are hypotheses.
     If the effect did not reach the later sample, say why the earlier loser may no longer be there.
9. **What Lean proves**, in words: the mechanism, why the strategy worked or failed, and what neither of them shows.
10. **Deviations and limits**: differences from the paper, what was already known, what could overturn the result.

Rules for the text:

- Every number comes from the results, from the paper with its place, or from a linked source. Extra tables go into `tables(study)`
  and appear between `<!-- table name -->` and `<!-- /table -->`, or `<!-- table name: Column, Column -->` for some columns.
- `python -m paperlab numbers <study>` lists the numbers of the text with the results they may come from, except dates, years and plain whole numbers
  up to 12; it does not compare signs. Read each line: this is how you find numbers without a source, and sentences that quote the right number for
  the wrong thing.
- Link every source by DOI or stable address, and open it before citing it. Never cite from memory.
- Everything is in English, level B2 to C1: short sentences, plain words, no praise. Explain a technical term the first time. A trader, maker or
  author is *they*, never *he* or *she*.
- The purpose is to learn, not to win against the authors. An effect that lasted is as interesting as one that did not.

## The proof

A study has two proofs, and the report explains both in words.

**The mechanism**, written with the design: the mathematical core of the paper's argument, not a side fact.

**The outcome**, written after the later data are open: why the strategy worked, or what went wrong and why. A theorem names the condition
that decides between gain and loss, for example that the gain of a round trip must exceed the spread and two fees, or that waiting orders
are filled just when the price turns against them. The numbers we measured then show on which side of the condition the market was. Lean
cannot know a measurement, so the file says where each one comes from, and `prove` compares it with the results:

```lean
-- measured: delay[Delay, s = 0.1][At mid-prices]
def gain : ℚ := 1.19
```

The place is `effect.window.estimate`, `effect.window.net.estimate`, or `table[Column = value][Column]` for a file in `results/` (with `;` between two
conditions if one is not enough to find the row). The mechanism is entered under `[proof]` in `study.toml`, the outcome under `[proof.outcome]`, each
with `module`, `theorems` and one plain sentence per theorem in `says`. [`library/PROOFS.md`](../library/PROOFS.md) shows them all; `lean/Common.lean`
has facts for both, such as how many years of data an effect needs and how fast a trader must be.

Arithmetic with measured numbers is not a theorem about a market: the general statement comes first, and the report says which of its
assumptions the data support and which stay a hypothesis. If the outcome is open, the theorem says what would have to be true, not what is.

- Name the objects as the paper does and explain each hypothesis in a comment. The hypotheses must be possible together:
  a theorem about nothing is not a proof. When in doubt, add an example that satisfies them.
- The conclusion must be what the paper's argument rests on. `x + 0 = x` with economic names is not a study's theorem.
- No `sorry`, no new `axiom`, no `native_decide`. `prove` accepts only theorems stated in the study's own file that rest on the three
  standard axioms. It cannot see that a statement is empty or that its hypotheses contradict each other: that is for the second reader.
- Import the mathlib files that are needed, not `Mathlib`. Start from `papers/momentum/Momentum.lean`. The shared facts in
  `lean/Common.lean` may be used but do not count as the study's theorem. Among them are the bias of filled orders and the law that
  competition closes a gap down to its cost and no further.
- Say in the report what the theorem does not show: it never shows that its assumptions hold in a market.

## Rights and safety

- Do not commit articles, raw data or long quotations. Do not get around a paywall, a login or a robot check.
- No keys, no personal data, no orders to a broker, no account at an exchange.
- Yahoo's terms forbid automated collection without permission. Prefer another source; if there is none, say so and keep it to closing prices.
