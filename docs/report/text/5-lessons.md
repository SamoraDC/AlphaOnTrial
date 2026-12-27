# What the studies teach

One study can mislead, so this chapter reads the 39 studies side by side. Each lesson links to the studies behind it, and a test compares its numbers with their reports. The words of the trade are explained in the glossary on the last pages.

## Laws lasted, gains shrank

{{lesson:Laws have held up better than trades.}}

{{chart:signals_of_212|Published stock signals lost about half of their gain|Left: average of {{v:publication-decay|groups|Signals=All|Number}} signals whose returns cover all three periods. Right: verdicts for all 212 signals of the data set of Chen and Zimmermann. For 98 single signals the later data are too short to decide, and 60 others were not clear even in our sample. The bars give a fall of 55%; the 59% of the text is the estimate of the study for the years from 2014 on, made by the method of the paper.}}

{{lesson:Momentum has held up better than reversal}}

{{lesson:Industry momentum has made about the same}}

{{lesson:Two old rules still cut risk}}

{{chart:paper_to_pocket|From the paper to the pocket|Eight strategies with monthly returns. In six of them the tradable version is not the one in the paper: it’s value-weighted or, for trend following, the whole gain. So only the distance between the two orange marks is the cost of trading. After costs none is clearly above zero, and one is clearly below.}}

## Reading the order book

An order book lists the orders that wait to buy or to sell, each with its price and its size. Most fast strategies read it to guess the next price change, and they pay the spread and a fee to act on the guess.

{{chart:order_book|An order book in one picture|A drawn example, not data. The height of a bar is the number of units that wait at a price. When one of the two best queues is much shorter than the other, this *imbalance* helps to predict the next price change.}}

{{lesson:The order book sees about a minute ahead.}}

{{chart:signal_and_cost|Order book signals earn a fraction of what a trade costs|Gain of a round trip that starts 0.1 second after the signal, measured at mid-prices (blue), and what the same round trip costs a regular client of the exchange (orange). Both are on the same scale and are averages over the contracts. Two of the eight, ROSE and ENJ, have thin books: for the signal from ten levels, walking through the book costs {{v:predictable-horizon|contracts|Contract=BTCUSDT|Book, bp}} basis points in Bitcoin and {{v:predictable-horizon|contracts|Contract=ENJUSDT|Book, bp}} in ENJ. In Bitcoin alone this signal still loses {{v:predictable-horizon|contracts|Contract=BTCUSDT|After regular fees, bp}} a round trip, nearly all of it the two fees. The gap between two futures is traded here in the late contract only; trading both takes four fees. For *lead of another exchange* and *books and trades of three markets* the bars are averages of eight contracts in dollars. The table of all studies shows the one Bitcoin contract of the paper instead, whose book is deep, so there the loss is about 11.}}

{{lesson:A fast signal is worth a fraction of its fees.}}

{{lesson:If the price moves less than the trade costs}}

{{lesson:Being right 90.8% of the time}}

{{lesson:Predicting order flow doesn't even pay}}

{{lesson:Random numbers bring a larger gain}}

{{chart:speed|Some signals keep half of their gain for a second, one loses most of it in a tenth of a second|Gain of a round trip that starts without delay, 0.1 second late, and 1 second late, before any cost. The signal of [cross-impact](../../../papers/integrated-cross-ofi/README.md) is left out: it gains nothing at any speed.}}

{{chart:latency|The backtest gets better while the market gets worse|Following the leading exchange. Left: gain per order if every order got the price that it saw. Right: share of the orders that did. The first point is the week of the paper.}}

{{lesson:A backtest without delay gets better}}

## Market making

{{lesson:Resting orders lose money before any fee.}}

{{chart:resting_orders|Limit orders are filled at the wrong moment|What is left of a filled resting order one or ten seconds after the fill, before fees, in five studies. The first bar is the passive side of all trades, weighted by dollars. The bars differ in horizon, so compare their sign and not their length.}}

{{lesson:Why is the book full of limit orders}}

{{lesson:The maker's problem is which orders get filled.}}

{{lesson:A market maker who reads the queues still loses}}

## For a client who has to trade anyway

{{lesson:The one rule that survived its costs}}

{{chart:three_users|The same signal for three people|What the imbalance of the two best queues adds for each of them. The first two bars are averages of the 86 later days; the third also includes the ten days on which the code was written. A client who has to trade anyway and uses market orders gives up only a somewhat thinner book. A client who waits first with a limit order gives up good fills. A trader who need not trade pays for a whole round trip.}}

{{chart:used_up|Four fifths of the news in the book is used up within ten seconds|Share of the move of one minute that has happened by then, after a strong imbalance of the two best queues.}}

{{lesson:A limit order first is 20% to 30% cheaper}}

## Falls, calendars and mixtures of rules

{{lesson:We tried four ways of buying what had fallen}}

{{lesson:Calendar rules now sit out days that pay.}}

{{lesson:When a famous pattern survives}}

{{lesson:Before costs 41.8% a year}}

{{lesson:Mixing 100 formulas divides the risk}}

{{lesson:One good year proves nothing.}}

## Who pays

{{lesson:Where a gain lasted, the losing side}}

{{lesson:Where a gain went away}}

The table [Questions and answers](#3-answers) says for each study who pays.

## Still open

{{lesson:The first place in the queue}}

{{lesson:Momentum among coins}}

{{lesson:How long the saving from choosing the moment}}

{{lesson:Old losers, held only in January}}
