# AlphaOnTrial

[![CI](https://github.com/SamoraDC/AlphaOnTrial/actions/workflows/ci.yml/badge.svg)](https://github.com/SamoraDC/AlphaOnTrial/actions/workflows/ci.yml)

Most backtests look good. I wanted to know what is left of the famous ones when somebody else rebuilds them from public data, runs them on years the
paper never used, and pays for the trades.

So I put 39 published results on trial, from stock momentum to order book signals. **Of the 17 gains that could be followed into later years, 16 got
smaller, and the median kept 46%. After trading costs, one of 36 strategies clearly gains, 16 clearly lose, and for 19 the data can't tell.**

![The verdicts of all studies in three bars: does the result reproduce, is it there in later data, does it pay after trading costs](docs/report/three_questions.svg)

*Only 23 papers could be replicated on their own years. For the other 16, mostly because their data aren't public, the idea was tested on crypto futures
instead. That is another market, and a failure there says little against the paper.*

**[Summary, 3 pages (PDF)](docs/report/AlphaOnTrial-in-short.pdf) · [All 39 results](library/SCOREBOARD.md) · [The lessons](library/README.md) ·
[Full report (PDF)](docs/report/AlphaOnTrial.pdf)**

## Four results to start with

**[A backtest without delay gets better while the market gets worse.](papers/exploratory-latency/README.md)** Buying on one crypto exchange right after
another one has moved made 1.43 basis points an order on paper in April 2023, and 3.22 in late 2026. Over the same time, the share of orders that still
got the price they had seen fell from 41% to 4%. The better the backtest looked, the less of it anyone could have earned.

**[Random numbers can beat a published improvement.](papers/integrated-cross-ofi/README.md)** The order flow of other stocks is said to add 27 points of
R² to a one-minute forecast. In our replication on crypto futures, random numbers in its place add 36 to 38, because the comparison fits its two models
with different methods. With one method for both, the extra order flow makes the forecast worse.

**Order books do predict the next move, and acting on it costs too much.** Ten of these eleven signals gain something when you trade a tenth of a second
later. The best one makes $1.48 on $10,000. Getting in and out again costs a regular client of the exchange $22.43.

![Gain of each order book signal per round trip next to the cost of the same round trip](docs/report/signal_and_cost.svg)

*Averages of eight contracts. Most of the light orange bar comes from two thinly traded coins. In Bitcoin the book costs next to nothing, and there the
signal from ten levels of the book still loses 10.6 basis points a round trip, nearly all of it fees. Data: Bybit and
[Binance Vision](https://data.binance.vision/), [on their terms](docs/DATA.md).*

**[The one that survived is a saving.](papers/execution-timing/README.md)** A client who has to send a market order within the next minute saves 31 cents
on $10,000 by letting the order book pick the moment. On 96 other days of the same years, set aside for one last test, it was 30 cents. The saving seems
to be shrinking, and a client who can wait with a limit order saves more than ten times as much without the signal, at least in a simulated queue.

Each report also has to say who pays. If a strategy wins, somebody loses, and if nobody can name the loser, doubt the gain first.

## How it was made

I decided what to ask, which fields to cover and what each study has to deliver: the replication, a test out of sample, the costs, an answer to "who
pays?", and a proof. AI agents working under my direction wrote the code, the reports and the proofs. That is the "we" in the reports.

Agents are fast, and they make mistakes. The setup is there to catch them:

- The code can't read anything after the paper's sample until the design of the study is in a public commit. In 28 of the 39 studies the design was
  public before the result on later data had been computed, and [GitHub's own push log](docs/STANDARD.md#the-history) confirms the order. That is less
  than blind: the papers are famous, and 13 of the 28 share the same days of the same order books.
- Code gives the verdicts, by [the same rules](library/SCOREBOARD.md#what-the-verdicts-mean) for every study, and each push compares all tables with the
  results.
- A second agent went over each study with the paper and the raw data. In one study the signal had seen trades from after the decision; once that was
  fixed, "reproduced" became "partly". In another, wrong standard errors had made 64 signals look alive. Now it's 43.
- The core of each argument is a theorem, and Lean 4 has checked every step of its proof. One of them:

```lean
theorem noise_alone [Nonempty Contract] {cost : Contract → ℝ} (fees : ∀ i, 0 < cost i) (sum : ℝ) :
    ∃ (N : ℕ) (step : Contract → ℕ → ℝ), sum ≤ best step (fun _ => 0) N ∧ best step cost N = 0
```

In words: whatever the fees, there is a market in which a backtest without costs earns any sum you name, and nobody can earn a cent after them.
[The other theorems](library/PROOFS.md) are listed with one sentence each.

One thing is still missing. No human has checked the interpretation yet, and no journal has reviewed it. If a conclusion looks wrong to you, please open
an issue.

## See it run

With Python 3.12 or later:

```bash
git clone https://github.com/SamoraDC/AlphaOnTrial && cd AlphaOnTrial
python3 -m venv .venv && source .venv/bin/activate     # on Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python -m paperlab run momentum
```

This downloads two small files from Kenneth French's data library and prints the paper's number next to ours, within a few seconds:

```
winners_minus_losers [% per month] published 1.31
  in_sample          1965-01-31 to 1989-12-31       1.33 (5.3)*  n=300
  after_sample       1990-01-31 to 2026-10-31         0.70 (1.9)  n=442
```

`python -m paperlab list` shows the other studies and how much each of them downloads. `python -m paperlab report --check` compares every published table
with the results, and `python -m pytest -n 4` runs the tests. `python -m paperlab proofs` checks the theorems; it needs
[Lean](https://lean-lang.org/install) and takes about four minutes on GitHub's machines.

To repeat everything, `python rebuild.py` downloads about 150 GB of public data, reduces them day by day and compares every number with the published one.
It also needs Rust, 40 GB of disk and patience, and for three of the studies R or Octave.

## Where things are

| Folder | What is in it |
| --- | --- |
| [`papers/`](papers) | one folder per study: report, design, code, proofs, results |
| [`library/`](library/README.md) | the scoreboard, the lessons, the theorems in words, the final test |
| [`src/paperlab/`](src/paperlab) | the shared code: data, statistics, verdicts, the replay of order books in Rust ([a map](docs/CODE.md)) |
| [`docs/`](docs/STANDARD.md) | how a study is made, [which free data can be trusted](docs/DATA.md), [the market behind the order book studies](docs/EXCHANGES.md), a [glossary](docs/GLOSSARY.md) |
| [`catalogue/`](catalogue/README.md) | 280 papers that public data can test, the fees of the exchanges, the push times |

## Limits

"Replicated" can be a big word. In four of the 16 cases the monthly returns are the authors' own file, in four others somebody else had already sorted the
stocks, and one is a simulation run again. The other seven start from prices, quotes or an index.

The 16 losses aren't 16 independent results either. Twelve come from the same days on the same exchange, and they say two things: a signal worth about
one basis point at best can't pay the fees of a regular client, and a limit order at the end of the queue loses to the trades that fill it even before
fees. In some of these studies the authors propose no trade, and the rule is ours.

Nothing here is investment advice.
