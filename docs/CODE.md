# How the code fits together

Each study brings its own design, its own estimators and its own proofs. Everything else is shared: the readers of the data, the statistics, the rules
that give a verdict, and the program that writes the pages. That way a verdict means the same in every report.

```mermaid
flowchart LR
  design["study.toml<br/>claim, years of the paper, costs"] --> seal
  code["replicate.py<br/>the estimators"] --> seal
  data[("public data<br/>kept once, with a hash")] --> seal
  seal{"study.py<br/>is the design public?"}
  seal -- "no: only the paper's years" --> results["results.json"]
  seal -- "yes: the later years too" --> results
  results --> rules["decay.py<br/>verdict by rule"]
  rules --> pages["reports, scoreboard,<br/>library, PDF"]
  lean["two Lean proofs"] -- "measured numbers are<br/>compared with the results" --> pages
```

## Where to start reading

Begin with [`papers/momentum/replicate.py`](../papers/momentum/replicate.py). It's 54 lines long and shows what a study has to say for itself. Then
read [`study.py`](../src/paperlab/study.py), which runs a study and guards the later data, and [`decay.py`](../src/paperlab/decay.py), which turns two
estimates into a verdict. If you care about standard errors, [`stats.py`](../src/paperlab/stats.py) says which ones we use and why.

For order books, start with [`books.rs`](../src/paperlab/books.rs). This Rust program replays the messages of the exchange, about ten a second, and
writes the state of the book at the end of each step of 0.1 seconds, never a later one. [`arena.py`](../src/paperlab/arena.py) then asks what a signal
earns after a delay, after the spread and after fees.

## The shared modules

| Job | Modules |
| --- | --- |
| Run a study and guard its later data | `study` (the seal, the windows, the results), `sources` (downloads, hashes, and the limit on what a sealed study can read) |
| Judge it | `stats` (standard errors that allow for observations related in time), `panel` (regressions with fixed effects), `decay` (what is left, and the verdict) |
| Read daily and monthly data | `library` (French, AQR, Goyal, FRED and others), `sorts` (portfolios sorted on a signal) |
| Read crypto data | `crypto` (archives of Binance and Bybit), `candles`, `funding`, `tapes` (market orders), `fees` (what a client paid on a given day) |
| Replay order books | `books` with `books.rs` (messages to tables), `arena` (signals and resting orders), `yardstick` (the same tables for each of these studies) |
| Trade many contracts at a time | `board` (all USDT futures on one grid, delisted ones included), `ledger` (thousands of files as one line), `crew` (several processors) |
| Write and check the pages | `report`, `shelf` (the library), `catalogue`, `figures`, `numbers` (where a number in the text comes from), `proofs` (Lean), `manifest` (hashes) |

Many of the [tests](../tests) plant a known effect in simulated data and check that the estimators find it. Others make sure that code which looks
ahead is caught. And a table can't drift away from its result: `python -m paperlab report --check` runs with each push and fails when one of them is
old.

The code behind a result is frozen. Its hash is stored with the result, so a change in a study, or in a shared module that it uses, means running it
again. That's also why a few unused imports are still there: taking them out would change the hash of finished studies.
