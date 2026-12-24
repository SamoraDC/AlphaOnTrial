# Published results, later data

Famous results of quantitative finance, reproduced from public data and then tested on the years after the paper. The aim
is not to knock papers down. It is to learn what works, where, for how long, and who pays for it.

> **Em português.** Cada pasta em `papers/` refaz um artigo publicado: reproduz o número do autor na amostra dele, mede
> o mesmo efeito nos anos seguintes, calcula quanto sobrou (*alpha decay*), desconta custos, explica quem perde
> dinheiro do outro lado e prova em Lean a matemática do argumento. Os relatórios são em inglês, com um resumo em
> português no começo.

## Scoreboard

<!-- results: written by `python -m paperlab report`, do not edit -->
**2 studies.** Reproduction: reproduced 2. After the sample: holds 1, inconclusive 1. Tradable after costs: no 1, not a strategy 1.

### Do published effects last?

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Decay of published stock signals](papers/publication-decay/README.md) | McLean and Pontiff (2016), JF | % of its in-sample return | 57.9 | 48.5 | 59.2 (5.0) | 122% | n/a | holds |

Who pays:

- **Decay of published stock signals**: Mostly holders of overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side.

### Stock selection

| Study | Paper | Unit | Published | Ours, in sample | After the sample (t) | Left | After costs (t) | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Momentum](papers/momentum/README.md) | Jegadeesh and Titman (1993), JF | % per month | 1.31 | 1.33 | 0.70 (1.9) | 53% | 0.19 (0.5) | inconclusive |

Who pays:

- **Momentum**: Holders of past losers and people who sell winners early, most likely because they do not want to admit a loss; followers of the rule pay in crashes such as 2009.
<!-- /results -->

## How a study works

1. **Design first.** `study.toml` fixes the claim, the published number and its place in the paper, the sample, the data,
   the costs and every effect to be measured. The code can only see the paper's own sample.
2. **Reproduction.** Our number in the paper's sample against the published one.
3. **The design becomes public.** Only when it is in a commit on the remote branch does `paperlab finalize` open the later
   years. The commit and the hash of the design are recorded in `results/openings.json`; a later change of the code adds
   another record.
4. **Later data.** The same estimate after the sample, split at the publication date, with trading costs where the paper
   proposes a strategy.
5. **Verdict by rule.** The same code judges every study. Nobody writes a verdict by hand.
6. **Who pays.** The authors' explanation of who is on the other side and why, what the data say about it, and what
   changed in the market since. Evidence and hypothesis are marked as such.
7. **Proof.** A theorem in Lean 4 with mathlib that captures the mathematical core of the argument. A theorem shows that
   a mechanism follows from its assumptions; it cannot show that the assumptions hold in a market.

### Verdicts

| Question | Answers |
| --- | --- |
| Reproduction | **reproduced**: same sign, between 75% and 133% of the published size, and significant if the paper's number was. **partly**: same sign, but only one of the two. **not reproduced**. **not testable**: the paper's data are not public. |
| After the sample | Is the effect still above zero (95% interval)? Is it smaller than in the sample (one-sided 5%)? **holds**: yes, no. **decayed**: yes, yes. **vanished**: no, yes. **inconclusive**: no, no. **reversed**: below zero. |
| Tradable after costs | Whether the version after trading costs was above zero after the sample. |

Standard errors allow for autocorrelation (Newey–West). *Left* is the later effect as a share of the effect in our own
reproduction; every report gives its interval, the half-life, the most likely break and the power of the test.

## Running it

```bash
pip install -e ".[dev]"
python -m paperlab run publication-decay     # downloads the data once, then estimates
python -m paperlab report                    # rewrites every table from results.json
python -m paperlab proofs                    # needs Lean: https://lean-lang.org/install
python -m pytest -n 4
```

Data and articles are not in the repository: they belong to their publishers. The code downloads the public files, and
`results/results.json` keeps the address, date and hash of each one.

## What this is not

- Not investment advice, and not a trading system.
- Not blind: these papers are famous, and what happened to many of them later was already known when the designs were
  written. Fixing the design in public first limits tuning; it does not erase that knowledge.
- Not peer review: studies, reviews and proofs were written by AI agents under the direction of the owner of the
  repository. Lean checks the proofs; nobody but the reader has checked the interpretation.

The trading project that used to live here is in [`legacy/`](legacy/README.md).
