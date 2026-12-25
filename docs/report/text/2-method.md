# How a study works

A study works like a clinical trial. The design is public before the data are opened, the test runs once unless something has to be corrected, and the outcome is published whatever it is.

<div class="flow">
<div><b>1 Paper</b>Take the published number and say where it stands.</div>
<div><b>2 Design</b>Fix claim, sample, data, costs and effects in one file.</div>
<div><b>3 Repeat</b>Compute the number again on the paper’s own years.</div>
<div><b>4 Seal</b>Publish the design. Until then the code cannot see later data.</div>
<div><b>5 Open</b>Run the same code once on the later years.</div>
<div><b>6 Explain</b>Costs, who pays, what changed in the market.</div>
<div><b>7 Prove</b>State the argument and its outcome as theorems in Lean.</div>
<div><b>8 Check</b>A second AI agent repeats the numbers and the reasoning.</div>
</div>

## Which papers

The {{n:studies}} papers come from a [list of {{n:catalogue}}](../../../catalogue/README.md) that appeared in a journal or are widely used, and that public data can test. They were chosen because they are well known and because the data exist, with a
weight on order books, and not drawn by lot. So the counts in this report describe these papers and not all of finance. The eight crypto futures of the order book studies were fixed from outside before any
result was known: four of the largest on Binance in April 2023, and the five of an earlier study by other authors, with Bitcoin in both.

## The seal

The most common way to fool oneself with a backtest is to look at the result, change something, and look again. Here the program cuts every table at the
end of the paper’s sample until the design stands in a public commit. Then one command opens the later data and writes down the date, the commit and a
hash of the design. Any later change of the design or of the study’s own code closes the study again, and the next opening leaves a second record. A correction of the
shared statistics does not close a study, but then all numbers are computed again, and the report says so. {{n:opened_once}} of the {{n:studies}} studies were opened once and blindly. The other {{n:not_blind}}, most of them from the first
days of the project, were opened again after a correction or had been seen in part before, and their reports say why.

One set of 96 days of order books was kept apart for a [final test](../../../library/reserve/README.md). It was used once, for the only strategy that had earned something after costs. The
second reader of this test found that a study with a calendar of its own had read prices of seven of these days. Without them the result is the same.

The Git history documents the order of designs and openings. It was written again on 25 December 2026, so that each commit of this project changes one file and names the owner of the repository as
its author. Order, dates and contents are those of the original commits, except that an old access key and files of other people (books, articles, prices, tools) were taken out, with the commits that touched
nothing else, and that commits named in files were translated into the new ones. The chapters name commits of the new history. Anybody can set a date in Git, so the history is a record and not an independent proof.

## What counts as evidence

An average gain means little without its uncertainty. The **t-value** is the gain divided by its standard error: between −2 and 2 it may well be chance, and with few
observations the limit is higher, about two and a half for our order book days. The
**95% interval** is the range of true values that fit the data. The standard errors allow for days and months that depend on each other, and stay honest
in short samples. A program turns the intervals into words, by the same rules for everybody:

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

**After costs** there are three answers: *yes* when the gain is clearly above zero, *no* when it is clearly below, and *not shown* when neither is clear.

## Costs

In doubt we take the higher cost. For most portfolios of stocks it comes from spreads that other researchers measured. For the calendar rules and moving-average timing, which trade a whole index, we charge a twentieth of a percent each way.
That is more than it cost to buy or sell the largest fund on the S&P 500 in 2015. For forecasts of the stock market we charge almost a fifth of a percent. For long-term reversal the cost is our assumption. Where the cost decides the verdict, the report says so. One cost is missing everywhere: public data do not show what it costs to
borrow shares, so strategies that sell stocks short look better here than they are. This saves none of them, because none shows a gain even without that fee.

For order books, each
order of 10,000 dollars walks through the real book 0.1 second after the signal and pays the public fee of that day for a regular client. Resting orders get
several answers, from the front of the queue to its end, because public data do not show places in the queue.

## For specialists

- **Standard errors.** Observations may depend on each other. The long-run variance is the average of the first *B* = 0.4 *n*<sup>2/3</sup> squared cosine-weighted sums, and tests use
  Student’s t with *B* degrees of freedom ([Lazarus, Lewis, Stock and Watson 2018](https://doi.org/10.1080/07350015.2018.1506926)). In simulations the false alarms stay at 5% even with a dozen
  observations. For 86 days of order books that means 7 degrees of freedom.
- **Slopes and ratios.** A few weeks can carry them. So the larger of two errors counts, the one above and White’s with the HC3 correction, and there are never more degrees of freedom
  than dates that carry the estimate.
- **Verdicts.** *Above zero* means that the whole two-sided 95% interval is. *Smaller than before* and *more or less than half* are one-sided tests at 5%. The share that is left has a Fieller interval, which
  allows for the error in the sample as well.
- **Order books.** The observation is the day, averaged over the contracts, and not the trade: events inside a day are not independent. A threshold comes from the four sampled days before. A
  decision may use rows up to its own moment, and the order meets the book 0.1 second later. Each side walks through the real book; the fee is that of a regular client on that day.
- **One main effect.** Each design names one number that decides. The others describe it.
- **Many tests.** {{n:strategies}} strategies were traded on paper. If none earned or lost anything, luck alone would still put about one on the shelf of those that work. After Holm’s correction for all of
  them together one result remains above zero, and it is the one that the final test confirmed.
- **Power.** The {{n:tested}} reports that repeat the paper’s own sample say what their data could have shown: the chance to find the full effect or a halved one, and the smallest effect that would come out in 80% of the cases.

## Who pays

A strategy that wins needs somebody who loses, or who pays for a service. Each report names them or says that none can be seen, says what the data show about them and why they accept
it, and marks what is evidence and what is only a hypothesis.

## What went wrong, and where it is told

- The second readers, who are AI agents too, found mistakes, also in the shared statistics. They were corrected, everything was computed again, and the affected reports say so.
- The first estimate after the opening of [the study that survived](../../../papers/execution-timing/README.md) found no later day, because the program had kept rows of the sealed run. It was
  computed again without a change of the design or the code, so this counts as one opening. A test now looks for this mistake in every study.
- Some weaknesses were found after the data were opened. They were not repaired quietly but written into the section *Deviations and limits* of the study.
