# AlphaOnTrial

Write the name exactly like this, in every document. The Python package is called `paperlab`. This repository repeats famous results of quantitative
finance from public data, tests them once on later data, subtracts trading costs, asks who pays, and proves the argument in Lean 4. It is a research
project, not a trading system.

**Language.** Everything in the repository is in English, level B2 to C1. Talk to the owner in Portuguese.

## Where things are

| Path | What it holds |
| --- | --- |
| `papers/<study>/` | one paper: `README.md` (report), `study.toml` (design), `replicate.py` (code), `*.lean` (proofs), `results/` (written by the program) |
| `library/` | the scoreboard, the lessons, the strategies side by side, all theorems, and the final test on reserved days |
| `catalogue/` | papers to do, data sources, fees, hashes of shared tables, and when GitHub received each design and result |
| `src/paperlab/` | shared code: data, statistics, verdicts, order books, pages; `docs/CODE.md` is the map |
| `lean/Common.lean` | facts that several proofs use |
| `docs/STANDARD.md` | how a study is made: read it before you touch one |
| `docs/DATA.md` | which public data exist and under which terms |
| `docs/EXCHANGES.md`, `docs/GLOSSARY.md` | the market behind the order book studies, and the words that all reports use |
| `docs/report/` | the PDF of all studies, its summary of three pages, and the program and texts that make them |
| `tests/` | tests of the shared code and of each study's estimators |

## Commands

```bash
export PYTHONPATH=src
python -m paperlab list               # all studies, the size of their data and the tools they need
python -m paperlab run <study>        # estimates only what the study may see now
python -m paperlab report             # refreshes every generated table and page; --check only compares
python -m paperlab numbers <study>    # lists each number of the text with the result it may come from
python -m paperlab prove <study>      # checks the Lean proofs of one study
python -m pytest -n 4                 # all tests
python rebuild.py                     # rebuilds everything from public data
python docs/report/build.py           # makes both PDFs again; needs pip install -e ".[report]" and node with Playwright
```

## Rules that hold always

1. **The seal.** No number from after a paper's sample is computed, plotted or printed before the design is public. Then
   `python -m paperlab finalize <study>` opens the later data once. A later change to the design or the code is recorded for ever.
2. **Numbers come from files.** Text between `<!-- results -->` or `<!-- table -->` marks is generated; never edit it by hand. Every other number has a
   source in `results/`, in the paper (with its page) or in a linked page.
3. **Words follow the evidence.** "Inconclusive" is not "dead", "holds" means that more than half is left, a coincidence in time is not a cause. Mark
   evidence and hypothesis.
4. **Proofs are general.** No `sorry`, no axiom, no `native_decide`. The report says in plain words what is proved and what is not.
5. **Code behind a result is frozen.** In the folder of a study not even a comment in a `.py`, `.R`, `.m` or `.rs` file may change, because that reopens
   the design. The same is true of `src/paperlab/books.rs`. In the shared Python modules that a study uses, only comment lines and docstrings may change.
   Free to edit: all `.md` and `.lean` files, the tables `[summary]` and `[proof]` of a `study.toml`, and in `src/paperlab/` the modules `__main__`,
   `articles`, `catalogue`, `figures`, `manifest`, `numbers`, `proofs`, `report` and `shelf`.
6. **Reserved days** (`arena.RESERVE`) are read only by the tests in `library/reserve/`, once for each result.
7. **No secrets, no orders.** No key is needed. Never contact a broker or an exchange account. Never commit downloaded data or articles.
8. **People are "they".** A trader, maker or author is never "he" or "she".
9. **The front page is short.** `README.md` holds the question, a few results, who did what, and how to run it. Tables go to `library/SCOREBOARD.md`. By
   choice of the owner it has no byline, no link to the old project and no section on licence or citation.
10. **Say who did the work.** AI agents wrote the code, the reports and the proofs under the direction of the owner. The front page, the PDF and
    `library/PROOFS.md` say so, and it must stay there. "We" is the owner together with these agents. No text may suggest that a human checked something
    unless the owner says that they did.

## Style

Python: type hints, small functions, files under 500 lines, no hidden state. Tests go to `tests/`, documents to `docs/`, nothing new to the root.
Text: it should sound like the person who did the work explaining it to a colleague. The rules are in `docs/STANDARD.md` under "The report". In short:
lead with the finding, use the words of the trade and explain them only in the glossary, one or two numbers in a sentence, paragraphs instead of
labels in bold, a caution once and where it belongs, no praise, no phrase that comes back in every report. Lines of about 150 characters.

## Licences

Code and proofs: Apache License 2.0 (`LICENSE`, `NOTICE`). Texts of the reports and of the PDF: CC BY 4.0 (`docs/LICENSE`). Numbers, tables and charts
made from data of others keep the terms of the providers (`docs/DATA.md`); `report` writes the credit that Binance Vision and Coin Metrics ask for. Put no
licence file and no licence header into `papers/<study>/`: it would change the hash of the design.

## Git

One commit for each file, with a message that says what was done and found. The owner, Davi Samora, is the author of all commits, with no co-author and no
trailer: who did what is said in the texts (rule 10), not in the history. Work on a branch; run the tests, `report --check` and `proofs` before a commit.

Do not rewrite the history without being asked. The commits document that each design was public before its data were opened. It was rewritten once, on 25
December 2026; `docs/STANDARD.md` says what changed. The old trading project is in the history, up to commit `42706b2`.
