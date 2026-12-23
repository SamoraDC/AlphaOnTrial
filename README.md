# RustAlgorithmTrading

Quantitative research in Rust: simple investment rules from published papers, tested on data the papers never saw, with
realistic costs and honest statistics. A second implementation in Python, written independently from the same rules,
checks every number.

The repository also holds the building blocks of a trading system (risk limits, order routing, market data). They are
tested, but they are not a running system, and nothing here sends orders by default.

> This is research, not investment advice. Backtests describe the past.

## Results

**Nothing passed.** After the end of each paper's own sample and after trading costs, none of the 14 published effects is
significantly positive, and none of the 9 ETF strategies is approved. The evaluation ran once, on 23 December 2026, with a
protocol that was already public (commit `875fbf2`).

- **The replications work.** Inside the papers' samples most numbers match: value earns 0.38% a month here and 0.40% in the
  paper, the volatility-managed market has an alpha of 4.88% a year against 4.86%. Two do not: low volatility earns 0.32%
  against 1.06%, and long-term reversal earns twice the published number.
- **The effects shrink.** The average monthly effect falls by 59% after the sample, from 0.80% to 0.33%.
  [McLean and Pontiff (2016)](https://doi.org/10.1111/jofi.12365) report 58% after publication.
- **Costs take the rest.** Low P/E and short-term reversal persist before costs. After costs short-term reversal loses
  1.64% a month.
- **Long/short ETF strategies lose money for a retail investor.** Before any cost the best Sharpe ratio is 0.26.
- **The 10-month moving average took less risk**, without a proven gain: worst loss of 15% against 47% for holding the same
  five asset classes, return of 4.7% a year against 5.8%.
- **Absence of proof is not proof of absence.** The power column gives the chance that a real effect would have passed. It
  is low for most rows.

### Papers

Estimates with t-statistics in brackets. "Tradable" is the value-weighted version after trading costs, without borrow
fees.

| Paper | Unit | Published | Replicated in its sample | After the sample, before costs | After the sample, tradable | Effect persists | Survives costs | Power |
|---|---|--:|--:|--:|--:|:-:|:-:|--:|
| Size (SMB) | %/month | +0.27 (+1.7) | +0.26 (+1.4) | +0.05 (+0.4) | +0.01 (+0.1) | no | no | 14% |
| Value (HML) | %/month | +0.40 (+2.9) | +0.38 (+2.4) | +0.23 (+1.2) | +0.18 (+0.9) | no | no | 16% |
| Low P/E | %/month | +0.56 | +0.71 (+4.1) | +0.43 (+3.6) | +0.24 (+1.5) | yes | no | 82% |
| Profitability (RMW) | %/month | +0.25 (+2.9) | +0.27 (+2.6) | +0.15 (+0.8) | +0.12 (+0.6) | no | no | 8% |
| Investment (CMA) | %/month | +0.33 (+4.1) | +0.32 (+3.5) | −0.03 (−0.2) | −0.14 (−0.7) | no | no | 5% |
| Momentum, deciles | %/month | +1.31 (+3.7) | +1.33 (+5.5) | +0.70 (+1.9) | +0.19 (+0.5) | no | no | 40% |
| Momentum factor | %/month | +0.82 (+4.5) | +0.85 (+4.9) | +0.35 (+1.4) | −0.30 (−1.2) | no | no | 3% |
| Long-term reversal | %/month | +0.68 (+2.2) | +1.36 (+3.4) | +0.36 (+1.4) | −0.23 (−0.9) | no | no | 12% |
| Short-term reversal | %/month | – | +2.71 (+10.7) | +1.09 (+4.4) | −1.64 (−6.5) | yes | no | 0% |
| Low volatility | %/month | +1.06 (+3.1) | +0.32 (+1.1) | −0.07 (−0.2) | −0.59 (−1.4) | no | no | 0% |
| Industry momentum | %/month | +0.43 (+4.2) | +0.30 (+1.7) | +0.37 (+1.8) | +0.17 (+0.9) | no | no | 2% |
| Volatility-managed market | alpha, %/year | +4.86 (+3.1) | +4.88 (+2.9) | +1.42 (+0.3) | +1.01 (+0.2) | no | no | 4% |
| Moving-average timing | Sharpe gain | – | +0.10 (+1.0) | +0.11 (+0.5) | +0.10 (+0.5) | no | no | 1% |
| Turn of the month | %/day | – | +0.15 (+7.2) | +0.07 (+2.4) | +0.04 (+1.3) | no | no | 94% |

Power: chance of surviving costs if the effect inside the sample were real. A dash marks a published number that measures
something else.

### ETF strategies

After trading costs, borrow fees and retail financing.

| Strategy | Period | Return | Excess over T-bills | Volatility | Sharpe (95% interval) | Max drawdown | Benchmark Sharpe | Holm p | Power | Verdict |
|---|---|--:|--:|--:|--:|--:|--:|--:|--:|---|
| `trend` | 2010-01 – 2026-11 | −1.9% | −3.0% | 9.0% | −0.34 (−0.80 to +0.14) | −42.2% | – | 1.000 | 7% | not approved |
| `sector_momentum` | 1999-12 – 2026-11 | −1.3% | −2.5% | 12.9% | −0.19 (−0.49 to +0.13) | −57.0% | – | 1.000 | 50% | not approved |
| `country_reversal` | 2002-03 – 2026-11 | −5.2% | −6.7% | 9.8% | −0.68 (−1.05 to −0.30) | −77.0% | – | 1.000 | 0% | not approved |
| `value_minus_growth` | 2000-06 – 2026-11 | −1.4% | −2.7% | 11.4% | −0.24 (−0.64 to +0.13) | −74.5% | – | 1.000 | 6% | not approved |
| `style_mix` | 2010-01 – 2026-11 | −3.2% | −4.7% | 5.1% | −0.92 (−1.40 to −0.44) | −45.5% | – | 1.000 | – | not approved |
| `moving_average` | 2006-12 – 2026-11 | +4.7% | +3.3% | 8.0% | +0.41 (+0.02 to +0.81) | −14.6% | +0.36 | 1.000 | 28% | not approved |
| `volatility_managed` | 2016-01 – 2026-11 | +14.9% | +13.3% | 18.9% | +0.70 (+0.17 to +1.27) | −29.7% | +0.71 | 1.000 | 0% | not approved |
| `turn_of_month` | 1993-03 – 2026-11 | +3.7% | +1.4% | 8.1% | +0.17 (−0.13 to +0.49) | −26.7% | +0.50 | 1.000 | 24% | not approved |
| `fundamental_index` | 2006-01 – 2026-11 | +10.7% | +10.3% | 19.7% | +0.52 (+0.14 to +0.96) | −60.4% | +0.54 | 1.000 | 10% | not approved |

Power: chance of approval if the published effect were real, after costs. Files with every number are in
[`data/research/results`](data/research/results).

## Quick start

Requirements: Rust (the results were computed with 1.97.0), Python 3.12, and `libzmq3-dev` and `pkg-config` for the full
Rust workspace.

```bash
# Python environment
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Research command
cargo build --manifest-path rust/Cargo.toml -p backtest --profile research
alias quant=rust/target/research/quant

# Data: Kenneth French library, Yahoo Finance and FRED. No account needed; 64 files.
python -m src.research.build --download

quant check         # data hashes and exchange calendar
quant papers        # replications inside each paper's own sample
quant strategies    # ETF strategies before their out-of-sample period
quant validate      # how often the tests find something in data without predictability
```

`quant papers --final` and `quant strategies --final` add the period after each sample. They need a clean commit, are
written to `data/research/ledger.jsonl` before anything is shown, and the tests of every distinct result count against the
next one. After a final run, `quant robustness` tries nearby parameters. `quant targets` prints the weights each rule
wants today.

The providers revise their data, so a new download gives slightly different numbers. `data/research/manifest.json`
records the SHA-256 of the files behind the published results. The files themselves are not redistributed.

## How it avoids fooling itself

**No look-ahead by construction.** A strategy never receives the price history. It receives a `View` fixed at one
session, with no method that returns anything later, so code that reads ahead does not compile. A decision at the close
fills at the next open. Tests replace or delete the future and require every past decision and return to stay identical
to the last bit.

**Decided in advance.** Hypotheses, parameters, samples, costs and the approval rule are in
[`protocol.toml`](config/research/protocol.toml), committed before any result. The formulas are in
[`conventions.md`](config/research/conventions.md). Its three amendments answer two adversarial reviews and precede every out-of-sample
number.

**Costs a retail investor pays.** Spreads, borrow fees with sources, margin interest, and no interest on the proceeds of
short sales. Extra runs double every cost and make all borrowing expensive.

**Many tests, one error rate.** Holm correction inside each family, a deflated Sharpe ratio, standard errors that allow
for autocorrelation, and the power of every test beside its verdict: with little power, "not shown" says little.

**Checked twice.** The statistics match `statsmodels`, `scipy`, `arch` or a brute-force count. The Python
implementation, written from the conventions without reading the Rust code, agrees on every return, statistic and
verdict. Bugs are injected on purpose to see whether the tests notice. The second implementation and the two
adversarial reviews are the work of separate AI agents; no person outside the project has reviewed it yet.

**Survivorship.** The paper replications use portfolios of all US stocks since 1926, delisted ones included. The ETF
list contains only funds that exist today, which is a limitation.

## Rules tested

Momentum, mean reversion, value, quality, low volatility and buy-and-hold variants. No machine learning and no fitted
parameters: every number comes from the paper.

| Strategy | Rule | Source |
|---|---|---|
| `trend` | Long ETFs that rose over 12 months, short the others | Moskowitz, Ooi and Pedersen (2012) |
| `sector_momentum` | Long the 3 best sectors of 6 months, short the 3 worst | Moskowitz and Grinblatt (1999) |
| `country_reversal` | Long the 3 worst countries of 36 months, short the 3 best | De Bondt and Thaler (1985) |
| `value_minus_growth` | Long value, short growth | Fama and French (1993) |
| `style_mix` | Average of the four above | |
| `moving_average` | Five asset classes, each held above its 10-month average | Faber (2007) |
| `volatility_managed` | SPY, less of it after turbulent months | Moreira and Muir (2017) |
| `turn_of_month` | SPY only around the turn of the month | Lakonishok and Smidt (1988) |
| `fundamental_index` | Buy and hold an index weighted by fundamentals | Arnott, Hsu and Moore (2005) |

## The rest of the repository

| Part | State |
|---|---|
| `rust/backtest`, `src/research` | Research core described above |
| `rust/risk-manager`, `rust/execution-engine`, `rust/signal-bridge`, `rust/common`, `rust/database` | Audited and corrected libraries. The execution engine asks the risk manager before every order |
| `rust/market-data` | Order book and bar aggregation work; the live feed and message publishing are not implemented and say so |
| `src/backtesting`, `src/strategies`, `src/ml`, `src/simulations` | Older Python engine, corrected. Its strategies have hand-tuned parameters: examples, not evidence |
| `docs/` | Reports dated before December 2026 are historical. The audit withdrew their performance figures |

[`docs/audit/AUDITORIA_QUANTITATIVA.md`](docs/audit/AUDITORIA_QUANTITATIVA.md) (in Portuguese) lists every defect found,
its effect, the correction and the test that guards it.

## Orders and credentials

- With `"paper_trading": true`, the default, the execution engine is a dry run: nothing is sent and nothing is reported
  as filled.
- Real orders need all of: `"paper_trading": false`, the official Alpaca address, and the environment variable
  `ALLOW_LIVE_TRADING` with the phrase in `rust/execution-engine/src/gate.rs`.
- Keys belong in `.env` only (copy [`.env.example`](.env.example)). It is ignored by git. The research core needs no keys.

## Tests

```bash
cargo test --manifest-path rust/Cargo.toml --workspace      # needs PYO3_PYTHON pointing at Python 3.12 or older
cargo test --manifest-path tests/Cargo.toml                 # the same libraries used from outside
QUANT_BIN=rust/target/research/quant python -m pytest -n 4  # default suite; never contacts a broker
```

With `QUANT_BIN` set, `tests/research` builds an invented market, runs the final commands on it and compares Rust with
Python, verdicts included. Tests that need a broker or a running service only run with `RUN_EXTERNAL_TESTS=1`.

## License

GPL-3.0, see [LICENSE](LICENSE).
