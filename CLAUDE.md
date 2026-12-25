# AlphaOnTrial

Write the name exactly like this, in every document. The Python package is called `paperlab`. This repository repeats famous results of quantitative finance from public data, tests them
once on later data, subtracts trading costs, asks who pays, and proves the argument in Lean 4. It is a research project, not a trading system.

**Language.** Everything in the repository is in English, level B2 to C1: short sentences, plain words. Talk to the owner in Portuguese.

## Where things are

| Path | What it holds |
| --- | --- |
| `papers/<study>/` | one paper: `README.md` (report), `study.toml` (design), `replicate.py` (code), `*.lean` (proofs), `results/` (written by the program) |
| `library/` | the strategies side by side, the lessons, all theorems, and the final test on reserved days |
| `catalogue/` | papers to do, data sources, fees, hashes of shared tables |
| `src/paperlab/` | shared code: data, statistics, verdicts, order books, pages |
| `lean/Common.lean` | facts that several proofs use |
| `docs/STANDARD.md` | how a study is made: read it before you touch one |
| `docs/DATA.md` | which public data exist and under which terms |
| `docs/report/` | the PDF that sums up all studies, and the program and texts that make it |
| `tests/` | tests of the shared code and of each study's estimators |

## Commands

```bash
export PYTHONPATH=src
python -m paperlab run <study>        # estimates only what the study may see now
python -m paperlab report             # refreshes every generated table and page; --check only compares
python -m paperlab numbers <study>    # lists each number of the text with the result it may come from
python -m paperlab prove <study>      # checks the Lean proofs of one study
python -m pytest -n 4                 # all tests
python rebuild.py                     # rebuilds everything from public data
python docs/report/build.py           # makes the PDF again; needs pip install -e ".[report]" and node with Playwright
```

## Rules that hold always

1. **The seal.** No number from after a paper's sample is computed, plotted or printed before the design is public. Then
   `python -m paperlab finalize <study>` opens the later data once. A later change to the design or the code is recorded for ever.
2. **Numbers come from files.** Text between `<!-- results -->` or `<!-- table -->` marks is generated; never edit it by hand. Every other number has a
   source in `results/`, in the paper (with its page) or in a linked page.
3. **Words follow the evidence.** "Inconclusive" is not "dead", "holds" means that more than half is left, a coincidence in time is not a cause. Mark
   evidence and hypothesis.
4. **Proofs are general.** No `sorry`, no axiom, no `native_decide`. The report says in plain words what is proved and what is not.
5. **Shared code is frozen where studies depend on it.** A change in `src/paperlab` can force every study to be computed again; `report.py`, `shelf.py`,
   `figures.py`, `catalogue.py`, `manifest.py` and `proofs.py` may change freely.
6. **Reserved days** (`arena.RESERVE`) are read only by the tests in `library/reserve/`, once for each result.
7. **No secrets, no orders.** No key is needed. Never contact a broker or an exchange account. Never commit downloaded data or articles.
8. **People are "they".** A trader, maker or author is never "he" or "she".

## Style

Python: type hints, small functions, files under 500 lines, no hidden state. Tests go to `tests/`, documents to `docs/`, nothing new to the root.
Text: lines of about 150 characters, every section begins with its answer, no praise, technical terms explained once.

## Licences

Code and proofs: Apache License 2.0 (`LICENSE`, `NOTICE`). Texts of the reports and of the PDF: CC BY 4.0 (`docs/LICENSE`). Numbers, tables and charts
made from data of others keep the terms of the providers (`docs/DATA.md`); `report` writes the credit that Binance Vision and Coin Metrics ask for. Put no
licence file and no licence header into `papers/<study>/`: it would change the hash of the design.

## Git

The owner, Davi Samora, is the only author. No co-author, no mark of a tool and no link to a session in any commit. One commit for each file, with a
message that says what was done and found. Work on a branch; run the tests, `report --check` and `proofs` before a commit.

The history was written again on 25 December 2026, for these two rules and to take out files of other people: books, articles, prices, tools. Order,
dates and contents stayed the same, except for those files and the commits that touched nothing else, for an old access key that was removed, and for
commits named in files, which were translated into the new ones. The commits from before this project were not split. Do not do it again without being
asked: the commits document that each design was public before its data were opened. The old trading project is in the history, up to commit
`42706b2`.
