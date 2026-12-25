# Does it pay to borrow and buy calm stocks?

Frazzini and Pedersen (2014), [Betting against beta](https://doi.org/10.1016/j.jfineco.2013.10.005), *Journal of Financial Economics* 111(1),
1–25: [open copy of the journal version](https://research-api.cbs.dk/ws/portalfiles/portal/60082899/lasse_heje_pedersen_et_al_betting_against_beta_publishersversion.pdf);
Tables B1 to B9 are in the [authors' version of May 2013](https://pages.stern.nyu.edu/~lpederse/papers/BettingAgainstBeta.pdf). We found no code of
theirs, but we use [the factor that they publish](https://www.aqr.com/Insights/Datasets/Betting-Against-Beta-Equity-Factors-Monthly).

> **Resumo.** Ações calmas, que balançam menos que o mercado, rendem quase o mesmo que as agitadas. O artigo compra as calmas com dinheiro
> emprestado, vende as agitadas e ganha 0,70% ao mês; o arquivo atualizado dos autores dá 0,68%. Depois da amostra (2012–2026) o ganho foi de
> 0,50% ao mês antes de custos: não morreu, mas não dá para saber se encolheu. Lucro para quem opera não está demonstrado: com o custo médio
> de 1968 a 2017 a versão do artigo fica em −0,14%, e a versão com peso pelo tamanho das empresas fica em 0,36%, valor que ainda pode ser
> sorte. Quem paga é quem quer ganhar mais que o mercado, não pode ou não quer tomar emprestado e por isso aceita ações agitadas que rendem
> pouco para o risco que têm.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **still positive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 1926-01 to 2012-03 | 1930-12 to 2012-03 | 2012-04 to 2026-10 | 2012-04 to 2014-01 | 2014-02 to 2026-10 |
| **Betting against beta, US stocks**, % per month | 0.70 (7.1)\* | 0.68 (3.7)\* | 0.50 (2.9)\* | 1.23 (8.4)\* | 0.39 (2.3)\* |
| … the same after trading costs |  | 0.042 (0.2) | −0.14 (−0.8) | 0.60 (4.1)\* | −0.24 (−1.4) |
| The same, beyond market, size, value and momentum, % per month | 0.55 (5.6)\* | 0.54 (3.4)\* | 0.46 (2.0) |  | 0.38 (1.5) |
| The same outside the US, % per month (data 1987-02 to 2026-10) | 0.64 (4.7)\* | 0.76 (3.1)\* | 0.77 (3.7)\* | 1.12 (4.0)\* | 0.72 (3.2)\* |
| The same in the US with stocks weighted by size, % per month (data 1963-07 to 2026-10) | 0.51 (5.2)\* | 0.34 (2.0) | 0.48 (1.7) | 0.79 (2.5) | 0.44 (1.4) |
| … the same after trading costs |  | 0.22 (1.3) | 0.36 (1.3) | 0.67 (2.2) | 0.32 (1.0) |
| Low-beta stocks leveraged to the risk of the market, minus the market, % per month (data 1963-07 to 2026-10) |  | 0.25 (2.6)\* | 0.23 (1.2) | 0.29 (1.4) | 0.22 (1.0) |
| Loss of the US factor when the TED spread rises by one point, % per month (data 1986-02 to 2021-12) | 1.90 (2.6)\* | 1.88 (1.6) | 6.39 (1.1) |  | 6.30 (1.1) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **74%** of the effect in the sample (95% interval 21% to 193%). The drop is 0.18 (t = 0.71, p = 0.24).
- Half-life, if it decayed exponentially from the end of the sample: 15.6 years (95% interval 2.10 to never).
- What these data can show: an unchanged effect would come out above zero with probability 95%; the smallest effect found with 80% is 0.52. The loss of half of it would show as a drop with probability 37%, and as *decayed* less often, since it must also stay above zero.
- Most likely single break: 1957-07, from 0.32 to 0.78, p = 0.68 (searched from 1935-10 to 2022-01).

![Betting against beta, US stocks over time](results/effect.svg)

Data: 8 public files, addresses and hashes in `results/results.json`. Later data seen before this design existed, on 2026-12-24, by an agent that surveyed data sources: *Betting against beta, US stocks*. The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Beta says how much a stock moves when the market moves by one percent. In the textbook model, the CAPM, the expected return rises in proportion to it.
In the data it hardly does. This is known since 1972, and so is a possible reason: many investors cannot borrow, so they buy wild stocks instead (p.
2). The trade: buy low-beta stocks with borrowed money until they move as much as the market, and sell high-beta stocks short, scaled down likewise.
This earned 0.70% per month in the US until March 2012, with a Sharpe ratio (yearly average over volatility) of 0.78, and 0.55% beyond market, size,
value and momentum. It was positive in 18 of 19 other stock markets (Table 5). The [working paper](https://doi.org/10.3386/w16601) is of 2010.

## Reproduction

The file of the paper gives its numbers exactly: 0.70%, t = 7.12, Sharpe ratio 0.78. It ends in March 2012, so we use the update of the authors' firm.
Over the same months it earns 0.68% instead of 0.72%, with a correlation of 0.97. Its t would be 6.3 if months were independent. Good and bad years
come in rows, and our t of 3.7 allows for that. **Abroad the update is another series**: for the same 19 countries and months the average rises from
0.53% to 1.04%. The firm "reconstructs the full history" at each update, says its file. So compare later numbers with our 0.76%.

**Weighted by size, the bet is not clearly above zero even in the sample** (t = 2.0, interval from just below zero to 0.68%). We rebuilt it with
equations (15) to (17) of the paper from the ten portfolios sorted on beta in [Kenneth French's
library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), since July 1963. It earns 0.34% with stocks weighted by size and
0.55% with equal weights, against 0.88% for the authors, who weight stocks by the rank of beta and ignore size. Their version by size earns 0.51% with
half of its money in companies below the median; with five groups of size in equal parts we get 0.49%. **Dollar for dollar, without borrowing, we find
nothing to earn**: −0.10% here (t = −0.5), 0.03% in Table B9.

## After the sample

**Before costs the bet is alive.** Since April 2012 the factor has earned 0.50% per month (95% interval 0.13% to 0.87%), with the same Sharpe ratio as
before, 0.70. Whether it shrank is open: 74% is left, but anything from 21% to 193% fits the data, and a loss of half would show with a probability of
only 37%. Hence *still positive*: above zero, but neither a loss nor "more than half is left" is shown. If it fades steadily, half is gone in 15.6
years (2.1 to never).

**The split at publication looks like decay but does not prove it.** The factor made 1.23% per month in the 22 months before the printing and 0.39%
since (t = 2.3); the last block of the figure is close to zero, with a wide interval. But 22 months are few, and the text was public from 2010.
Outside the US the average did not fall (0.76% before, 0.77% after), though it did in 17 of 23 countries. Beyond the four known factors 0.46% is left,
with an interval that begins just below zero. Weighted by size the bet earned 0.48% (t = 1.7), more than before, but an effect that was not clear in
the sample leaves *nothing to follow*.

## Can it be traded?

No profit is shown. The two after-cost rows of the table belong to different positions and fail for different reasons.

**As in the paper: the costs.** The first row holds the authors' positions: all stocks, weighted by rank of beta, 1.40 dollars bought and 0.70 sold
short, renewed every month. Novy-Marx and Velikov ([2022](https://doi.org/10.1016/j.jfineco.2021.05.023), read in the [2018
version](https://mysimon.rochester.edu/novy-marx/research/BABAB.pdf)) put the cost of trading them at 0.60% per month from 1968 to 2017, because a
dollar in the factor means positions of 1.05 dollars in the smallest 1% of the market. We add interest: banks paid 0.59 points a year more than the
Treasury (Table B6). That leaves −0.14%. With the 0.26% of 2008 to 2017, 0.20% is left (t = 1.2): no proven gain either. We charge 0.60% in all years.
In 1968 to 2017 itself, when the factor earned about twice as much as since 2012, they still found 0.48% after trading (t = 3.3).

**Weighted by size: the lack of data.** The second row holds our positions, in French's ten portfolios, renewed once a year, since 2012 with 1.42
dollars bought and 0.58 sold. For a similar version the same authors measured a cost of 0.08%, and 0.43% left after it from 1968 to 2017 (t = 2.75).
We have 0.36% left since 2012, after interest too, but the truth may lie between −0.26% and 0.98%: even before costs, an effect as large as in the
sample would show with a probability of only 19%. In the smallest fifth of companies the bet has earned 0.78% since 2012 before costs, in the largest,
where big money fits, 0.27% (t = 0.8). Fees for borrowing shares are not included, and we have no costs for other countries. Losses can be long: from
June 1998 to February 2000 the factor lost 55% while the market gained 37%.

## Who pays

**In the authors' view** it is "investors facing borrowing constraints who take the other side" (p. 21). Individuals, pension funds and mutual funds
want more than the return of the market but cannot borrow, so they buy high-beta stocks and bid up their prices. Mutual funds average a beta of 1.08
and individuals 1.25; buyout funds (0.83) and Berkshire Hathaway (0.91), who can borrow, buy calm stocks (Table 11).

**In the data** the payer need not lose money, but takes more risk for almost no more pay. Dollar for dollar, wild stocks earned only 0.10% per month
more than calm ones in the sample, although they swing far more. At equal risk with the market, calm stocks beat it by 0.25% per month (t = 2.6) and
wild stocks fell short of it by 0.09% (t = 1.1). After the sample these numbers are 0.23% (t = 1.2) and 0.25% (t = 2.1): the same direction, but
neither is clearly above zero, and our rough hedge may let in some of the rising market. The [TED spread](https://fred.stlouisfed.org/series/TEDRATE),
interest between banks above the Treasury bill, says little about borrowing limits: a rise of one point costs the factor 1.9%, as in the paper, but a
few months of crisis decide this (t = 1.6), later almost only March 2020 (t = 1.1; our own check).

**Why they accept it.** *Evidence from other papers, not from our data.* First, a rule: fewer than 8% of mutual funds borrow (a study of 2004, cited
by Boguth and Simutin, [2018](https://doi.org/10.1016/j.jfineco.2017.12.002)). The Federal Reserve changed the limit on loans for shares 22 times from
1934 to 1974, and when it was tighter, wild stocks paid even less for their risk (Jylhä, [2018](https://doi.org/10.1111/jofi.12616)). Second, the job:
a mandate to beat an index discourages managers from holding calm stocks (Baker, Bradley and Wurgler, [2011](https://doi.org/10.2469/faj.v67.n1.4)),
and funds with much pension money buy more high-beta stocks (Christoffersen and Simutin, [2017](https://doi.org/10.1093/rfs/hhx022)). Third, a taste
for lottery tickets: Bali and others ([2017](https://doi.org/10.1017/s0022109017000928)) find no effect once it is held constant. With two co-authors,
Frazzini and Pedersen now see signs of both borrowing limits and lottery demand ([2020](https://doi.org/10.1016/j.jfineco.2019.07.003)).

**What changed.** The facts below are dated; that any of them moved the factor is a *hypothesis*.
- *Calm stocks in one click.* An [iShares fund](https://www.ishares.com/us/products/239695/ishares-msci-usa-min-vol-factor-etf) that aims at low
  volatility began on 18 October 2011, before the sample ends, and held 24.0 billion dollars on 23 December 2026. Its buyers may have made them dearer.
- *Borrowed money in one click.* Leveraged funds on US exchanges are older (the paper names them, p. 2). Since 19 February 2021 those that meet set
  conditions need no individual permission ([SEC](https://www.federalregister.gov/d/2020-24781)). So wild stocks are less needed.
- *More players.* By 2018 Novy-Marx and Velikov wrote of "massive capital inflows" into such strategies. When many make this bet, prices overshoot and
  later turn back (Huang and others, [2024](https://doi.org/10.1287/mnsc.2023.4929)).

**What our numbers can separate** is little. The fall from 0.68% to 0.50% is measured before costs, so they cannot explain it, and it is small enough
to be chance (p = 0.24). Luck in the old sample, traders who learned of the bet, new rules and a payer who left cannot be told apart.

## What Lean proves

[`BettingAgainstBeta.lean`](BettingAgainstBeta.lean) derives Propositions 1 and 2 from investors' choices, for one period. Everyone holds the
portfolio with the best expected gain, less a penalty for risk, that their own borrowing limit allows; together they hold all shares. Returns then rise
with beta, but more slowly than in the CAPM exactly when a limit keeps somebody from a better portfolio. If the low beta is above zero and below the
high one, the bet never loses on average before costs, and pays exactly when such a limit binds. Alphas (returns beyond market risk) add up to zero
in dollars; if betas differ, they are negative for those limited more than average, positive for those limited less. Assumed are shared, correct
beliefs and one interest rate, which real markets break; a taste for lottery tickets could do the same.

**Why a profit is not shown.** [`BettingAgainstBetaOutcome.lean`](BettingAgainstBetaOutcome.lean) adds costs for a small trader. Dollar for dollar,
calm stocks should earn less than wild ones, so the bet must buy more than it sells. Its gain grows with the *difference* between dollars bought and
sold, its cost with their *sum*. With the paper's 1.40 and 0.70 dollars, limits must be worth more than the interest gap plus three times the cost per
dollar. The later gain breaks even at 0.22% a month per dollar; 2008 to 2017 cost 0.12% (0.26%/2.10), 1968 to 2017 0.29%. At the lower cost the rest
should stand out only after 40 years.

## Deviations and limits

- **What could overturn this page.** The authors work for the firm that publishes the factor and rewrites its history. Novy-Marx and Velikov rebuilt
  it from single stocks up to 2017 (correlation 98.5% with the file of the paper), but free data do not allow it: our versions have correlations of
  only 0.43 (by size) and 0.52 (equal weights) with it. Since publication the interval begins at 0.01%; a few bad years could change the verdict.
- **Profitability and investment explain much of it in the sample**, as Novy-Marx and Velikov say. Beyond them and the four factors, 0.20% per month
  (t = 1.0) is left in the sample since 1963 and 0.40% later (t = 2.0); by size nothing is left, −0.12% and −0.01%.
- **Rougher and shorter.** French's betas are renewed once a year, and the version by size has a market beta of 0.14. The update begins in December
  1930 instead of April 1929, the TED spread in 1986 instead of 1984, and it ended in January 2022. Bonds, credit and futures are not tested.
- **The test of the main effect is not blind.** An AI agent that surveyed data sources had computed the later average, 0.50% per month, and the author
  of the design read it. The later values of our other effects were not known, but the averages of Novy-Marx and Velikov include 2012 to 2017.
