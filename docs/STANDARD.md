# How to write a study

One paper, one directory: `papers/<two-or-three-words>/`. Start with [`papers/momentum`](../papers/momentum), a complete example.
[`papers/publication-decay`](../papers/publication-decay) shows a study with many series.

| File | Content |
| --- | --- |
| `study.toml` | the design: claim, published numbers, sample, data, costs, effects; later the proof |
| `replicate.py` | `effects(study)`, one `Effect` per entry of the design, and optionally `tables(study)` |
| other code | in the authors' language if they published code; `replicate.py` calls it |
| `README.md` | the report |
| `<Module>.lean` | the proof |
| `results/` | written by the program, never by hand |
| `paper/` | a local copy of the article, ignored by git |

## Order of work

1. Read the article. Take the published numbers from its tables, not from an abstract or from memory.
2. Write `study.toml` and `replicate.py`. Run `python -m paperlab run <study>`, which shows only the paper's sample.
3. Compare with the published number. Fix real mistakes. Do not tune: a choice needs a reason that would stand without seeing its effect on the
   result. If something can't be matched, report it.
4. Commit and push the design. Then, and only then, `python -m paperlab finalize <study>` opens the later data. Publish the opened numbers at once,
   before anyone interprets them. As long as the README has a line "TODO after opening", the pages say that the report is being written.
5. Write the report from the results. Prove the theorem. Run `report`, `numbers`, `prove` and the tests. In review, a second AI agent that did not
   write the study checks it against the article and the raw data.

Before step 4, do not compute, plot or print any number from after the sample, not even to check the code. Test code on the paper's own sample or on
simulated data.

Until step 4 the study is *sealed*. `study.visible` and the readers of `paperlab.library` cut every table at the end of the sample, and a run stops
when an effect or a table reaches further. Any change to `study.toml` or to a code file seals the study again, until the new version is pushed and
`finalize` runs once more. Only `[summary]`, `[proof]`, Markdown and Lean files may change freely. After the opening, a change is allowed if it fixes
an error. The program records it, and the report explains it under "Deviations and limits". Commit `results/openings.json` right after an opening. A
change to `src/paperlab` does not seal a study again, but then the results of all studies that use the changed file must be computed again with `run`.

If the numbers of the sample move when the later data are opened, something looked ahead, and the program says so in bold in the report. The reverse
is not true: numbers that stay the same do not prove that nothing looked ahead. If you parse a file yourself and take a mean, a quantile or a
coefficient from it before `visible`, the value is the same whether the study is sealed or open, and nobody notices. The seal is only a safety net. So
pass every table through `visible` before you do anything else with it, date a return by the day on which it is known, and give a program in another
language a file that is already cut.

If anyone saw later results before the design existed, say so in `results/openings.json`:
`{"inherited": true, "opened": "2026-12-23", "effects": ["main_effect"], "note": "in the old project"}`.

## Getting the article

- `python -m paperlab article <DOI>` confirms the reference and lists legal open copies (OpenAlex, NBER, RePEc, universities).
- An AI agent with the Scholar Gateway connector can search articles in Wiley journals from about 1999 on, such as *The Journal of Finance*, passage by
  passage, tables included. Check that a passage has the DOI of the paper.
- Prefer the journal version, because working papers often have another sample and other numbers. Say which version you read.
- SSRN refuses programs. A paper that is only there has to be opened by a person.

## The design

- Choose one main effect, the number the paper is known for, and at most six others: parts of the claim, the two sides of a spread, a tradable
  version, a test of the explanation. Decide on all of them before you open the later data. (If the source is a book that lists strategies and gives
  no result, say so under `no_result`.)
- Write every effect so that a larger number speaks for the paper. `where` names the table and the panel. If "no effect" is not zero, say so, for
  example with `null = 100.0` for an error measured as a percentage of the benchmark's error.
- `fidelity` is `same` (the authors' data or the same source), `similar` (same idea, other construction or provider) or `transfer` (the paper's data
  are not public, so another market or period is used). A transfer has `development = [first, last]`, a short stretch of time for writing the code,
  instead of `in_sample`.
- `published` is the month of the journal issue. If the idea was public long before, say so in the report.
- Costs need a source and must be on the safe side. `net` is the return of the same positions minus their costs, never another version of the
  strategy. If the tradable version is not the main effect, make it an effect of its own with `tradable = true`. Its `net` then decides the answer,
  and a run stops if the effect that decides has none. If the paper proposes no strategy but its result could be traded, test the simplest rule and say
  in the report that the rule is ours. If there is nothing to trade, give no `net`.
