# The 212 signals

Each row is one published stock signal, judged by [the same rules as the studies](../../library/SCOREBOARD.md#what-the-verdicts-mean). Chen and
Zimmermann built the portfolios with the method of each paper. Returns are long minus short, in percent per month before costs. "After the sample"
starts in the year after the paper's data end and runs to December 2025. "Left" is given only for signals that were clearly above zero in the paper's
own years. The costs are estimates and exist only for some signals. [`results/signals.csv`](results/signals.csv) has more columns.

<!-- table signals: Signal, What it is, Paper, Journal, Sample, In sample %, In sample t, After sample %, After sample t, Left %, After costs %, Verdict -->
| Signal | What it is | Paper | Journal | Sample | In sample % | In sample t | After sample % | After sample t | Left % | After costs % | Verdict |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Activism1 | Takeover vulnerability | Cremers and Nair (2005) | JF | 1990–2001 | 0.23 | 1.27 | −0.059 | −0.28 |  |  | nothing to follow |
| Activism2 | Active shareholders | Cremers and Nair (2005) | JF | 1990–2001 | 0.43 | 0.84 | 0.82 | 2.15 |  |  | nothing to follow |
| DelBreadth | Breadth of ownership | Chen, Hong and Stein (2002) | JFE | 1979–1998 | 0.69 | 3.94 | 0.51 | 2.00 | 74.5 | 0.40 | inconclusive |
| IO_ShortInterest | Inst own among high short interest | Asquith Pathak and Ritter (2005) | JFE | 1980–2002 | 2.20 | 2.95 | 5.05 | 3.44 | 229 |  | holds |
| RIO_Disp | Inst Own and Forecast Dispersion | Nagel (2005) | JFE | 1980–2003 | 0.60 | 1.93 | 0.23 | 1.15 |  |  | nothing to follow |
| RIO_MB | Inst Own and Market to Book | Nagel (2005) | JFE | 1980–2003 | 0.88 | 2.78 | 0.023 | 0.16 | 2.62 |  | mostly gone |
| RIO_Turnover | Inst Own and Turnover | Nagel (2005) | JFE | 1980–2003 | 0.65 | 1.53 | 0.18 | 0.67 |  |  | nothing to follow |
| RIO_Volatility | Inst Own and Idio Vol | Nagel (2005) | JFE | 1980–2003 | 1.00 | 2.71 | 0.67 | 2.26 | 66.8 |  | still positive |
| AM | Total assets to market | Fama and French (1992) | JF | 1963–1990 | 0.63 | 2.87 | 0.51 | 1.34 | 80.6 | 0.38 | inconclusive |
| AbnormalAccruals | Abnormal Accruals | Xie (2001) | AR | 1971–1992 | 0.52 | 4.82 | −0.078 | −0.50 | −14.9 | −0.35 | mostly gone |
| Accruals | Accruals | Sloan (1996) | AR | 1962–1991 | 0.69 | 5.33 | 0.17 | 1.28 | 24.4 | 0.036 | inconclusive |
| AccrualsBM | Book-to-market and accruals | Bartov and Kim (2004) | RFQA | 1980–1998 | 1.48 | 3.61 | 1.07 | 2.29 | 72.7 |  | still positive |
| AdExp | Advertising Expense | Chan, Lakonishok and Sougiannis (2001) | JF | 1975–1996 | 0.67 | 2.16 | 0.28 | 0.97 | 41.6 | 0.16 | inconclusive |
| AssetGrowth | Asset growth | Cooper, Gulen and Schill (2008) | JF | 1968–2003 | 1.51 | 5.47 | 0.28 | 0.98 | 18.6 | 0.15 | inconclusive |
| BM | Book to market, original (Stattman 1980) | Stattman (1980) | Other | 1962–1976 | 1.16 | 4.07 | 0.64 | 2.36 | 55.8 | 0.42 | still positive |
| BMdec | Book to market using December ME | Fama and French (1992) | JF | 1963–1990 | 0.96 | 5.06 | 0.59 | 2.51 | 61.5 | 0.36 | still positive |
| BPEBM | Leverage component of BM | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.22 | 2.09 | −0.027 | −0.20 | −12.1 |  | inconclusive |
| BookLeverage | Book leverage (annual) | Fama and French (1992) | JF | 1963–1990 | 0.25 | 2.01 | −0.020 | −0.067 |  | −0.17 | nothing to follow |
| BrandInvest | Brand capital investment | Belo, Lin and Vitorino (2014) | RED | 1975–2010 | 0.58 | 1.73 | −0.57 | −1.15 |  | −0.64 | nothing to follow |
| CBOperProf | Cash-based operating profitability | Ball et al. (2016) | JFE | 1963–2014 | 0.47 | 2.65 | 0.60 | 2.83 | 128 |  | still positive |
| CF | Cash flow to market | Lakonishok, Shleifer, Vishny (1994) | JF | 1968–1990 | 0.82 | 3.70 | 0.24 | 0.74 | 29.3 | 0.14 | inconclusive |
| Cash | Cash to assets | Palazzo (2012) | JFE | 1972–2009 | 0.69 | 1.97 | 0.062 | 0.093 |  | −0.050 | nothing to follow |
| CashProd | Cash Productivity | Chandrashekar and Rao (2009) | WP | 1963–2003 | 0.53 | 2.44 | 0.071 | 0.23 | 13.4 | 0.0089 | inconclusive |
| ChAssetTurnover | Change in Asset Turnover | Soliman (2008) | AR | 1984–2002 | 0.29 | 6.37 | 0.092 | 1.14 | 31.6 |  | inconclusive |
| ChEQ | Growth in book equity | Lockwood and Prombutr (2010) | JFR | 1964–2007 | 0.57 | 3.09 | 0.39 | 1.60 | 69.4 | 0.27 | inconclusive |
| ChInv | Inventory Growth | Thomas and Zhang (2002) | RAS | 1970–1997 | 0.76 | 6.22 | 0.37 | 1.71 | 48.0 | 0.19 | inconclusive |
| ChInvIA | Change in capital inv (ind adj) | Abarbanell and Bushee (1998) | AR | 1974–1988 | 0.49 | 9.16 | 0.27 | 2.20 | 54.0 | −0.023 | decayed |
| ChNNCOA | Change in Net Noncurrent Op Assets | Soliman (2008) | AR | 1984–2002 | 0.36 | 4.55 | 0.027 | 0.36 | 7.43 | −0.12 | mostly gone |
| ChNWC | Change in Net Working Capital | Soliman (2008) | AR | 1984–2002 | 0.15 | 2.07 | −0.0098 | −0.13 |  |  | nothing to follow |
| ChTax | Change in Taxes | Thomas and Zhang (2011) | JAR | 1977–2006 | 1.05 | 8.22 | 0.41 | 3.06 | 39.2 | 0.30 | decayed |
| CompEquIss | Composite equity issuance | Daniel and Titman (2006) | JF | 1968–2003 | 0.24 | 1.90 | 0.33 | 3.41 |  |  | nothing to follow |
| CompositeDebtIssuance | Composite debt issuance | Lyandres, Sun and Zhang (2008) | RFS | 1970–2005 | 0.31 | 4.49 | 0.16 | 1.60 | 50.6 | 0.083 | inconclusive |
| ConvDebt | Convertible debt indicator | Valta (2016) | JFQA | 1985–2012 | 0.38 | 3.30 | 0.31 | 1.70 | 81.8 |  | inconclusive |
| DebtIssuance | Debt Issuance | Spiess and Affleck-Graves (1999) | JFE | 1975–1989 | 0.16 | 1.84 | 0.25 | 2.26 |  |  | nothing to follow |
| DelCOA | Change in current operating assets | Richardson et al. (2005) | JAE | 1962–2001 | 0.53 | 5.06 | 0.17 | 0.88 | 32.8 | 0.012 | inconclusive |
| DelCOL | Change in current operating liabilities | Richardson et al. (2005) | JAE | 1962–2001 | 0.35 | 3.96 | 0.15 | 1.04 | 43.0 | −0.021 | inconclusive |
| DelDRC | Deferred Revenue | Prakash and Sinha (2013) | CAR | 2002–2007 | 0.71 | 1.70 | 0.11 | 0.68 |  | −0.014 | nothing to follow |
| DelEqu | Change in equity to assets | Richardson et al. (2005) | JAE | 1963–2001 | 0.48 | 2.71 | 0.44 | 1.45 | 91.2 | 0.29 | inconclusive |
| DelFINL | Change in financial liabilities | Richardson et al. (2005) | JAE | 1962–2001 | 0.71 | 9.84 | 0.23 | 2.18 | 32.7 | 0.10 | decayed |
| DelLTI | Change in long-term investment | Richardson et al. (2005) | JAE | 1962–2001 | 0.16 | 2.12 | 0.17 | 2.02 | 105 | 0.052 | inconclusive |
| DelNetFin | Change in net financial assets | Richardson et al. (2005) | JAE | 1962–2001 | 0.54 | 8.17 | −0.015 | −0.12 | −2.81 | −0.15 | mostly gone |
| DivYieldST | Predicted div yield next month | Litzenberger and Ramaswamy (1979) | JFE | 1936–1977 | 0.56 | 3.23 | 0.61 | 7.91 | 109 |  | holds |
| EBM | Enterprise component of BM | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.30 | 2.94 | 0.13 | 1.19 | 43.7 | 0.074 | inconclusive |
| EP | Earnings-to-Price Ratio | Basu (1977) | JF | 1957–1971 | 0.37 | 1.97 | 0.27 | 1.93 |  | 0.19 | nothing to follow |
| EarnSupBig | Earnings surprise of big firms | Hou (2007) | RFS | 1972–2001 | 0.35 | 2.24 | 0.31 | 1.57 | 88.6 |  | inconclusive |
| EarningsConsistency | Earnings consistency | Alwathainani (2009) | BAR | 1971–2002 | 0.20 | 1.99 | 0.31 | 1.71 |  |  | nothing to follow |
| EarningsStreak | Earnings surprise streak | Loh and Warachka (2012) | MS | 1987–2009 | 1.09 | 8.04 | 0.62 | 3.92 | 56.8 |  | decayed |
| EarningsSurprise | Earnings Surprise | Foster, Olsen and Shevlin (1984) | AR | 1974–1981 | 1.16 | 6.11 | 0.44 | 4.26 | 37.7 | −0.020 | decayed |
| EntMult | Enterprise Multiple | Loughran and Wellman (2011) | JFQA | 1963–2009 | 0.85 | 3.77 | 0.20 | 0.53 | 23.6 | 0.12 | inconclusive |
| EquityDuration | Equity Duration | Dechow, Sloan and Soliman (2004) | RAS | 1962–1998 | 0.60 | 3.00 | 0.30 | 0.79 | 50.3 | 0.26 | inconclusive |
| FR | Pension Funding Status | Franzoni and Marin (2006) | JF | 1980–2002 | 0.28 | 1.56 | −0.46 | −1.29 |  |  | nothing to follow |
| Frontier | Efficient frontier index | Nguyen and Swanson (2009) | JFQA | 1980–2003 | 2.08 | 6.20 | 0.80 | 1.41 | 38.3 | 0.71 | inconclusive |
| GP | gross profits / total assets | Novy-Marx (2013) | JFE | 1963–2010 | 0.30 | 1.89 | 0.80 | 3.74 |  | 0.78 | nothing to follow |
| GrAdExp | Growth in advertising expenses | Lou (2014) | RFS | 1974–2010 | 0.40 | 3.28 | 0.12 | 0.49 | 29.5 |  | inconclusive |
| GrLTNOA | Growth in long term operating assets | Fairfield, Whisenant and Yohn (2003) | AR | 1964–1993 | 0.36 | 2.80 | 0.016 | 0.15 | 4.39 | −0.082 | inconclusive |
| GrSaleToGrInv | Sales growth over inventory growth | Abarbanell and Bushee (1998) | AR | 1974–1988 | 0.30 | 4.07 | 0.096 | 1.01 | 32.0 | −0.16 | inconclusive |
| GrSaleToGrOverhead | Sales growth over overhead growth | Abarbanell and Bushee (1998) | AR | 1974–1988 | −0.034 | −0.20 | −0.048 | −0.46 |  |  | nothing to follow |
| IntanBM | Intangible return using BM | Daniel and Titman (2006) | JF | 1968–2003 | 0.39 | 1.88 | 0.11 | 0.41 |  | 0.049 | nothing to follow |
| IntanCFP | Intangible return using CFtoP | Daniel and Titman (2006) | JF | 1968–2003 | 0.51 | 2.71 | 0.19 | 0.76 | 38.0 | 0.13 | inconclusive |
| IntanEP | Intangible return using EP | Daniel and Titman (2006) | JF | 1968–2003 | 0.41 | 2.23 | 0.13 | 0.71 | 30.5 | 0.049 | inconclusive |
| IntanSP | Intangible return using Sale2P | Daniel and Titman (2006) | JF | 1968–2003 | 0.67 | 3.29 | 0.51 | 1.33 | 75.5 | 0.41 | inconclusive |
| InvGrowth | Inventory Growth | Belo and Lin (2012) | RFS | 1965–2009 | 0.85 | 4.81 | 0.31 | 1.51 | 36.9 |  | inconclusive |
| InvestPPEInv | change in ppe and inv/assets | Lyandres, Sun and Zhang (2008) | RFS | 1970–2005 | 0.80 | 6.62 | 0.099 | 0.86 | 12.4 | −0.023 | mostly gone |
| Investment | Investment to revenue | Titman, Wei and Xie (2004) | JFQA | 1973–1996 | 0.24 | 1.69 | 0.14 | 0.88 |  | 0.077 | nothing to follow |
| Leverage | Market leverage | Bhandari (1988) | JF | 1952–1981 | 0.36 | 2.53 | 0.41 | 1.25 | 113 | 0.059 | inconclusive |
| MS | Mohanram G-score | Mohanram (2005) | RAS | 1978–2001 | 1.15 | 5.01 | 0.44 | 2.01 | 38.3 |  | inconclusive |
| MeanRankRevGrowth | Revenue Growth Rank | Lakonishok, Shleifer, Vishny (1994) | JF | 1968–1990 | 0.55 | 3.61 | 0.046 | 0.36 | 8.35 | −0.022 | inconclusive |
| NOA | Net Operating Assets | Hirshleifer et al. (2004) | JAE | 1964–2002 | 1.10 | 4.59 | 0.17 | 0.50 | 15.3 | 0.093 | inconclusive |
| NetDebtFinance | Net debt financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 0.73 | 5.90 | 0.55 | 3.42 | 75.1 | 0.41 | still positive |
| NetDebtPrice | Net debt to price | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.52 | 2.25 | 0.30 | 0.73 | 57.6 | 0.17 | inconclusive |
| NetEquityFinance | Net equity financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 0.68 | 2.16 | 0.86 | 2.50 | 127 | 0.78 | still positive |
| NetPayoutYield | Net Payout Yield | Boudoukh et al. (2007) | JF | 1984–2003 | 0.67 | 2.11 | 0.67 | 2.17 |  | 0.56 | nothing to follow |
| NumEarnIncrease | Earnings streak length | Loh and Warachka (2012) | MS | 1987–2009 | 0.50 | 5.35 | 0.31 | 2.03 | 62.4 |  | inconclusive |
| OPLeverage | Operating leverage | Novy-Marx (2011) | ROF | 1963–2008 | 0.36 | 2.12 | 0.23 | 0.50 | 63.4 | 0.17 | inconclusive |
| OScore | O Score | Dichev (1998) | JF | 1981–1995 | 1.03 | 2.60 | 1.02 | 2.84 | 99.1 |  | still positive |
| OperProf | operating profits / book equity | Fama and French (2006) | JFE | 1977–2003 | 0.72 | 2.07 | 0.40 | 1.70 |  | 0.38 | nothing to follow |
| OperProfRD | Operating profitability R&D adjusted | Ball et al. (2016) | JFE | 1963–2014 | 0.31 | 1.22 | 0.82 | 2.14 |  |  | nothing to follow |
| OrderBacklog | Order backlog | Rajgopal, Shevlin, Venkatachalam (2003) | RAS | 1981–1999 | 0.50 | 2.25 | −0.31 | −1.55 | −61.8 | −0.38 | mostly gone |
| OrderBacklogChg | Change in order backlog | Baik and Ahn (2007) | Other | 1971–1999 | 0.36 | 2.58 | 0.52 | 2.03 | 143 |  | inconclusive |
| OrgCap | Organizational capital | Eisfeldt and Papanikolaou (2013) | JF | 1970–2008 | 0.39 | 2.19 | 0.16 | 0.80 | 41.7 |  | inconclusive |
| PS | Piotroski F-score | Piotroski (2000) | JAR | 1976–1996 | 1.05 | 2.90 | 0.58 | 1.12 | 55.2 |  | inconclusive |
| PayoutYield | Payout Yield | Boudoukh et al. (2007) | JF | 1984–2003 | 0.67 | 3.78 | 0.24 | 0.99 | 35.8 |  | inconclusive |
| PctAcc | Percent Operating Accruals | Hafzalla, Lundholm, Van Winkle (2011) | AR | 1989–2008 | 0.47 | 3.36 | 0.13 | 0.77 | 28.2 | 0.073 | inconclusive |
| PctTotAcc | Percent Total Accruals | Hafzalla, Lundholm, Van Winkle (2011) | AR | 1989–2008 | 0.51 | 4.32 | 0.22 | 1.09 | 42.8 | 0.081 | inconclusive |
| PredictedFE | Predicted Analyst forecast error | Frankel and Lee (1998) | JAE | 1979–1993 | 0.39 | 1.14 | −0.0021 | −0.010 |  |  | nothing to follow |
| RD | R&D over market cap | Chan, Lakonishok and Sougiannis (2001) | JF | 1975–1995 | 1.01 | 3.46 | 0.67 | 1.27 | 65.8 |  | inconclusive |
| RDAbility | R&D ability | Cohen, Diether and Malloy (2013) | RFS | 1980–2009 | 0.30 | 1.37 | 0.27 | 1.20 |  |  | nothing to follow |
| RDS | Real dirty surplus | Landsman et al. (2011) | AR | 1976–2003 | 0.50 | 3.51 | −0.066 | −0.45 | −13.1 | −0.12 | mostly gone |
| RDcap | R&D capital-to-assets | Li (2011) | RFS | 1980–2007 | 0.43 | 1.48 | −0.00091 | −0.0021 |  | −0.25 | nothing to follow |
| RevenueSurprise | Revenue Surprise | Jegadeesh and Livnat (2006) | JAE | 1987–2003 | 0.73 | 5.56 | 0.41 | 3.09 | 55.2 |  | decayed |
| RoE | net income / book equity | Haugen and Baker (1996) | JFE | 1979–1993 | 0.33 | 2.02 | 0.36 | 1.67 |  |  | nothing to follow |
| SP | Sales-to-price | Barbee, Mukherji and Raines (1996) | FAJ | 1979–1991 | 0.72 | 1.49 | 0.92 | 2.59 |  | 0.77 | nothing to follow |
| ShareIss1Y | Share issuance (1 year) | Pontiff and Woodgate (2008) | JF | 1970–2003 | 0.69 | 3.23 | 0.93 | 2.64 | 136 | 0.82 | still positive |
| ShareIss5Y | Share issuance (5 year) | Daniel and Titman (2006) | JF | 1968–2003 | 0.51 | 2.79 | 0.82 | 2.76 | 160 |  | holds |
| ShareRepurchase | Share repurchases | Ikenberry, Lakonishok, Vermaelen (1995) | JFE | 1980–1990 | 0.30 | 3.26 | 0.22 | 1.51 | 72.8 |  | inconclusive |
| SurpriseRD | Unexpected R&D increase | Eberhart, Maxwell and Siddique (2004) | JF | 1974–2001 | 0.29 | 2.31 | −0.027 | −0.20 | −9.24 |  | inconclusive |
| Tax | Taxable income to income | Lev and Nissim (2004) | AR | 1973–2000 | 0.43 | 2.66 | 0.36 | 4.15 | 82.2 |  | still positive |
| TotalAccruals | Total accruals | Richardson et al. (2005) | JAE | 1962–2001 | 0.30 | 2.14 | 0.10 | 0.37 | 33.9 | −0.031 | inconclusive |
| VarCF | Cash-flow  to price variance | Haugen and Baker (1996) | JFE | 1979–1993 | −0.59 | −1.94 | −0.056 | −0.13 |  |  | nothing to follow |
| XFIN | Net external financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 1.07 | 2.92 | 1.22 | 3.31 | 114 | 1.11 | still positive |
| cfp | Operating Cash flows to price | Desai, Rajgopal, Venkatachalam (2004) | AR | 1973–1997 | 0.33 | 1.65 | 0.66 | 1.46 |  | 0.47 | nothing to follow |
| dNoa | change in net operating assets | Hirshleifer, Hou, Teoh, Zhang (2004) | JAE | 1964–2002 | 1.06 | 7.07 | 0.24 | 1.24 | 22.3 | 0.094 | inconclusive |
| grcapx | Change in capex (two years) | Anderson and Garcia-Feijoo (2006) | JF | 1976–1999 | 0.51 | 4.20 | 0.27 | 2.34 | 53.6 | 0.097 | still positive |
| grcapx3y | Change in capex (three years) | Anderson and Garcia-Feijoo (2006) | JF | 1976–1999 | 0.60 | 3.79 | 0.18 | 1.50 | 30.0 | 0.018 | inconclusive |
| realestate | Real estate holdings | Tuzel (2010) | RFS | 1971–2005 | 0.28 | 1.91 | 0.17 | 0.68 |  |  | nothing to follow |
| roaq | Return on assets (qtrly) | Balakrishnan, Bartov and Faurel (2010) | JAE | 1976–2005 | 1.57 | 4.05 | 1.14 | 2.50 | 72.4 | 0.95 | still positive |
| tang | Tangibility | Hahn and Lee (2009) | JF | 1973–2001 | 0.69 | 2.24 | 0.16 | 0.42 | 23.3 | 0.10 | inconclusive |
| AOP | Analyst Optimism | Frankel and Lee (1998) | JAE | 1975–1993 | 0.35 | 1.38 | 0.045 | 0.40 |  | −0.19 | nothing to follow |
| AnalystRevision | EPS forecast revision | Hawkins, Chamberlin, Daniel (1984) | FAJ | 1975–1980 | 0.96 | 3.25 | 0.59 | 5.41 | 61.7 |  | still positive |
| AnalystValue | Analyst Value | Frankel and Lee (1998) | JAE | 1975–1993 | 0.22 | 0.96 | 0.27 | 0.67 |  |  | nothing to follow |
| ChForecastAccrual | Change in Forecast and Accrual | Barth and Hutton (2004) | RAS | 1981–1996 | 0.37 | 6.14 | 0.099 | 1.96 | 27.0 |  | inconclusive |
| ChNAnalyst | Decline in Analyst Coverage | Scherbina (2008) | ROF | 1982–2005 | 0.62 | 2.25 | 0.11 | 0.62 | 17.5 |  | inconclusive |
| ChangeInRecommendation | Change in recommendation | Jegadeesh et al. (2004) | JF | 1985–1998 | 1.03 | 7.71 | 0.44 | 3.98 | 42.8 |  | decayed |
| ConsRecomm | Consensus Recommendation | Barber et al. (2001) | JF | 1985–1997 | 0.54 | 1.23 | 0.35 | 1.16 |  |  | nothing to follow |
| CredRatDG | Credit Rating Downgrade | Dichev and Piotroski (2001) | JF | 1986–1998 | 0.51 | 2.14 | 0.36 | 1.48 |  |  | nothing to follow |
| DownRecomm | Down forecast EPS | Barber et al. (2001) | JF | 1985–1997 | 0.61 | 3.49 | 0.27 | 3.39 | 45.1 |  | still positive |
| EarningsForecastDisparity | Long-vs-short EPS forecasts | Da and Warachka (2011) | JFE | 1983–2006 | 0.66 | 4.14 | 0.18 | 0.84 | 27.0 | 0.063 | inconclusive |
| ExclExp | Excluded Expenses | Doyle, Lundholm and Soliman (2003) | RAS | 1988–1999 | 0.25 | 2.91 | 0.16 | 1.44 | 62.1 |  | inconclusive |
| FEPS | Analyst earnings per share | Cen, Wei, and Zhang (2006) | WP | 1983–2002 | 1.48 | 2.42 | 0.51 | 1.30 | 34.1 |  | inconclusive |
| ForecastDispersion | EPS Forecast Dispersion | Diether, Malloy and Scherbina (2002) | JF | 1976–2000 | 0.71 | 2.29 | 0.33 | 1.08 | 45.9 | 0.094 | inconclusive |
| REV6 | Earnings forecast revisions | Chan, Jegadeesh and Lakonishok (1996) | JF | 1977–1992 | 1.13 | 8.71 | 0.64 | 4.65 | 56.2 | 0.045 | decayed |
| Recomm_ShortInterest | Analyst Recommendations and Short-Interest | Drake, Rees and Swanson (2011) | AR | 1994–2006 | 0.83 | 2.88 | 0.44 | 1.17 | 53.2 |  | inconclusive |
| UpRecomm | Up Forecast | Barber et al. (2001) | JF | 1985–1997 | 0.62 | 6.76 | 0.32 | 4.70 | 51.2 |  | decayed |
| fgr5yrLag | Long-term EPS forecast | La Porta (1996) | JF | 1983–1990 | 0.84 | 3.25 | −0.023 | −0.093 | −2.73 | −0.15 | inconclusive |
| sfe | Earnings Forecast to price | Elgers, Lo and Pfeiffer (2001) | AR | 1982–1998 | 0.82 | 1.74 | 0.49 | 0.87 |  | 0.29 | nothing to follow |
| AgeIPO | IPO and age | Ritter (1991) | JF | 1975–1987 | 1.59 | 3.36 | 0.57 | 1.49 | 36.1 | 0.31 | inconclusive |
| DivInit | Dividend Initiation | Michaely, Thaler and Womack (1995) | JF | 1964–1988 | 0.57 | 3.97 | 0.30 | 2.00 | 52.6 |  | inconclusive |
| DivOmit | Dividend Omission | Michaely, Thaler and Womack (1995) | JF | 1964–1988 | 0.52 | 3.02 | 0.79 | 2.38 | 151 |  | still positive |
| DivSeason | Dividend seasonality | Hartzmark and Salomon (2013) | JFE | 1927–2011 | 0.33 | 7.17 | 0.087 | 2.42 | 26.4 |  | decayed |
| ExchSwitch | Exchange Switch | Dharan and Ikenberry (1995) | JF | 1962–1990 | 0.46 | 2.52 | 0.77 | 3.69 | 168 |  | holds |
| IndIPO | Initial Public Offerings | Ritter (1991) | JF | 1975–1987 | 0.64 | 1.54 | 0.42 | 2.21 |  |  | nothing to follow |
| RDIPO | IPO and no R&D spending | Gou, Lev and Shi (2006) | JBFA | 1980–1995 | 0.85 | 2.19 | 0.69 | 2.58 | 81.0 |  | still positive |
| Spinoff | Spinoffs | Cusatis, Miles and Woolridge (1993) | JFE | 1965–1988 | 0.39 | 2.18 | 0.063 | 0.28 | 16.0 |  | inconclusive |
| CPVolSpread | Call minus Put Vol | Bali and Hovakimian (2009) | MS | 1996–2004 | 0.98 | 4.46 | 0.48 | 4.22 | 49.3 |  | decayed |
| OptionVolume1 | Option to stock volume | Johnson and So (2012) | JFE | 1996–2010 | 0.75 | 1.48 | 0.086 | 0.30 |  | −0.21 | nothing to follow |
| OptionVolume2 | Option volume to average | Johnson and So (2012) | JFE | 1996–2010 | 0.57 | 3.09 | −0.086 | −0.69 | −15.1 | −0.71 | mostly gone |
| RIVolSpread | Realized minus Implied Vol | Bali and Hovakimian (2009) | MS | 1996–2004 | 1.05 | 2.23 | 0.22 | 1.14 |  |  | nothing to follow |
| SmileSlope | Put volatility minus call volatility | Yan (2011) | JFE | 1996–2005 | 1.83 | 9.11 | 0.93 | 4.94 | 50.8 |  | decayed |
| dCPVolSpread | Change in put vol minus change in call vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 1.36 | 4.68 | 0.56 | 3.73 | 41.5 |  | decayed |
| dVolCall | Change in call vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 0.89 | 2.62 | 0.38 | 1.88 | 42.8 |  | inconclusive |
| dVolPut | Change in put vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 0.38 | 1.91 | 0.26 | 1.40 |  |  | nothing to follow |
| skew1 | Volatility smirk near the money | Xing, Zhang and Zhao (2010) | JFQA | 1996–2005 | 0.63 | 2.30 | 0.27 | 1.40 | 42.1 |  | inconclusive |
| CitationsRD | Citations to RD expenses | Hirschleifer, Hsu and Li (2013) | JFE | 1982–2008 | 0.21 | 1.61 | 0.18 | 0.85 |  |  | nothing to follow |
| CustomerMomentum | Customer momentum | Cohen and Frazzini (2008) | JF | 1980–2004 | 1.09 | 3.47 | 0.40 | 1.74 | 36.6 |  | inconclusive |
| FirmAge | Firm age based on CRSP | Barry and Brown (1984) | JFE | 1931–1980 | −0.016 | −0.15 | −0.16 | −1.24 |  |  | nothing to follow |
| Governance | Governance Index | Gompers, Ishii and Metrick (2003) | QJE | 1990–1999 | 0.52 | 1.23 | −0.96 | −2.63 |  |  | nothing to follow |
| Herf | Industry concentration (sales) | Hou and Robinson (2006) | JF | 1963–2001 | 0.22 | 1.45 | −0.090 | −0.64 |  |  | nothing to follow |
| HerfAsset | Industry concentration (assets) | Hou and Robinson (2006) | JF | 1963–2001 | 0.18 | 0.99 | −0.24 | −1.79 |  |  | nothing to follow |
| HerfBE | Industry concentration (equity) | Hou and Robinson (2006) | JF | 1963–2001 | 0.22 | 1.21 | −0.17 | −1.25 |  |  | nothing to follow |
| PatentsRD | Patents to RD expenses | Hirschleifer, Hsu and Li (2013) | JFE | 1982–2008 | 0.31 | 2.18 |  |  |  |  | too few data |
| hire | Employment growth | Bazdresch, Belo and Lin (2014) | JPE | 1965–2010 | 0.51 | 4.33 | 0.15 | 0.60 | 30.4 | 0.031 | inconclusive |
| iomom_cust | Customers momentum | Menzly and Ozbas (2010) | JF | 1986–2005 | 0.42 | 1.92 | 0.23 | 1.10 |  |  | nothing to follow |
| iomom_supp | Suppliers momentum | Menzly and Ozbas (2010) | JF | 1986–2005 | 0.63 | 3.42 | 0.074 | 0.60 | 11.8 |  | inconclusive |
| sinAlgo | Sin Stock (selection criteria) | Hong and Kacperczyk (2009) | JFE | 1926–2006 | 0.25 | 1.37 | 0.075 | 0.30 |  |  | nothing to follow |
| AnnouncementReturn | Earnings announcement return | Chan, Jegadeesh and Lakonishok (1996) | JF | 1977–1992 | 1.14 | 8.94 | 0.86 | 7.84 | 75.7 | −0.12 | holds |
| Beta | CAPM beta | Fama and MacBeth (1973) | JPE | 1929–1968 | 0.68 | 1.95 | 0.089 | 0.34 |  | −0.26 | nothing to follow |
| BetaFP | Frazzini-Pedersen Beta | Frazzini and Pedersen (2014) | JFE | 1929–2012 | 0.022 | 0.080 | −0.093 | −0.16 |  | −0.22 | nothing to follow |
| BetaLiquidityPS | Pastor-Stambaugh liquidity beta | Pastor and Stambaugh (2003) | JPE | 1968–1999 | 0.32 | 1.56 | 0.20 | 0.88 |  | 0.17 | nothing to follow |
| BetaTailRisk | Tail risk beta | Kelly and Jiang (2014) | RFS | 1963–2010 | 0.46 | 3.19 | 0.22 | 0.67 | 47.2 | 0.18 | inconclusive |
| CoskewACX | Coskewness using daily returns | Ang, Chen and Xing (2006) | RFS | 1963–2001 | 0.29 | 3.02 | 0.40 | 2.71 | 137 |  | still positive |
| Coskewness | Coskewness | Harvey and Siddique (2000) | JF | 1964–1993 | 0.27 | 2.45 | 0.23 | 1.89 | 87.0 |  | inconclusive |
| FirmAgeMom | Firm Age - Momentum | Zhang (2006) | JF | 1983–2001 | 2.22 | 4.97 | 0.77 | 2.45 | 34.5 | 0.32 | decayed |
| High52 | 52 week high | George and Hwang (2004) | JF | 1963–2001 | 0.42 | 1.86 | 0.16 | 0.32 |  | −0.25 | nothing to follow |
| IdioVol3F | Idiosyncratic risk (3 factor) | Ang et al. (2006) | JF | 1963–2000 | 0.95 | 2.55 | 0.24 | 0.56 | 25.0 | −0.20 | inconclusive |
| IdioVolAHT | Idiosyncratic risk (AHT) | Ali, Hwang, and Trombley (2003) | JFE | 1976–1997 | 0.90 | 2.00 | 0.15 | 0.25 |  | −0.062 | nothing to follow |
| IndMom | Industry Momentum | Grinblatt and Moskowitz (1999) | JF | 1963–1995 | 0.25 | 1.55 | 0.48 | 2.04 |  |  | nothing to follow |
| IndRetBig | Industry return of big firms | Hou (2007) | RFS | 1972–2001 | 2.33 | 7.68 | 0.99 | 4.95 | 42.4 | −0.82 | decayed |
| IntMom | Intermediate Momentum | Novy-Marx (2012) | JFE | 1927–2010 | 1.26 | 6.29 | 0.68 | 1.27 | 53.8 | 0.49 | inconclusive |
| LRreversal | Long-run reversal | De Bondt and Thaler (1985) | JF | 1929–1982 | 0.80 | 2.74 | 0.36 | 0.99 | 45.4 | 0.088 | inconclusive |
| MRreversal | Medium-run reversal | De Bondt and Thaler (1985) | JF | 1933–1980 | 0.40 | 1.96 | 0.25 | 1.01 |  |  | nothing to follow |
| MaxRet | Maximum return over month | Bali, Cakici, and Whitelaw (2011) | JFE | 1962–2005 | 0.85 | 2.01 | 0.18 | 0.41 |  | −0.12 | nothing to follow |
| Mom12m | Momentum (12 month) | Jegadeesh and Titman (1993) | JF | 1964–1989 | 1.28 | 4.49 | 0.79 | 1.89 | 61.8 | −0.31 | inconclusive |
| Mom12mOffSeason | Momentum without the seasonal part | Heston and Sadka (2008) | JFE | 1965–2002 | 1.29 | 5.40 | 1.07 | 1.85 | 82.5 | 0.90 | inconclusive |
| Mom6m | Momentum (6 month) | Jegadeesh and Titman (1993) | JF | 1964–1989 | 0.97 | 3.10 | 0.85 | 2.35 | 87.2 | 0.17 | still positive |
| Mom6mJunk | Junk Stock Momentum | Avramov et al (2007) | JF | 1985–2003 | 2.05 | 5.30 | 0.86 | 1.95 | 42.2 | 0.54 | inconclusive |
| MomOffSeason | Off season long-term reversal | Heston and Sadka (2008) | JFE | 1965–2002 | 1.28 | 6.06 | 0.28 | 0.56 | 21.6 |  | inconclusive |
| MomOffSeason06YrPlus | Off season reversal years 6 to 10 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.61 | 4.10 | 0.44 | 1.76 | 71.4 |  | inconclusive |
| MomOffSeason11YrPlus | Off season reversal years 11 to 15 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.21 | 2.52 | 0.28 | 1.21 | 131 |  | inconclusive |
| MomOffSeason16YrPlus | Off season reversal years 16 to 20 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.29 | 1.74 | 0.23 | 1.32 |  |  | nothing to follow |
| MomRev | Momentum and LT Reversal | Chan and Ko (2006) | JOIM | 1965–2001 | 1.17 | 4.57 | 0.29 | 0.65 | 24.6 |  | inconclusive |
| MomSeason | Return seasonality years 2 to 5 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.82 | 4.38 | 0.10 | 0.33 | 12.7 |  | inconclusive |
| MomSeason06YrPlus | Return seasonality years 6 to 10 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.73 | 5.50 | 0.057 | 0.23 | 7.74 |  | inconclusive |
| MomSeason11YrPlus | Return seasonality years 11 to 15 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.73 | 9.27 | 0.18 | 0.86 | 24.2 |  | inconclusive |
| MomSeason16YrPlus | Return seasonality years 16 to 20 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.61 | 4.39 | 0.41 | 2.04 | 67.3 |  | inconclusive |
| MomSeasonShort | Return seasonality last year | Heston and Sadka (2008) | JFE | 1965–2002 | 1.35 | 7.87 | −0.031 | −0.12 | −2.34 | −0.58 | mostly gone |
| MomVol | Momentum in high volume stocks | Lee and Swaminathan (2000) | JF | 1965–1995 | 1.63 | 4.21 | 1.76 | 3.01 | 108 | 1.63 | still positive |
| Price | Price | Blume and Husic (1973) | JF | 1932–1971 | 1.47 | 2.39 | 0.28 | 0.83 | 19.4 | −0.19 | inconclusive |
| PriceDelayRsq | Price delay r square | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.49 | 2.97 | 0.074 | 0.24 | 15.2 | −0.41 | inconclusive |
| PriceDelaySlope | Price delay coeff | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.15 | 2.34 | −0.012 | −0.079 | −7.95 |  | inconclusive |
| PriceDelayTstat | Price delay SE adjusted | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.15 | 2.42 | −0.0017 | −0.011 | −1.12 |  | inconclusive |
| RealizedVol | Realized (Total) Volatility | Ang et al. (2006) | JF | 1963–2000 | 0.84 | 2.03 | 0.074 | 0.14 |  |  | nothing to follow |
| ResidualMomentum | Momentum based on FF3 residuals | Blitz, Huij and Martens (2011) | JEmpFin | 1930–2009 | 0.99 | 9.28 | 0.33 | 1.66 | 33.3 | −0.10 | inconclusive |
| ReturnSkew | Return skewness | Bali, Engle and Murray (2015) | Book | 1963–2012 | 0.43 | 4.19 | 0.25 | 1.18 | 57.9 | −0.99 | inconclusive |
| ReturnSkew3F | Idiosyncratic skewness (3F model) | Bali, Engle and Murray (2015) | Book | 1963–2012 | 0.30 | 3.28 | 0.13 | 0.70 | 42.9 | −1.03 | inconclusive |
| STreversal | Short term reversal | Jegadeesh (1990) | JF | 1934–1987 | 2.96 | 7.90 | 1.62 | 4.04 | 54.7 | −2.41 | decayed |
| Size | Size | Banz (1981) | JFE | 1926–1975 | 0.52 | 2.25 | 0.14 | 0.84 | 27.7 | −0.25 | inconclusive |
| TrendFactor | Trend Factor | Han, Zhou, Zhu (2016) | JFE | 1930–2014 | 1.77 | 10.2 | 0.34 | 0.97 | 19.4 |  | inconclusive |
| betaVIX | Systematic volatility | Ang et al. (2006) | JF | 1986–2000 | 1.08 | 3.24 | 0.17 | 0.74 | 15.8 | −0.26 | inconclusive |
| retConglomerate | Conglomerate return | Cohen and Lou (2012) | JFE | 1977–2009 | 1.36 | 7.13 | 0.39 | 2.58 | 28.7 | −0.33 | decayed |
| BidAskSpread | Bid-ask spread | Amihud and Mendelson (1986) | JFE | 1961–1980 | 0.74 | 1.65 | −0.071 | −0.17 |  | −1.69 | nothing to follow |
| DolVol | Past trading volume | Brennan, Chordia, Subra (1998) | JFE | 1966–1995 | 0.78 | 3.00 | 0.36 | 1.73 | 46.7 | −0.44 | inconclusive |
| Illiquidity | Amihud's illiquidity | Amihud (2002) | JFM | 1964–1997 | 0.39 | 2.19 | 0.030 | 0.26 | 7.84 | −0.040 | inconclusive |
| ProbInformedTrading | Probability of Informed Trading | Easley, Hvidkjaer and O'Hara (2002) | JF | 1984–1998 | 1.60 | 2.27 | 0.48 | 0.53 |  |  | nothing to follow |
| ShareVol | Share Volume | Datar, Naik and Radcliffe (1998) | JFM | 1962–1991 | 0.76 | 4.33 | 0.078 | 0.61 | 10.3 |  | mostly gone |
| ShortInterest | Short Interest | Dechow et al. (2001) | JFE | 1976–1993 | 0.81 | 6.39 | 0.91 | 8.06 | 112 | 0.77 | holds |
| VolMkt | Volume to market equity | Haugen and Baker (1996) | JFE | 1979–1993 | 0.46 | 1.71 | 0.38 | 1.32 |  |  | nothing to follow |
| VolSD | Volume Variance | Chordia, Subra, Anshuman (2001) | JFE | 1966–1995 | 0.39 | 2.95 | −0.028 | −0.14 | −7.33 |  | inconclusive |
| VolumeTrend | Volume Trend | Haugen and Baker (1996) | JFE | 1979–1993 | 0.55 | 1.95 | 0.68 | 4.50 |  |  | nothing to follow |
| std_turn | Share turnover volatility | Chordia, Subra, Anshuman (2001) | JFE | 1966–1995 | 0.80 | 3.25 | 0.12 | 0.26 | 14.6 | −0.057 | inconclusive |
| zerotrade12M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.63 | 3.54 | 0.10 | 0.29 | 16.3 |  | inconclusive |
| zerotrade1M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.62 | 3.39 | 0.20 | 0.55 | 31.5 |  | inconclusive |
| zerotrade6M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.61 | 3.38 | 0.18 | 0.48 | 29.0 |  | inconclusive |
<!-- /table -->
