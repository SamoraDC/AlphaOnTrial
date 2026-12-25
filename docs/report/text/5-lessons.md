# What the studies teach

Single studies can mislead; what several of them say together weighs more. Every lesson below leads to the studies that measure it. The words *In Lean* say what is proved about it. Some terms come back often: to *wait in the book* is to leave an
order there at a fixed price until somebody accepts it; the order is then *filled*. Whoever waits is the *maker*, and whoever sends the market order is the *taker*.

## Laws last, gains shrink

{{lesson:Laws last, trades do not.}}

{{chart:signals_of_212|Published stock signals lost about half of their gain|Left: average of {{v:publication-decay|groups|Signals=All|Number}} signals whose returns cover all three periods. Right: verdicts for all 212 signals of the data set of Chen and Zimmermann. For 98 single signals the later data are too short to decide, and 60 others were not clear even in our sample. The bars give a fall of 55%; the 59% of the text is the estimate of the study for the years from 2014 on, made by the method of the paper.}}

{{lesson:Buying what rose has held up better}}

{{lesson:A small gain can stay for a century}}

{{lesson:Risk is easier to cut}}

{{chart:paper_to_pocket|From the paper to the pocket|Eight strategies with monthly returns. In six of them the version that can be traded is another one than in the paper: stocks weighted by size, or for trend following the whole gain. So only the distance between the two orange marks is the cost of trading. After costs none is clearly above zero, and one is clearly below.}}

## Reading the order book

An order book lists the orders that wait to buy or to sell: at which price, and for how much. Most fast strategies read it to guess the next price change, and pay the spread and a fee to act on the guess.

{{chart:order_book|An order book in one picture|Drawn example, not data. The height of a bar is the number of units that wait at a price. When one of the two best queues is much shorter than the other, this *imbalance* helps to foretell the next price change.}}

{{lesson:The order book does see ahead}}

{{chart:signal_and_cost|The signals of the order book are real, and far too small|Gain of a round trip that starts 0.1 second after the signal, measured at mid-prices (blue), and what the same round trip costs a regular client of the exchange (orange). Both stand on the same scale. Averages over the contracts. Two of the eight, ROSE and ENJ, have thin books: for the signal from ten levels, walking through the book costs {{v:predictable-horizon|contracts|Contract=BTCUSDT|Book, bp}} basis points in Bitcoin and {{v:predictable-horizon|contracts|Contract=ENJUSDT|Book, bp}} in ENJ. In Bitcoin alone this signal still loses {{v:predictable-horizon|contracts|Contract=BTCUSDT|After regular fees, bp}} a round trip, nearly all of it the two fees. The gap between two futures is traded here in the late contract only; trading both takes four fees. For *lead of another exchange* and *books and trades of three markets* the bars are averages of eight contracts in dollars. The table of all studies shows the one Bitcoin contract of the paper instead, whose book is deep, so there the loss is about 11.}}

{{lesson:At the speed of seconds}}

{{lesson:A forecast is worth at most}}

{{lesson:Ask how far the price goes}}

{{lesson:Orders repeat, and the price does not follow}}

{{lesson:A better score may know nothing}}

{{chart:speed|Some signals keep half of their gain for a second, one loses most of it in a tenth of a second|Gain of a round trip that starts without delay, 0.1 second late, and 1 second late, before any cost. The signal of [cross-impact](../../../papers/integrated-cross-ofi/README.md) is left out: it gains nothing at any speed.}}

{{chart:latency|The backtest gets better while the market gets worse|Following the leading exchange. Left: gain per order if every order got the price that it saw. Right: share of the orders that did. The first point is the week of the paper.}}

{{lesson:A backtest without delay gets better}}

## Waiting in the order book

{{lesson:Whoever waits in the book as a business}}

{{chart:resting_orders|Whoever waits is filled at the wrong moment|What is left of a filled resting order one or ten seconds after the fill, before fees, in five studies. The first bar is the waiting side of all trades, weighted by dollars. The bars differ in horizon, so compare their sign and not their length.}}

{{lesson:A book full of waiting orders}}

{{lesson:It is not the price that is against the maker}}

{{lesson:Knowing where the price goes and standing in front}}

{{lesson:Waiting saves money for somebody who has to trade anyway}}

## Choosing the moment

{{lesson:A weak forecast is worth something}}

{{chart:three_users|The same signal for three people|What the imbalance of the two best queues adds for each of them. The first two bars are averages of the 86 later days; the third also includes the ten days on which the code was written. Whoever has to trade anyway and uses market orders gives up only a somewhat thinner book. Whoever waits first gives up good fills. Whoever need not trade pays for a whole round trip.}}

{{chart:used_up|Four fifths of the news in the book is used up within ten seconds|Share of the move of one minute that has happened by then, after a strong imbalance of the two best queues.}}

## Falls, calendars and mixtures of rules

{{lesson:Buying what fell paid in no form}}

{{lesson:Whoever leaves the market for most days}}

{{lesson:What is left of a famous pattern}}

{{lesson:A gain without costs proves nothing}}

{{lesson:Mixing many rules divides the risk}}

{{lesson:One good year proves nothing}}

## Who pays

{{lesson:Where a gain lasted, the loser}}

{{lesson:Where it went, nobody is seen}}

The table [Questions and answers](#3-answers) names the payer of every study.

## What is still open

{{lesson:The first place in the queue}}

{{lesson:Momentum among coins}}

{{lesson:How long the moment of an order}}

{{lesson:Losers held only in January}}