- `[figure] block_years` sets the length of the blocks in the figure: 5 years by default, less for short samples.

```toml
[paper]          # title, short, authors, year, journal, journal_short, reference, doi, published = "1993-03", topic
[windows]        # in_sample = ["1965-01", "1989-12"]
[data]           # sources = [...], fidelity, note
[costs]          # whatever replicate.py needs, with the source in a comment
[[effect]]       # id, label, unit, published, published_t, where, main = true, tradable = true, null = 0.0
[proof]          # module, theorems = ["Module.name"], says = ["one plain sentence per theorem"]
[summary]        # after the opening: note, who_pays, kind = "momentum", horizon = "10 seconds", why = "why it worked or failed"
```

The `[summary]` fills the study's line in the [library of strategies](../library/README.md). Each sentence in it must follow from the report.

Topics: `Stock selection`, `Market timing and calendar`, `Market microstructure`, `Crypto`, `Volatility and risk`,
`Bonds, currencies and commodities`, `Portfolio choice`, `Statistical arbitrage`, `The effect of publication`.

## The code

- Public data only. Use the readers in `paperlab.library`, `paperlab.crypto` and `paperlab.books`, or `paperlab.sources.fetch` for any other address.
  Pass everything you read through `study.visible` at once.
- No look-ahead: a position may use only what was known when it was taken. Lag the signal, not the return. Beware of series that are revised or
  estimated on the full sample, of prices that are monthly averages, and of assets that appear in the data because they survived.
- `mean_effect(id, returns, net=...)` covers a mean return. For anything else build an `Effect` whose `estimate` takes a mask over `dates` and returns
  a `stats.Test`, or `None` when the window says nothing. Use the tests of `paperlab.stats`: `mean_test`, `regression`, `ratio_test` for one sum over
  another (errors of two forecasts, a share of something), `sharpe_test`, `sharpe_difference`, and `influence_test` for anything else whose error is a
  sum over dates. Slopes and ratios often depend on a few weeks, such as those of a crisis. `regression` and `ratio_test` allow for that, but a
  formula of your own does not. If the paper needs another test, write it, give `make_test` its degrees of freedom and check it against a reference.
- Overlapping returns and slow predictors, such as a dividend yield or an interest rate, make every standard error too small. Show with simulated data
  like the paper's that a false claim appears about 5% of the time, or use non-overlapping returns.
- Missing values stay missing. Never fill a gap with zero, and never let a day without data count as a day without a return.
- `paperlab.sorts.sides` splits a spread into its long and its short side.
- Keep nothing on the study object (`study.rows = …`). `finalize` estimates twice with the same object, first sealed and then open, and the second
  pass would find the rows of the first. A cache on a function of the module (`lru_cache`) is safe, because the module is loaded again for every pass.
- Keep the whole run under two minutes and 2 GB. Reduce large files day by day with `paperlab.sources.cached(name, make, keep_raw=False)`, which keeps
  their addresses and hashes on record. Put `make` in a file of its own, for example `reduce.py`, and load it with `study.module("reduce")`, so that
  the table is made again whenever that file changes. `make` sees whole files even while the study is sealed, so it may only reduce them row by row or
  day by day. Cut the result with `study.visible`.
- Random numbers need a fixed seed. Two runs must give the same `results.json`.
- Date a return that spans several days, such as that of a three-day holding period, by its last day. Dated by its first day, the last return in the
  sample would contain days from after the sample.
- Do not edit `src/paperlab` for the sake of one study.

## Studies on order books

Studies of market microstructure use the same days, contracts, delays and costs, so that their strategies can be compared. The background that their
reports share is told once, in [EXCHANGES.md](EXCHANGES.md).

- `paperlab.books` has the order books and trades of Bybit in steps of 0.1 second, and `paperlab.tapes` has the trades of Binance with their times.
  The shared calendar (`arena.CALENDAR`) is every 15th day from 2023-01-19 to 2026-12-14, for eight USDT perpetuals, the inverse Bitcoin contract and,
  from 2025-05-08, three spot pairs. The contracts were chosen by criteria from outside this project, before any result was known.
