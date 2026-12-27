# How a study works

The easiest way to fool yourself with a backtest is to look at the result, change something, and look again. So a study here works like a clinical trial. The design is public before the later
data are opened, the test runs once unless something has to be corrected, and the outcome is published whatever it is.

<div class="flow">
<div><b>1 Paper</b>Take the published number, with the table it comes from.</div>
<div><b>2 Design</b>Fix claim, sample, data, costs and effects in one file.</div>
<div><b>3 Repeat</b>Compute the number again on the paper’s own years.</div>
<div><b>4 Seal</b>Publish the design. Until then the code cannot see later data.</div>
<div><b>5 Open</b>Run the same code once on the later years.</div>
<div><b>6 Explain</b>Costs, who pays, what changed in the market.</div>
<div><b>7 Prove</b>State the argument and its outcome as theorems in Lean.</div>
<div><b>8 Check</b>A second AI agent goes over the numbers and the reasoning.</div>
</div>

## Which papers

The {{n:studies}} papers come from a [list of {{n:catalogue}}](../../../catalogue/README.md) that appeared in a journal or are widely used, and that public data can test. We chose them because they are well known and the
data exist, and we gave extra weight to order books. They aren’t a random sample, so the counts in this report describe these papers and can’t be read as counts for all of finance. The eight crypto
futures of the order book studies were fixed before any result was known: four of the largest on Binance in April 2023, and the five of an earlier study by other authors, with Bitcoin in both.

## The seal

Until the design stands in a public commit, the program cuts every table at the end of the paper’s sample. Then one command opens the later data and writes down the date, the commit and a hash of the design. Any later
change to the design or to the study’s own code locks the data again, and the next opening leaves a second record. A correction of the shared statistics doesn’t lock a study, but then all numbers are
computed again, and the report says so.

Of the {{n:studies}} studies, {{n:opened_once}} were opened once. The other {{n:not_blind}}, most of them from the first days of the project, were opened again after a correction or had been seen in part before. Their reports
give the reason.

Even the {{n:opened_once}} are less than blind. The papers are famous, so what became of some results was known in general, and {{n:shared_days}} of these studies use the same days of the same order books. The designs that came later knew how the
earlier studies on those days had ended. The seal stops us from changing a rule after seeing its number. It can’t erase what we knew.

We also kept 96 days of order books apart for a [final test](../../../library/reserve/README.md). It was used once, for the only strategy that had earned something after costs. The review of this test found that a study with a
calendar of its own had read prices of seven of these days. Without them the result is the same.

