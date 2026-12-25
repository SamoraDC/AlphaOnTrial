# Does a good week for Bitcoin announce another?

Liu and Tsyvinski (2021), [Risks and Returns of Cryptocurrency](https://doi.org/10.1093/rfs/hhaa113), *Review of Financial Studies*
34(6), 2689–2727. The journal version is not open: numbers and pages are those of the
[working paper of August 2018](https://red-files-public.s3.amazonaws.com/meetpapers/2019/paper_160.pdf). We found no code on the
[page of Yukun Liu](https://www.yukunliu.com/research/). Prices: [Coin Metrics](https://github.com/coinmetrics/data) (CC BY-NC 4.0).

> **Summary.** The paper shows that, from 2011 to May 2018, each 1% that Bitcoin rose in a week was followed by another 0.19% in the next. We repeated
> the calculation and got 0.19%, almost all of it from the first years. From June 2018 to December 2026, 0.12% was left: above zero, but only with
> weeks that end on a Sunday, as in the paper; if the weeks end on another day, nothing is clear. A profit after costs is not shown: the gain is small
> and very good weeks are few. The payer seems to be (a hypothesis) the early owner of many Bitcoins, who sells during the rise to take a profit and
> misses the extra rise of the next week.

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
- Half-life, if it decayed exponentially from the end of the sample: 5.40 years (95% interval: 0.28 years or longer, or no fall at all).
- What these data can show: an unchanged effect would come out above zero with probability 93%; the smallest effect that would be found with a probability of 80% is 0.16. If half of the effect were lost, this would show as a drop with probability 25%, and as *decayed* less often, since the effect must then also stay above zero.

![Slope of next week's return on this week's over time](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. What is made from the data of [Coin Metrics](https://github.com/coinmetrics/data) keeps its licence, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The design was public in commit `88469ce` before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

For each 1% that Bitcoin gained in a week, it gained 0.19% more in the next (Table 14). After the best fifth of weeks the next one brought 11.22%,
after the worst fifth 2.60% (Table 15). Many Google searches also came before higher prices, while stocks and currencies explained little.

## Reproduction

We find the paper's numbers, with the same weeks (Monday to Sunday, midnight UTC) and the price of Coin Metrics instead of CoinDesk. Our t-value (the
estimate divided by its standard error; about two is needed) is 2.4 against 3.7: wild weeks come together, and our errors allow for that. Ordinary
errors give 3.9; the paper's bootstrap, which draws the data again many times at random, gives 2.2. After the best fifth of weeks the next one brought
11.1% (paper: 11.22%), after the worst 2.9% (2.60%). The best weeks carry the pattern. All five groups, then and since 2018, are in
[`groups.csv`](results/groups.csv).

- **The effect comes from the first years.** The slope was 0.32 until May 2012, 0.11 in the next two years, and −0.05 and 0.02 in the two halves of
  the last four. Five weeks make up 63% of the effect. Weeks that end on a day other than Sunday give less, 0.12 to 0.19.
- **The check on later years is weak.** The paper reports "a strong and statistically significant momentum effect" since 2013 (p. 21), but tests only
  whether gains follow good weeks, in a market that rose about 3% per week. The gap between good and bad weeks has a t of 1.3 (our calculation from
  Tables 16 and 17); our own gap, with cut-offs known in advance, has t = 1.1.
- **Attention is one episode.** We count readers of the Wikipedia article on Bitcoin instead of Google searches. When this count was one standard
  deviation higher, the next week brought 2.8% more, against 2.28% for searches in the paper. But this is not clearly above zero: two weeks in
  December 2017 make up 83% of it.

## After the sample

*Still positive* means: above zero, but we cannot say how much is left. The best guess is 61%, and the interval runs from 5% to more than all of it.
An unchanged effect would nearly always have come out above zero (93%), but a loss of half would have shown as a drop only one time in four. The main
reason for doubt is **the day on which the week ends**. The paper fixed Sunday, so our test is fair, but we know no reason why Sunday should matter.
For weeks that end on the other six days the later slope is −0.02 to 0.06, with a t of 1.2 at most.

There is no steady decline to see: 0.03 in the first two years, then 0.24 (June 2020 to May 2022), 0.07 and 0.10. None is clearly above zero alone,
and they are too imprecise to tell apart. (In the figure the last point also includes the 29 weeks since then.) The slope was 0.12 before publication
and 0.11 after. The slope for the returns two to four weeks later fell from 0.17 to 0.03: *inconclusive*, since all of it may still be there. Unusual
attention was not followed by gains (−0.43%, t = −0.8): *nothing to follow*, because it was not clear even in the sample. Bitcoin also became calmer:
a week that was one standard deviation better was followed by 3.2% more in the sample and by 1.0% more since.

## Can it be traded?

The paper names no costs. Makarov and Schoar ([2020](https://doi.org/10.1016/j.jfineco.2019.07.001), [open
copy](https://researchonline.lse.ac.uk/id/eprint/100409/), p. 31) estimate that a round trip (buying on one exchange, moving the coins and selling on
another) cost large traders 0.50% to 0.75% in 2017 and early 2018. We charge half of the upper end, 0.375%, per trade. In December 2026 the list price
is 0.10% at [Binance](https://www.binance.com/en/fee/trading) and 0.80% for the smallest customers of [Kraken](https://www.kraken.com/pro/fees).

- **Following every week: the gain is too small to be sure.** Costs take the slope from 0.12 to 0.07, which could be luck (t = 1.4). In the sample
  the rule could bear 3.9% per trade before nothing was left, since then 0.97%, and since publication 0.73%.
- **Trading only big weeks: too few data.** This rule buys after good weeks, sells short after bad ones and otherwise waits in cash, with cut-offs
  from 2011 and 2012 that a trader could have known. The gap between the two sides was 2.9% per week after costs in the sample (t = 0.8) and 3.7%
  since (t = 1.8). The 5.2% since publication are above zero (t = 2.5) but rest on 11 good and 38 bad weeks: only a hint.
- **Left out:** the cost of borrowing coins for short sales, and how much money the rule could carry.

## Who pays

**In the authors' view.** They do not say: the working paper names no loser and no reason why the pattern should last.

**In the data.** The gain comes from one side only. After the best weeks Bitcoin earned 7.3% more than in an average week, and 2.5% more since 2018 (t
= 3.1); after the worst 0.9% less, which could be luck in both periods. So the other side is whoever sells in a good week. The blockchain records when
a coin last moved, so its gain since then is known when it moves again. In the best weeks these gains were 2.9% of the value of all Bitcoin, in others
less than 0.7%, partly because after a rise the same coins carry larger gains. Since 2018 they are 0.66%: holders still take their gains, but smaller
ones. Coins sent to exchanges do not fit this story: they rise more in the worst weeks (31%, later 16%) than in the best (26%, later 9%).

**Who that is.** *Evidence from other papers:* Auer and others ([2023](https://www.bis.org/publ/work1049.htm), pp. 21 and 30) follow the wallets. When
the price rises, those below one Bitcoin grow and those above 1,000 shrink. At the broker eToro, small traders sold the stocks that had risen but kept
the coins that had risen (Kogan and others, [2024](https://doi.org/10.1016/j.jfineco.2024.103897), [open
copy](https://researchonline.lse.ac.uk/id/eprint/122266)). *Our inference:* the loser is mostly a large, early holder or miner who sells during a rise
and misses the extra gain of one week. Auer and others see it the other way round: large holders cash out at the expense of small ones, and about
three quarters of the users of exchange apps had probably lost money. Both can be true.

**Why they accept it.** *Evidence:* people like to lock in a gain, as Schatzmann and Haslhofer show for Bitcoin
([2023](https://doi.org/10.1007/s42521-023-00086-w), [open copy](https://arxiv.org/abs/2010.12415)), most clearly from 2017 on; Grinblatt and Han
([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) make this a source of momentum in US stocks. *Hypothesis:* whoever bought at a fraction of the
price, or must pay for electricity, wants cash and hardly notices 2.5% when an ordinary week moves the price by 6% to 10%.

**What changed.** Four things can shrink an effect: luck in the sample, readers of the paper, new market rules and costs, or a risk or a loser that
goes away.

- *From June 2014* the slope was close to zero (−0.05 and 0.02), four years before the paper: not the work of its readers. Luck fits, since five weeks
  made most of the effect; so does a young market that matures. Our numbers cannot separate the two.
- *December 2017:*
  [futures](https://www.frbsf.org/research-and-insights/publications/economic-letter/2018/05/how-futures-trading-changed-bitcoin-prices/) made it
  easier to bet against Bitcoin. Shynkevich ([2021](https://doi.org/10.1002/fut.22164), abstract) finds that rules which follow trends lost much of
  their power then. Our slope shows no step, but could hide one: 0.02 in the two years to May 2018, 0.03 in the next two. The same holds after the SEC
  [approved](https://libertystreeteconomics.newyorkfed.org/2024/05/do-exchange-traded-products-improve-bitcoin-trading) Bitcoin funds in *January
  2024*: 0.07 in the two years to that May, 0.10 in the next two.
- *Risk:* the standard deviation of a week fell from 26% in 2011–12 to 6% in 2024–26. *Hypothesis:* a reward for risk shrinks with it.

## What Lean proves

[`BitcoinMomentum.lean`](BitcoinMomentum.lean) shows that the slope is a profit: whoever adds Bitcoin in proportion to this week's return earns, from
this timing alone, the slope times the variance of the return. Because every coin has an owner, such timing profits, in shares of all coins, add up to
zero. The rest assumes that, given all that is known, the expected return is a straight line in this week's return. Then take two groups of weeks that
can be recognised when the week ends, such as the best and the worst: the average returns of the weeks that follow them differ by the slope times the
difference between the average returns of the two groups. And with a positive slope, whoever tends to hold less after better weeks loses against
always holding the same average share. Lean proves neither the slope nor the straight line, and the best weeks speak against the line.

**What decided.** [`BitcoinMomentumOutcome.lean`](BitcoinMomentumOutcome.lean): if all returns shrink by the same factor, the gain of the rule falls
with the square of the *swing* (the standard deviation of a week's return), but the money that it trades falls only with the swing itself; so below
some swing the rule does not pay. The fee that it can bear fell from 3.85% to 0.97%: the later swings alone would have left half, the later slope
alone 61%, the larger trades per swing alone 83%. We charge 0.375%, so on average the rule still pays. What is missing is certainty: if nothing
changes, a t-value of 2 takes over 976 weeks; we have 447.

## Deviations and limits

- **What could overturn the result.** The interval begins at 0.006, just above zero. Another last day of the week, or leaving out a single
  large week such as the one to 23 May 2021, would change the verdict (our check on the raw data).
- **The journal version was not read.** Its numbers may differ, and its sample may include weeks that we call later. We left out Ripple,
  Ethereum, Twitter counts and searches for "Bitcoin hack", and computed some published values from the paper's tables (see `study.toml`).
- **The data are stand-ins.** Readers are not searches, and Wikimedia changed its filter for robots in [2020](https://diff.wikimedia.org/2020/10/05/bot-or-not-identifying-fake-traffic-on-wikipedia/) and [2026](https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/BotDetection). A coin
  that moves is not always sold.
- **Costs** are one number for all years; before 2014 trading was probably more expensive. The rule trades at the price that gives the signal.
- **Known when the design was written.** The working paper was public from [August 2018](https://www.nber.org/papers/w24877). The author, an AI model, knows from its
  training roughly how Bitcoin moved after 2018 and that later papers disagree about its momentum. It had also seen four prices of March
  2023 and the titles of some later papers. No later estimate was looked up or used.
