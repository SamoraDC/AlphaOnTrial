# How a study works

A study works like a clinical trial. The design is public before the data are opened, the test runs once, and the outcome is published whatever it is.

<div class="flow">
<div><b>1 Paper</b>Take the published number, with its table and page.</div>
<div><b>2 Design</b>Fix claim, sample, data, costs and effects in one file.</div>
<div><b>3 Repeat</b>Compute the number again on the paper’s own years.</div>
<div><b>4 Seal</b>Publish the design. Until then the code cannot see later data.</div>
<div><b>5 Open</b>Run the same code once on the later years.</div>
<div><b>6 Explain</b>Costs, who pays, what changed in the market.</div>
<div><b>7 Prove</b>State the argument and its outcome as theorems in Lean.</div>
<div><b>8 Check</b>A second reader repeats the numbers and the reasoning.</div>
</div>

## The seal

The most common way to fool oneself with a backtest is to look at the result, change something, and look again. Here the program cuts every table at the
end of the paper’s sample until the design stands in a public commit. Then one command opens the later data and writes down the date, the commit and a
hash of the design. Any later change of the design or the code closes the study again and leaves a second record. {{n:opened_once}} of the {{n:studies}} studies were opened
once. The others, most of them from the first days of the project, were opened again after a correction or had been seen in part before, and their reports say why.

One set of 96 days of order books was kept apart for a [final test](../../library/reserve/README.md). It was used once, for the only strategy that had earned something after costs. The
second reader of this test found that a study with a calendar of its own had read prices of seven of these days. Without them the result is the same.

## What counts as evidence

An average gain means little without its uncertainty. The **t-value** is the gain divided by its standard error: between −2 and 2 it may well be chance. The
**95% interval** is the range of true values that fit the data. The standard errors allow for days and months that depend on each other, and stay honest
in short samples. A program turns the intervals into words, by the same rules for everybody:

| Word | Meaning |
| --- | --- |
| reproduced | 75% to 133% of the published size, and above zero unless the paper’s own number was not |
| partly | above zero but another size, or the right size but not clearly above zero |
| holds | later data: above zero, and more than half of the effect in the sample |
| still positive | above zero, but neither *more than half* nor *smaller than before* can be shown |
| decayed | above zero, but clearly smaller than in the sample |
| inconclusive | not clearly above zero, but half of the effect or more may still be there |
| mostly gone, absent | not above zero, and clearly less than half of the effect |
| reversed | clearly below zero |
| present | above zero in another market, when the paper’s own data are not public |
| nothing to follow | our own number in the paper’s sample was not clearly above zero, so there is nothing to lose |

**After costs** there are three answers: *yes* when the gain is clearly above zero, *no* when it is clearly below, and *not shown* when neither is clear.

## Costs

Every cost has a source and is chosen on the safe side. For portfolios of stocks it comes from spreads that other researchers measured. For order books, each
order of 10,000 dollars walks through the real book 0.1 second after the signal and pays the public fee of that day for a regular client. Resting orders get
several answers, from the front of the queue to its end, because public data do not show places in the queue.

## For specialists

- **Standard errors.** Observations may depend on each other. The long-run variance is the average of the first *B* = 0.4 *n*^(2/3) squared cosine-weighted sums, and tests use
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
- **Power.** Each report says what its data could have shown: the chance to find the full effect or a halved one, and the smallest effect that would come out in 80% of the cases.

## Who pays

A strategy that wins needs somebody who loses, or who pays for a service. Each report names them, says what the data show about them and why they accept
it, and marks what is evidence and what is only a hypothesis.

## What went wrong, and where it is told

- The second readers found mistakes, also in the shared statistics. They were corrected, everything was computed again, and the affected reports say so.
- The first opening of [the study that survived](../../papers/execution-timing/README.md) saw no later day, because the program had kept rows of the sealed run. It was run again without a
  change of the code. A test now looks for this mistake in every study.
- Some weaknesses were found after the data were opened. They were not repaired quietly but written into the section *Deviations and limits* of the study.