- If the paper's own days are free, they are `in_sample`. Otherwise use `development = ["2023-01-19", "2023-06-08"]`, ten shared days for writing the
  code. The 86 days after them are the test. The readers refuse a second calendar, seven days later (`arena.RESERVE`), which is kept for one last test
  of whatever survives.
- The tools are in `paperlab.arena`: how far ahead a signal sees, how fast it is used up, what a market order or a resting order earns. Read the text
  at the top of that file first. A delay of zero, a signal made from trades, and two contracts whose steps begin at different moments all have traps.
- `yardstick.measure(study, signal, seconds)` asks every signal the same questions on every contract and day. Every study shows the answers in
  `tables(study)`: `horizon_table` (how far it sees), `delay_table` (what a taker keeps), `calendar_table` (does it fade from half-year to half-year?)
  and `contract_table`. The paper's own numbers come first, then these tables.
- An observation is a day, not a trade or a second. Average within a contract and day, then over the contracts, then test the days. A day counts if at
  least half of the contracts have a value. A threshold comes from the four sampled days before that day, never from the day itself.
- An order is worth 10,000 dollars and walks through the book. Most papers subtract the half-spread, but after a strong signal the best price often
  holds only a few dollars. `paperlab.fees` has the fee of each day, with sources (`catalogue/fees.csv`). Where the day of a change is unknown, the
  higher fee counts. One simplification helps the strategy: a turn from long to short is charged as two such orders at the same prices, as if the book
  had filled up again in between. In thin books the second order would pay more, so a small gain there needs a closer look. A loss remains a loss.
- The effect with `net` has at least 0.1 second of delay and pays the fee of a regular client (`yardstick.after_fees`). The best public fee goes into
  a table. Our data don't show the queue, so a resting order gets four answers (`arena.rest`), from the front of the queue to a trade beyond its
  price. If zero lies between them, the answer is that these data can't decide.
- The same days serve many studies, so the design says which results on them its author already knew.

## The report

The report is written for a colleague who trades or does research but has not read the paper. It should sound like the person who did the work explaining
it: what the paper found, what we did, what came out, what surprised us, what we don't trust. Two good examples are
[momentum](../papers/momentum/README.md) and [a backtest without delay](../papers/exploratory-latency/README.md).

The sections have the same names and the same order in every study, so that a reader finds things in the same place. What happens inside them depends on
the study. A section with little to say is short.

1. **Title**: a question or a claim. Under it the citation with DOI, a link to a legal open copy, and a link to the authors' code or a note that none was
   found.
2. **Summary**: the finding and the catch, in a few sentences that somebody can repeat at lunch. Start where this study is interesting.
3. The generated results: leave the two `results` marks in place, the program fills them.
4. **The claim**: what the authors found and why it mattered.
5. **Reproduction**: what was matched, what was not, and why.
6. **After the sample**: what the later data say. Read the verdict together with its interval and its power (the chance to find an effect that is there).
   *Inconclusive* is not *dead*, and a wide interval is a result too. *Holds* means that more than half is left, not that nothing was lost.
7. **Can it be traded?** Costs, capacity, borrowing, the size of the companies. Leave it out if there is nothing to trade.
8. **Who pays**: who is on the other side in the authors' view, with a quote of at most 25 words and its page (if they don't say, write that); what our
   numbers show about it; why these people accept it, whether as a reward for risk, a constraint, a habit or a need to trade; and what changed in the
   market, with dates and sources. A reader must always be able to tell what we measured, what another study found and what is only a guess.
9. **What Lean proves**: the mechanism, why the strategy worked or failed, and what neither theorem shows.
10. **Deviations and limits**: differences from the paper, what was already known, errors that were found, what could overturn the result.

About the numbers:

- Every number comes from the results, from the paper with its place, or from a linked source. Extra tables go into `tables(study)` and appear between
  `<!-- table name -->` and `<!-- /table -->`, or `<!-- table name: Column, Column -->` for some columns.
- One or two numbers in a sentence are enough. The table holds the rest.
- `python -m paperlab numbers <study>` lists the numbers of the text with the results they may come from, except dates, years and plain whole numbers up
  to 12; it doesn't compare signs. Read each line: this is how you find numbers without a source, and sentences that quote the right number for the
  wrong thing.
- Link every source by DOI or stable address, and open it before citing it. Never cite from memory.

About the language:

