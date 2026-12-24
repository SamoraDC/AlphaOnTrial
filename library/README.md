# Library of strategies

> **Em português.** A nossa biblioteca de estratégias publicadas: as que funcionam, as que só aparecem antes dos custos, as que perderam
> dinheiro e as que os dados ainda não decidem. Cada linha leva ao estudo, com a reprodução do artigo, o teste nos anos seguintes, os
> custos, quem está do outro lado e a prova em Lean. Quem escolhe a prateleira é o programa, a partir dos resultados.

Every finished study of this repository, on the shelf where its results put it. The rules are those of the [front page](../README.md#verdicts): a
strategy *works* only if its version after costs is clearly above zero after the paper's sample. One line says who pays for the gain and
one why it worked or failed; the reports say which part of that is evidence and which a hypothesis.

<!-- shelves: written by `python -m paperlab report`, do not edit -->
**11 strategies and laws**: there before costs, no profit shown after them 2, cannot be told yet 5, loses after costs 2, laws and measurements 2.

## There before costs, no profit shown after them

The effect is still visible in later data. What is left after costs is too small or too uncertain.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Bitcoin momentum](../papers/bitcoin-momentum/README.md) | momentum | a week | 0.19 (% next week per 1% this week) | 0.12 (2.2)\* | 3.72 (1.8) | 61% left | Probably large, early holders who sell into a rise to take their gain and miss the next week's extra gain; this is a hypothesis. | The rise after a good week is smaller than before and hangs on few very good weeks; fees and spread make it uncertain. |
| [Betting against beta](../papers/betting-against-beta/README.md) | low risk | a month | 0.70 (% per month) | 0.50 (2.9)\* | 0.36 (1.3) | 74% left | Investors who want more than the market but may not or will not borrow, so they hold high-beta stocks that pay too little for their risk. | The gain is still there before costs, but it needs borrowed money and frequent trading in small companies, which costs about as much as it earns. |

## Cannot be told yet

The later data are too few or too noisy, or there was no clear effect to follow.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Currency carry](../papers/currency-carry/README.md) | carry | a month | 5.08 (% per year) | 0.34 (0.2) | 0.34 (0.2) | 7% left | Most likely those who owe high-rate currencies and pay for foreign money; perhaps also savers who hold low-rate currencies as shelter from crises. | Since 2010 high-rate currencies fell by about as much as their extra interest paid, so almost nothing was left; eleven years cannot say whether that lasts. |
| [Forecasting the stock market](../papers/equity-premium-prediction/README.md) | market timing | a month | 0.23 (points per year) | 0.31 (1.9) | −0.059 (−0.7) | 142% left | Investors who leave stocks because a model calls them expensive: they miss the reward for risk, which goes to those who hold on. After counting their lower risk, the loss is not clear. | The predictors were never clearly better than the past average; who left stocks because of them missed part of the reward for risk. |
| [Momentum](../papers/momentum/README.md) | momentum | 6 months | 1.31 (% per month) | 0.70 (1.9) | 0.19 (0.6) | 53% left | Holders of past losers and people who sell winners early, most likely because they do not want to admit a loss; followers of the rule pay in crashes such as 2009. | Winners still beat losers before costs, but by about half, and in the version weighted by company size trading takes most of what is left. |
| [Equal weights against optimised ones](../papers/naive-diversification/README.md) | portfolio rule | a month | 0.053 (monthly Sharpe ratio) | 0.026 (0.4) | −0.0017 (−0.1) | 49% left | Probably investors who trust their own estimates and trade too much; their costs go to brokers and dealers. The paper names nobody on the other side. | Estimated averages are mostly noise, so optimising on them does not pay; but the lead of equal weights was never larger than luck. |
| [Value and size](../papers/value-and-size/README.md) | value | a year | 0.40 (% per month) | 0.23 (1.0) | 0.18 (0.8) | 62% left | In the sample, most likely buyers of popular growth stocks, among them fund managers; from 2007 to 2020 those who bet on cheap companies. | The premium swings so much that 35 years cannot tell; most of the loss from 2007 to 2020 came from growth stocks becoming dearer. |

## Loses after costs

The version that can be traded lost money after costs, and that is not bad luck.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Market making](../papers/market-making/README.md) | market making | 3 minutes | 48.0 (% of the risk of symmetric quotes) | 56.5 (31.5)\* | −1,350 (−11.1)\* | 110% left | In the model, traders in a hurry; on Binance, the slow dealer himself, whose quotes are filled mostly when the price is running through them. | Leaning against the inventory cuts the risk as promised, but real prices keep moving against a filled quote by more than the half-spread it earned. |
| [Short-term reversal](../papers/short-term-reversal/README.md) | reversal | a month | 1.99 (% per month) | 0.70 (2.6)\* | −2.01 (−6.6)\* | 30% left | Hurried sellers of falling stocks, whose loss no longer shows, and those who own or buy stocks that just rose, whose loss still does. | The rebound is left only in the smallest companies and mostly on the first day, when the price jumps between bid and ask; costs are larger than the gain. |

## Laws and measurements

Not a strategy by itself: facts that strategies build on, such as volatility, impact and spread.

| Strategy | Kind | Holds for | In the paper | Later, before costs | Later, after costs | Fades | Who pays | Why |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [Volatility from three averages (HAR)](../papers/har-volatility/README.md) | volatility forecast | a day | 69.6 (%) | 72.7 (14.9)\* |  | 107% left | Nobody: it forecasts the size of the moves, not their direction, and no trade was tested. | Volatility comes in long waves, so its own past forecasts it. That did not change with the years, although yesterday alone does most of the work. |
| [Decay of published stock signals](../papers/publication-decay/README.md) | stock signals | months | 57.9 (% of its in-sample return) | 59.2 (4.0)\* |  | 122% left | Mostly holders of overpriced stocks that are hard to sell short: two thirds of what is left comes from the short side. | After their papers came out the signals earned about four tenths of what they had in the sample, and did so again after 2014: part of it was luck, part was traded away. |
<!-- /shelves -->

## How to read it

- **Before costs is not a profit.** Many effects are real and still pay nothing: competition closes a gap down to the cost of the fastest and
  cheapest trader, not to zero. [`Common.lean`](../lean/Common.lean) proves this for traders who compete for one gap.
- **Fades** is the share of the effect that is left after the paper's sample or, where the paper's own data are not public, the change per year
  in our data.
- **Many tests, some luck.** With many strategies on the shelf a few look good by chance. The more there are, the stronger a single result has
  to be before it means something.
- Fees are those of a regular client. A fund or a market maker pays less and can keep what others cannot.