Who can confirm the order? The Git history shows it, but anybody can set a date in Git. GitHub’s own log of pushes is a better witness, because it has its own clock and can’t be edited by the owner of a repository. In
all {{n:opened_once}} studies that were opened once, it has the design online before the result ([the times](../../../catalogue/pushes.csv)). The history was also rewritten once, on 25 December 2026, so that each commit changes one
file and names me as its author, and to take out an old access key and files of other people. Order, dates and contents are those of the original commits, apart from those files and the commits that touched
nothing else. The chapters name commits of the new history. The repository [describes the rewriting](../../../docs/STANDARD.md#the-history).

## What counts as evidence

An average gain means little without its uncertainty. The **t-value** is the gain divided by its standard error. Between −2 and 2 it may well be chance, and with few observations the limit is higher: about {{n:book_limit}} for our
order book days. The **95% interval** is the range of true values that fit the data. The standard errors allow for days and months that depend on each other, and they stay honest in short samples. A script
turns the intervals into words, by the same rules for all studies:

| Word | Meaning |
| --- | --- |
| reproduced | 75% to 133% of the published size, and above zero unless the paper’s own number was not |
| partly | above zero but another size, or the right size but not clearly above zero |
| not reproduced | neither of the two |
| not testable | the paper’s own result cannot be repeated from public data |
| holds | later data: above zero, and more than half of the effect in the sample |
| still positive | above zero, but neither *more than half* nor *smaller than before* can be shown |
| decayed | above zero, but clearly smaller than in the sample |
| inconclusive | not clearly above zero, but half of the effect or more may still be there |
| mostly gone | not above zero, and clearly less than half of the effect in the sample |
| absent | another market: not above zero, and clearly less than half of the published size; a smaller effect may still be there |
| reversed | clearly below zero |
| present | above zero in another market, when the paper’s own data are not public |
| too few data | fewer than 24 later observations |
| nothing to follow | our own number in the paper’s sample was not clearly above zero, so there is nothing to lose |

After costs there are three answers: *yes* when the gain is clearly above zero, *no* when it is clearly below, and *not shown* when neither is clear.

## Costs

When in doubt we use the higher cost. For most stock portfolios it comes from spreads that other researchers measured. For the calendar rules and moving-average timing, which trade a whole index, we charge 5 basis
points each way, more than it cost to trade the largest fund on the S&P 500 in 2015. For forecasts of the stock market we charge almost 20. For long-term reversal the cost is our own assumption. The
reports say where the cost decides the verdict.

One cost is missing everywhere. Public data don’t show what it costs to borrow shares, so strategies that sell stocks short look better here than they are. This saves none of them, because none shows a gain even
without that fee.

For order books, an order of 10,000 dollars walks through the real book 0.1 second after the signal and pays the public fee of that day for a regular client. A resting order gets several answers, from the
front of the queue to its end, because public data don’t show places in the queue. The [market behind these studies](../../../docs/EXCHANGES.md) has a page of its own.

## For specialists

- The long-run variance is the average of the first *B* = 0.4 *n*<sup>2/3</sup> squared cosine-weighted sums, and tests use Student’s t with *B* degrees of freedom ([Lazarus, Lewis, Stock and Watson 2018](https://doi.org/10.1080/07350015.2018.1506926)). In simulations the
  false alarms stay at 5% even with a dozen observations. For 86 days of order books that means 7 degrees of freedom.
- Slopes and ratios can rest on a few weeks. There the larger of two errors counts, the one above and White’s with the HC3 correction, and there are never more degrees of freedom than dates that carry the estimate.
- *Above zero* means that the whole two-sided 95% interval is. *Smaller than before* and *more or less than half* are one-sided tests at 5%. The share that is left has a Fieller interval, which allows for the error in the
  sample as well.
- In the order book studies the observation is the day, averaged over the contracts, and not the trade, because events inside a day are not independent. A threshold comes from the four sampled days before. A decision may use rows up
  to its own moment, and the order meets the book 0.1 second later. Both sides of a round trip walk through the real book.
- Each design names one number that decides. The others describe it.
- {{n:strategies}} strategies were traded on paper. If none earned or lost anything, luck alone would still make about one look like a winner. After Holm’s correction for all of them together one result remains above zero, and it is
  the one that the final test confirmed.
- The {{n:tested}} reports that repeat the paper’s own sample say what their data could have shown: the chance to find the full effect or a halved one, and the smallest effect that would come out in 80% of the cases.

## Who pays

If a strategy wins, somebody loses, or pays for a service. The reports try to name the losing side, show what the data say about it and why it accepts the loss, and keep evidence apart from guesses. Sometimes there is nobody to
name.

## Errors we made

The reviewers, who are AI agents too, found mistakes, some of them in the shared statistics. In the study of [published signals](../../../papers/publication-decay/README.md), for example, the first standard error was too small in short
periods. After that and a second error were fixed, the number of signals clearly above zero fell from 64 to {{n:signals_above}}. The estimates themselves did not move. We computed everything again.

In [the study that survived](../../../papers/execution-timing/README.md), the first estimate after the opening found no later day at all, because the program had kept rows of the sealed run. It was computed again without a change to the
design or the code, so this counts as one opening. A test now looks for this mistake in every study.

Some weaknesses turned up only after the data were open. We did not repair them quietly. They are in the section *Deviations and limits* of the study.
