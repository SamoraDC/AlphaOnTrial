# Does a good week for Bitcoin announce another?

Liu and Tsyvinski (2021), [Risks and Returns of Cryptocurrency](https://doi.org/10.1093/rfs/hhaa113), *Review of Financial Studies*
34(6), 2689–2727. The journal version is not open: numbers and pages are those of the
[working paper of August 2018](https://red-files-public.s3.amazonaws.com/meetpapers/2019/paper_160.pdf). We found no code on the
[page of Yukun Liu](https://www.yukunliu.com/research/). Prices: [Coin Metrics](https://github.com/coinmetrics/data) (CC BY-NC 4.0).

> **Resumo.** TODO after opening

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **still positive** | **not shown** |

| Estimate (t) | Published | Ours, in sample | After the sample | Sample end to publication | After publication |
| --- | ---: | ---: | ---: | ---: | ---: |
|  | 2011-01 to 2018-05 | 2011-01 to 2018-05 | 2018-06 to 2026-12 | 2018-06 to 2021-06 | 2021-07 to 2026-12 |
| **Slope of next week's return on this week's**, % next week per 1% this week | 0.19 (3.7)\* | 0.19 (2.4)\* | 0.12 (2.2)\* | 0.12 (1.3) | 0.11 (2.0) |
| … the same after trading costs |  | 0.17 (2.1)\* | 0.072 (1.4) | 0.081 (0.9) | 0.053 (1.0) |
| The same slope two to four weeks later, average, % per week per 1% this week | 0.17 | 0.17 (2.8)\* | 0.032 (1.0) | 0.0043 (0.1) | 0.058 (1.7) |
| Next week after the best fifth of weeks minus the average week, % per week | 7.42 | 7.30 (2.5)\* | 2.51 (3.1)\* | 2.93 (1.6) | 1.59 (2.0) |
| Average week minus next week after the worst fifth, % per week | 1.20 | 0.89 (0.6) | 0.86 (1.0) | 1.75 (0.9) | 0.52 (0.6) |
| Best minus worst weeks, with cut-offs known since 2012, % per week (data 2013-01 to 2026-12) | 4.53 (1.3) | 3.94 (1.1) | 4.97 (2.5)\* | 3.15 (0.9) | 6.55 (3.2)\* |
| … the same after trading costs |  | 2.85 (0.8) | 3.72 (1.8) | 1.94 (0.6) | 5.19 (2.5)\* |
| Next week's return after unusual attention, % per standard deviation (data 2015-08 to 2026-12) | 2.28 (2.4)\* | 2.82 (1.9) | −0.43 (−0.8) | −1.42 (−1.3) | 0.59 (1.6) |

\* the 95% interval excludes “no effect”.

- Left after the sample: **61%** of the effect in the sample (95% interval 5% to 453%). The drop is 0.076 (t = 0.77, p = 0.22).
- Half-life, if it decayed exponentially from the end of the sample: 5.40 years (95% interval 0.28 to never).
- What these data can show: an unchanged effect would come out above zero with probability 93%; the smallest effect found with 80% is 0.16. The loss of half of it would show as a drop with probability 25%, and as *decayed* less often, since it must also stay above zero.

![Slope of next week's return on this week's over time](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. The design was public in commit `88469ce` before the later data were opened on 2026-12-24.
<!-- /results -->

## The claim

For each 1% that Bitcoin gained in a week, it gained 0.19% more in the next (Table 14): 11.22% after the best fifth of weeks, 2.60%
after the worst (Table 15). Many Google searches also came before higher prices, while stocks and currencies explained little.

## Reproduction

The numbers are there, with the same weeks (Monday to Sunday, midnight UTC) and the price of Coin Metrics instead of CoinDesk. Our
t-value is 2.4 against 3.7: wild weeks come together and our errors allow for that. With ordinary errors we get 3.9; the bootstrap of
the paper gives 2.2. We computed the published values of weeks two to four, of the two sides and the t-value of the known cut-offs
from its tables. The next table forms the groups with hindsight, as in Table 15; "On the line" is what the regression expects.

<!-- table groups: Weeks, That week %, Next week in the paper %, Next week %, On the line %, Gains taken %, Extra coins sent % -->
| Weeks | That week % | Next week in the paper % | Next week % | On the line % | Gains taken % | Extra coins sent % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Worst fifth | −14.7 | 2.60 | 2.95 | 0.24 | −0.33 | 30.8 |
| Second | −2.54 | 0.27 | 0.17 | 2.59 | 0.21 | −4.92 |
| Middle | 1.72 | 1.15 | 1.14 | 3.42 | 0.060 | −1.79 |
| Fourth | 7.57 | 3.75 | 3.78 | 4.55 | 0.65 | −0.66 |
| Best fifth | 27.4 | 11.2 | 11.1 | 8.38 | 2.92 | 26.3 |
<!-- /table -->

- **The effect comes from the first years.** The slope was 0.32 until May 2012, 0.11 in the next two years, and −0.05 and 0.02 in the
  last four. Five weeks make up 63% of it. Weeks that end on another day than Sunday give less, 0.12 to 0.19.
- **The check on later years is weak.** For the weeks since 2013 the paper reports "a strong and statistically significant momentum
  effect" (p. 21). But its t-values ask whether the return after good weeks is above zero, in a market that rose about 3% per week. The
  gap between good and bad weeks (Tables 16 and 17) has t = 1.3; ours, with cut-offs known in advance, has t = 1.1.
- **Attention is one episode.** We count readers of the Wikipedia article. The paper finds 2.28% per standard deviation, we find 2.8%,
  but not clearly above zero: two weeks in December 2017 make up 83% of it.

## After the sample

TODO after opening

## Can it be traded?

The paper names no costs. Makarov and Schoar ([2020](https://doi.org/10.1016/j.jfineco.2019.07.001),
[open copy](https://researchonline.lse.ac.uk/id/eprint/100409/), p. 31) put buying and selling at 0.50% to 0.75% for large traders in
2017 and early 2018. We charge half of the upper end, 0.375%, per trade. The rule with cut-offs from 2011 and 2012, which a trader could
have written down in advance, buys after better weeks and sells short after worse ones. Even in the sample it was not clearly above zero
(2.9% per week after costs, t = 0.8). TODO after opening

## Who pays

**In the authors' view.** They do not say: the working paper names no loser and no reason why the pattern should last.
**In the data.** The gain is on one side: after the best weeks Bitcoin earned 7.3% more than in an average week, after the worst only
0.9% less, which could be luck. So the other side was whoever sold in a good week. The blockchain records when a coin last moved, so its
gain since then is known when it moves again. In the best weeks these gains were 2.9% of the value of all Bitcoin, in others less than
0.7%, partly because after a rise the same coins carry larger gains. Coins sent to exchanges rise in the worst weeks too (31%).

**Why they accept it.** Many investors sell winners early. *Other papers* show it: Schatzmann and Haslhofer for Bitcoin
([2023](https://doi.org/10.1007/s42521-023-00086-w), [open copy](https://arxiv.org/abs/2010.12415)), most clearly from 2017 on, when the
slope was already gone; Grinblatt and Han ([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) for US stocks, as a source of momentum.

**What changed.** TODO after opening

## What Lean proves

[`BitcoinMomentum.lean`](BitcoinMomentum.lean) shows that the slope is a profit: whoever adds Bitcoin in proportion to this week's
return earns, from this timing alone, the slope times the variance of the return, whatever the forecast looks like. The rest assumes
that, given all that is known, the expected return is a straight line in this week's return. Then the gap between the weeks after two
groups is the slope times the gap between the groups. And because every coin has an owner, the timing profits, measured in shares of all
coins, add up to zero: with a positive slope, whoever tends to hold less after better weeks loses. It does not prove that the slope is
positive or the forecast a line; in the table Bitcoin did better than the line after extreme weeks of both kinds.

## Deviations and limits

- **The journal version was not read.** Its numbers may differ, and its sample may include weeks that we call later. We left out Ripple,
  Ethereum, Twitter counts and searches for "Bitcoin hack".
- **Readers are not searches.** Wikimedia changed its filter for hidden robots in [April 2020](https://diff.wikimedia.org/2020/10/05/bot-or-not-identifying-fake-traffic-on-wikipedia/)
  and, for all days since June 20, in [2026](https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/BotDetection). A Sunday's count appears hours later.
- **A coin that moves is not always sold**, and which addresses belong to exchanges was partly learned later.
- **Costs** are one number for all years; before 2014 trading was probably dearer. Fees for borrowing coins are not included, and the
  rule trades at the price that gives the signal, as in the paper. Good and bad weeks have the same weight, however many there are.
- **Known when the design was written.** The working paper was public from [August 2018](https://www.nber.org/papers/w24877). The author,
  an AI model, knows from its training roughly how Bitcoin moved after 2018 and that later papers disagree about its momentum. A manual
  of Coin Metrics showed it four prices of March 2023, a search the titles of some later papers. No later estimate was looked up or used.
