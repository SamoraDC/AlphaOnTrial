# Does publication destroy a signal?

McLean and Pontiff (2016), [Does Academic Research Destroy Stock Return Predictability?](https://doi.org/10.1111/jofi.12365),
*Journal of Finance* 71(1), 5–32.

<!-- results: written by `python -m paperlab report`, do not edit -->
| Reproduction | After the sample | Tradable after costs |
| --- | --- | --- |
| **reproduced** | **sealed** | **sealed** |

| Estimate (t) | Published | Ours, in sample |
| --- | ---: | ---: |
| | 1926-01 to 2013-12 | 1926-01 to 2013-12 |
| **Fall of the average signal after publication**, % of its in-sample return | 57.9 (3.7) | 48.5 (4.2) |
| Fall between the end of the sample and publication, % of its in-sample return | 25.8 (1.9) | 33.6 (3.6) |
| Extra fall that comes with publication, % of its in-sample return | 32.1 (2.3) | 14.9 (1.3) |
| Fall after publication, against signals not yet published in the same month, % of its in-sample return | 53.3 (2.5) | 38.3 (2.6) |
| Average return after publication, % per month | 0.26 | 0.33 (4.6) |
| Part earned on the short side after publication, % per month |  | 0.18 (2.3) |

![Fall of the average signal after publication in blocks of years](results/effect.svg)

Data: 5 public files, addresses and hashes in `results/results.json`. The later data are still sealed.
<!-- /results -->

## Deviations and limits

- **What was known when the design was written.** The paper's own results end in 2013. On the same day an AI agent
  surveying data sources had computed later averages for these signals; its summary, which the author of this design
  read, named six that looked strong since 2015 (SmileSlope, EarningsStreak, XFIN, ShareIss1Y, ShareIss5Y, roaq and GP).
  The design makes no choice that depends on a signal.