- Plain, idiomatic English, level B2 to C1. "We" did the work. Contractions are fine now and then.
- Use the words of the trade. They are explained once, in the [glossary](GLOSSARY.md), and not again in brackets in every report.
- Write paragraphs. Bullets are for real lists, such as limits, dated changes or data sources, and bold is for almost nothing.
- Say a caution once, where it belongs, and mean it. Admit errors plainly.
- No fixed phrases that come back in every report. If a sentence would fit into any other study, it is probably not needed here.
- A trader, maker or author is *they*, never *he* or *she*. No praise and no blame: the purpose is to learn, and an effect that lasted is as interesting
  as one that didn't.

When a report has changed, `python docs/report/build.py` makes the [PDF of all studies](report/AlphaOnTrial.pdf) again.

## The proof

A study has two proofs, and the report explains both in words.

The first is the mechanism: the mathematical core of the paper's argument, not a side fact. It is written with the design.

The second is the outcome: why the strategy worked, or what went wrong and why. It is written after the later data are open. A theorem names the
condition that decides between gain and loss, for example that the gain of a round trip must exceed the spread and two fees, or that resting orders
are filled just when the price turns against them. The numbers we measured then show on which side of the condition the market was. Lean can't know a
measurement, so the file says where each one comes from, and `prove` compares it with the results:

```lean
-- measured: delay[Delay, s = 0.1][At mid-prices]
def gain : ℚ := 1.19
```

Write the place as `effect.window.estimate`, `effect.window.net.estimate`, or `table[Column = value][Column]` for a file in `results/` (with `;`
between two conditions if one is not enough to find the row). The mechanism goes under `[proof]` in `study.toml` and the outcome under
`[proof.outcome]`, each with `module`, `theorems` and one plain sentence per theorem in `says`. [`library/PROOFS.md`](../library/PROOFS.md) shows them
all. `lean/Common.lean` has facts for both, such as how many years of data an effect needs and how fast a trader must be.

Arithmetic with measured numbers is not a theorem about a market. So the general statement comes first, and the report says which of its assumptions
the data support and which stay a hypothesis. If the outcome is open, the theorem says what would have to be true, not what is.

- Name the objects as the paper does and explain each hypothesis in a comment. It must be possible for all hypotheses to hold together, because a
  theorem about nothing is not a proof. When in doubt, add an example that satisfies them.
- The conclusion must be what the paper's argument rests on. `x + 0 = x` with economic names is not a study's theorem.
- No `sorry`, no new `axiom`, no `native_decide`. `prove` accepts only theorems stated in the study's own file that rest on the three standard axioms.
  It can't see that a statement is empty or that its hypotheses contradict each other. That is for the review.
- Import the mathlib files you need, not all of `Mathlib`. Start from `papers/momentum/Momentum.lean`. You may use the shared facts in
  `lean/Common.lean`, but they do not count as the study's theorem. Among them are the bias of filled orders and the law that competition closes a gap
  down to its cost and no further.
- Say in the report what the theorem does not show. It never shows that its assumptions hold in a market.

## Rights and safety

- Do not commit articles, raw data or long quotations. Do not get around a paywall, a login or a robot check.
- No keys, no personal data, no orders to a broker, no account at an exchange.
- Yahoo's terms forbid automated collection without permission. Prefer another source. If there is none, say so and keep it to closing prices.

## The history

The order of the commits is part of the method, because it shows that each design was public before its later data were opened. Anybody can set a date
in Git, though, so the commits alone prove little. There is a better witness: GitHub keeps its own log of what was pushed and when (the *Activity*
view of the repository), with its own clock, and the owner of a repository can't edit it. In all 28 studies that were opened only once, this log has
the design online before the result, by 18 minutes in the closest case and 11 and a half hours in the longest.
[`catalogue/pushes.csv`](../catalogue/pushes.csv) lists the two times for each opening. They show the order of publication. They can't show that
nobody looked at the data on their own computer first; for that you have to trust the program, which refuses to open them, and us.

The history was rewritten once, on 25 December 2026. Each commit of this project now changes one file, which is why there are thousands of them, and
names the owner as its author. Older commits, from before the project, may change many files. An old access key and files of other people (books,
articles, prices, tools) were taken out, together with the commits that touched nothing else, and commits named in files were translated into the new
ones. Apart from that, order, dates and contents are those of the original commits. GitHub's log still names the commits from before the rewriting;
the table gives the new ones.
