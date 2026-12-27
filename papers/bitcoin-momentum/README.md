# Does a good week for Bitcoin predict another?

Liu and Tsyvinski (2021), [Risks and Returns of Cryptocurrency](https://doi.org/10.1093/rfs/hhaa113), *Review of Financial Studies* 34(6), 2689–2727.
The journal version isn't open, so the paper's numbers and pages below are those of the [working paper of August
2018](https://red-files-public.s3.amazonaws.com/meetpapers/2019/paper_160.pdf). We found no code on [Yukun Liu's
page](https://www.yukunliu.com/research/). The prices come from [Coin Metrics](https://github.com/coinmetrics/data) (CC BY-NC 4.0).

> **Summary.** Bitcoin's weekly momentum outlived the paper's sample, but we can show it only for weeks that end on a Sunday. That is where the paper
> ends its weeks, so the test is fair, yet we know no reason why Sunday should matter. From June 2018 to December 2026, each 1% that Bitcoin gained in
> a week was followed by another 0.12% in the next. From 2011 to May 2018 it was 0.19%, both in the paper and in our replication, and almost all of
> that came from the first years. Our guess is that the sellers on the other side are early owners of many coins, who take a profit during the rise
> and miss what the following week adds. After costs we can't show a profit, because the gain is small and very good weeks are few.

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

\* the 95% interval excludes “no effect”. In brackets: the t-value, an estimate divided by its standard error; beyond about two, luck alone is an unlikely explanation. Other terms: [glossary](../../docs/GLOSSARY.md).

- After the sample **61%** of the effect is left (95% interval 5% to 453%). The drop is 0.076 (t = 0.77, p = 0.22).
- If the effect decayed exponentially from the end of the sample, its half-life is 5.40 years (95% interval: 0.28 years or longer, or no fall at all).
- Had nothing changed, the effect would have come out above zero with probability 93%. Had half of it gone, that would have shown as a drop with probability 25%. The smallest effect found with a probability of 80% is 0.16.

![Slope of next week's return on this week's over time](results/effect.svg)

Data: 2 public files, addresses and hashes in `results/results.json`. What is made from the data of [Coin Metrics](https://github.com/coinmetrics/data) keeps its licence, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The design was public in commit [`88469ce`](https://github.com/SamoraDC/AlphaOnTrial/blob/88469ceb86/papers/bitcoin-momentum/study.toml) before the later data were opened on 2026-12-24. The shared statistics or data readers were corrected after the opening, and all numbers were computed again.
<!-- /results -->

## The claim

Liu and Tsyvinski regress Bitcoin's return in one week on its return the week before. The slope is 0.19, so each 1% of gain is followed by another
0.19% in the next week (Table 14). In groups it looks like this: the week after one of the best fifth of weeks brought 11.22%, the week after one of
the worst fifth 2.60% (Table 15). A lot of Google searching also came before higher prices, while stocks and currencies explained little.

## Reproduction

The slope comes out the same, 0.19, and the groups nearly so, with 11.1% after the best fifth and 2.9% after the worst ([all
five](results/groups.csv)). We cut the weeks as the paper does, from Monday to Sunday at midnight UTC, and only the price is from another source, Coin
Metrics instead of CoinDesk. But we are less sure of the result than the authors. Bitcoin's wild weeks come together, and standard errors that allow
for this turn the paper's t of 3.7 into 2.4. (Ordinary ones would give us 3.9, and the paper's own bootstrap gives 2.2.)

The effect is mostly early history. The slope was 0.32 until May 2012 and 0.11 in the two years after that. In the last four years of the sample it
was close to zero, −0.05 in the first half and 0.02 in the second. It also lives off the very best weeks, and five of them make up 63% of it.

The paper checks the years since 2013 separately and reports "a strong and statistically significant momentum effect" (p. 21). We find that check
weak, because it only asks whether gains follow good weeks, and the market was rising by about 3% a week anyway. Set good weeks against bad ones and
the t is 1.3 (we worked it out from Tables 16 and 17). In our data, with cut-offs known in advance, it is 1.1.

For attention we had to use a stand-in, the readers of Wikipedia's article on Bitcoin instead of Google searches. One standard deviation more of them
came before a week that was 2.8% better, against 2.28% for searches in the paper. It isn't clearly above zero, though, and it is really one episode:
two weeks in December 2017 make up 83% of it.

## After the sample

The slope since June 2018 is 0.12, and that is above zero. Our best guess is that 61% of the old effect has survived, but the interval for this share
runs from 5% to more than all of it, and the test can't do much better. If nothing had changed, we'd have had a 93% chance of finding an effect above
zero. Had half of it gone, that would have shown as a drop only one time in four.

Then there is Sunday. The paper ends its weeks on that day, which left us nothing to choose and makes the test fair. But when we end them on any of
the other six days, hardly anything is there: since 2018 the slope lies between −0.02 and 0.06, with a t of 1.2 at most. In the sample those same days
still gave 0.12 to 0.19. We can't explain why Sunday should be special, and even the Sunday result has little to spare. Its interval begins at 0.006,
so leaving out a single large week, such as the one to 23 May 2021, would be enough to change the verdict (our own check, not in a table).

If the effect is fading, it isn't doing so steadily. In blocks of two years the slope was 0.03, then 0.24 for June 2020 to May 2022, then 0.07 and
0.10. Not one of these is clearly above zero, and they are too imprecise to tell apart. (The last point in the figure covers another 29 weeks.) Before
publication it was 0.12 and after it 0.11.

The big fall is older than the paper. Since the slope was already close to zero from June 2014 on, four years before the paper was out, its readers
can't be behind it. It may have been luck, with five weeks making most of the effect, or a young market that grew up. Our numbers can't tell which. We
also looked at two later dates and see no step at either, although the slope is noisy enough to hide one. The first is December 2017, when
[futures](https://www.frbsf.org/research-and-insights/publications/economic-letter/2018/05/how-futures-trading-changed-bitcoin-prices/) made it easier
to bet against Bitcoin. Shynkevich ([2021](https://doi.org/10.1002/fut.22164), abstract) finds that trend-following rules lost much of their power
then, but our slope was 0.02 in the two years up to May 2018 and 0.03 in the next two. The second is January 2024, when the SEC
[approved](https://libertystreeteconomics.newyorkfed.org/2024/05/do-exchange-traded-products-improve-bitcoin-trading) Bitcoin funds. Here the slope
was 0.07 in the two years up to that May and 0.10 in the next two.

The swings did get smaller, from a standard deviation of 26% a week in 2011–12 to 6% in 2024–26. A week that was one standard deviation better used to
bring 3.2% more in the next one, and since June 2018 it has brought 1.0%. If momentum was a reward for risk, it should have shrunk along with the
risk. That is a hypothesis.

As for the paper's other patterns, the slope over the returns two to four weeks later went from 0.17 to 0.03. We have to call this *inconclusive*,
because all of it may still be there. Unusual attention was followed by −0.43% (t = −0.8), but as the link wasn't clear even in the sample, there was
*nothing to follow*.

## Can it be traded?

A trader who adjusts the position every week keeps 0.07 of the slope of 0.12 after costs. That could be luck (t = 1.4), so we can't show a profit. The
cushion has become thinner, too. The rule used to break even at a cost of 3.9% per trade. Since the sample it's 0.97%, and since publication 0.73%.

The paper names no costs. Ours come from Makarov and Schoar ([2020](https://doi.org/10.1016/j.jfineco.2019.07.001), [open
copy](https://researchonline.lse.ac.uk/id/eprint/100409/), p. 31), who estimate what large traders paid in 2017 and early 2018 to buy on one exchange,
move the coins and sell on another: 0.50% to 0.75%. We take the upper end and charge half of it, 0.375%, for each trade. In December 2026 the list
price is 0.10% at [Binance](https://www.binance.com/en/fee/trading) and 0.80% for the smallest customers of [Kraken](https://www.kraken.com/pro/fees).

A second rule trades only the big weeks. It buys after good ones, shorts after bad ones and sits in cash the rest of the time, with cut-offs taken
from 2011 and 2012, so that a trader could have known them. This looks better. After costs the gap between the two sides was 2.9% a week in the sample
(t = 0.8) and has been 3.7% since (t = 1.8), and the 5.2% since publication is even above zero (t = 2.5). But that number rests on 11 good and 38 bad
weeks, which makes it a hint and no more. None of this includes the cost of borrowing coins to sell them short, and how much money the rule could
carry is not known.

## Who pays

The losing side sells in good weeks, because only the good weeks matter here. After the best fifth Bitcoin earned 7.3% more than in an average week,
and since 2018 still 2.5% more (t = 3.1). After the worst fifth it earned 0.9% less, which could be luck in both periods. The authors don't say who
loses, or why the pattern should last.

The blockchain gives a clue about the sellers. When a coin moves, we can see how much it has gained since it last moved, and so we can add up the
gains that holders take. In the best weeks these came to 2.9% of the value of all Bitcoin, and in the other weeks to less than 0.7%. Some of that
difference is there because the same coins carry larger gains after a rise. Since 2018 the best weeks have had 0.66%, so holders still take their
gains, only smaller ones. One thing doesn't fit: more coins than usual go to exchanges in the best weeks (26%, later 9%), but in the worst weeks the
increase is larger (31%, later 16%).

For the people behind the coins we rely on others. Auer and others ([2023](https://www.bis.org/publ/work1049.htm), pp. 21 and 30) follow the wallets
and find that when the price rises, those below one Bitcoin grow and those above 1,000 shrink. Kogan and others
([2024](https://doi.org/10.1016/j.jfineco.2024.103897), [open copy](https://researchonline.lse.ac.uk/id/eprint/122266)) see small traders at the
broker eToro sell stocks that had risen, but keep coins that had. Putting this together, we infer that most of the losing is done by large, early
holders or miners, who sell into the rise and miss one week of extra gain. Auer and others tell it the other way round. In their reading it's the
large holders who cash out at the expense of small ones, and about three quarters of the users of exchange apps had probably lost money. Both can be
true.

Many people like to lock in a gain. Schatzmann and Haslhofer ([2023](https://doi.org/10.1007/s42521-023-00086-w), [open
copy](https://arxiv.org/abs/2010.12415)) show it for Bitcoin, most clearly from 2017 on, and Grinblatt and Han
([2005](https://doi.org/10.1016/j.jfineco.2004.10.006)) make it a source of momentum in US stocks. The rest is a hypothesis of ours. If you bought at
a fraction of the price, or if you have to pay for electricity, you want the cash, and you hardly notice 2.5% when an ordinary week moves the price by
6% to 10%.

## What Lean proves

The slope in this paper is itself a profit. Hold more Bitcoin after better weeks, in proportion to the week's return, and the timing alone earns you
the slope times the variance of the return ([`BitcoinMomentum.lean`](BitcoinMomentum.lean)). And since every coin has an owner, the timing profits of
all owners, counted in shares of all coins, add up to zero. Two more results need an assumption: given all that is known, the expected return is a
straight line in this week's return. Then the groups must agree with the slope. Take any two groups of weeks that can be recognised when the week
ends, say the best and the worst. What follows them differs on average by the slope times the difference between their own average returns. And if the
slope is positive, an investor who tends to hold less after better weeks does worse than with the same average share all the time. Lean proves neither
the slope nor the straight line, and the best weeks speak against the line.

The other file, [`BitcoinMomentumOutcome.lean`](BitcoinMomentumOutcome.lean), is about calmer prices. Let all returns shrink by the same factor. The
gain of the rule then falls with the square of the *swing* (the standard deviation of a week's return), while the money it has to trade falls only in
step with it, so there is a swing below which the rule doesn't pay. The fee that it can bear went from 3.85% to 0.97%. The smaller swings alone would
have cut it to half, the lower slope alone to 61%, and the larger trades per swing alone to 83%. At our 0.375% the rule still pays on average. We are
far from certain of it, though: if nothing changes, a t-value of 2 takes over 976 weeks, and we have 447.

## Deviations and limits

- Known before the design: the working paper had been out since [August 2018](https://www.nber.org/papers/w24877). The author of this study, an AI
  model, knew from its training roughly how Bitcoin moved after 2018 and that later papers disagree about its momentum. It had also seen four prices
  of March 2023 and the titles of some later papers. It looked up no later estimate and used none.
- We have not read the journal version. It may have other numbers and a sample that reaches into the weeks we call later. We left out Ripple,
  Ethereum, the Twitter counts and searches for "Bitcoin hack". Some of the published values are our own calculations from the paper's tables (see
  `study.toml`).
- Two of our measures are stand-ins. Readers of an article are not searches, and Wikimedia changed its filter for robots in
  [2020](https://diff.wikimedia.org/2020/10/05/bot-or-not-identifying-fake-traffic-on-wikipedia/) and
  [2026](https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/BotDetection). And a coin that moves has not always been sold.
- We charge the same cost in all years, although trading was probably more expensive before 2014, and the rule trades at the very price that gives the
  signal.
