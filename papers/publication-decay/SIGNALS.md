# The 212 signals

One row per published stock signal, judged by the rules of the [front page](../../README.md#verdicts). Returns are long minus
short, in percent per month before costs, built by Chen and Zimmermann with the method of each paper. "After the sample"
starts in the year after the paper's data end and runs to December 2025. "Left" is given when our in-sample t is at least 1.96.
Costs are an estimate that exists for some signals only. More columns are in [`results/signals.csv`](results/signals.csv).

<!-- table signals: Signal, What it is, Paper, Journal, Sample, In sample %, In sample t, After sample %, After sample t, Left %, After costs %, Verdict -->
| Signal | What it is | Paper | Journal | Sample | In sample % | In sample t | After sample % | After sample t | Left % | After costs % | Verdict |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Activism1 | Takeover vulnerability | Cremers and Nair (2005) | JF | 1990–2001 | 0.23 | 1.14 | −0.059 | −0.27 |  |  | not reproduced |
| Activism2 | Active shareholders | Cremers and Nair (2005) | JF | 1990–2001 | 0.43 | 0.92 | 0.82 | 1.87 |  |  | not reproduced |
| DelBreadth | Breadth of ownership | Chen, Hong and Stein (2002) | JFE | 1979–1998 | 0.69 | 3.92 | 0.51 | 1.94 | 74.5 | 0.40 | inconclusive |
| IO_ShortInterest | Inst own among high short interest | Asquith Pathak and Ritter (2005) | JFE | 1980–2002 | 2.20 | 3.05 | 5.05 | 3.31 | 229 |  | holds |
| RIO_Disp | Inst Own and Forecast Dispersion | Nagel (2005) | JFE | 1980–2003 | 0.60 | 2.41 | 0.23 | 1.10 | 38.5 |  | inconclusive |
| RIO_MB | Inst Own and Market to Book | Nagel (2005) | JFE | 1980–2003 | 0.88 | 3.36 | 0.023 | 0.13 | 2.62 |  | vanished |
| RIO_Turnover | Inst Own and Turnover | Nagel (2005) | JFE | 1980–2003 | 0.65 | 2.17 | 0.18 | 0.74 | 27.3 |  | inconclusive |
| RIO_Volatility | Inst Own and Idio Vol | Nagel (2005) | JFE | 1980–2003 | 1.00 | 3.68 | 0.67 | 2.26 | 66.8 |  | holds |
| AM | Total assets to market | Fama and French (1992) | JF | 1963–1990 | 0.63 | 3.24 | 0.51 | 1.62 | 80.6 | 0.38 | inconclusive |
| AbnormalAccruals | Abnormal Accruals | Xie (2001) | AR | 1971–1992 | 0.52 | 4.82 | −0.078 | −0.61 | −14.9 | −0.35 | vanished |
| Accruals | Accruals | Sloan (1996) | AR | 1962–1991 | 0.69 | 6.00 | 0.17 | 1.66 | 24.4 | 0.036 | vanished |
| AccrualsBM | Book-to-market and accruals | Bartov and Kim (2004) | RFQA | 1980–1998 | 1.48 | 4.46 | 1.07 | 2.89 | 72.7 |  | holds |
| AdExp | Advertising Expense | Chan, Lakonishok and Sougiannis (2001) | JF | 1975–1996 | 0.67 | 2.72 | 0.28 | 1.12 | 41.6 | 0.16 | inconclusive |
| AssetGrowth | Asset growth | Cooper, Gulen and Schill (2008) | JF | 1968–2003 | 1.51 | 6.82 | 0.28 | 1.13 | 18.6 | 0.15 | vanished |
| BM | Book to market, original (Stattman 1980) | Stattman (1980) | Other | 1962–1976 | 1.16 | 3.77 | 0.64 | 3.13 | 55.8 | 0.42 | holds |
| BMdec | Book to market using December ME | Fama and French (1992) | JF | 1963–1990 | 0.96 | 5.07 | 0.59 | 3.08 | 61.5 | 0.36 | holds |
| BPEBM | Leverage component of BM | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.22 | 2.44 | −0.027 | −0.23 | −12.1 |  | vanished |
| BookLeverage | Book leverage (annual) | Fama and French (1992) | JF | 1963–1990 | 0.25 | 2.65 | −0.020 | −0.078 | −8.07 | −0.17 | inconclusive |
| BrandInvest | Brand capital investment | Belo, Lin and Vitorino (2014) | RED | 1975–2010 | 0.58 | 1.93 | −0.57 | −1.41 |  | −0.64 | not reproduced |
| CBOperProf | Cash-based operating profitability | Ball et al. (2016) | JFE | 1963–2014 | 0.48 | 2.92 | 0.60 | 1.52 | 126 |  | inconclusive |
| CF | Cash flow to market | Lakonishok, Shleifer, Vishny (1994) | JF | 1968–1990 | 0.82 | 3.84 | 0.24 | 0.88 | 29.3 | 0.14 | vanished |
| Cash | Cash to assets | Palazzo (2012) | JFE | 1972–2009 | 0.69 | 2.43 | 0.062 | 0.13 | 9.02 | −0.050 | inconclusive |
| CashProd | Cash Productivity | Chandrashekar and Rao (2009) | WP | 1963–2003 | 0.53 | 2.81 | 0.071 | 0.29 | 13.4 | 0.0089 | inconclusive |
| ChAssetTurnover | Change in Asset Turnover | Soliman (2008) | AR | 1984–2002 | 0.29 | 3.97 | 0.092 | 1.19 | 31.6 |  | vanished |
| ChEQ | Growth in book equity | Lockwood and Prombutr (2010) | JFR | 1964–2007 | 0.57 | 3.82 | 0.39 | 1.82 | 69.4 | 0.27 | inconclusive |
| ChInv | Inventory Growth | Thomas and Zhang (2002) | RAS | 1970–1997 | 0.76 | 5.83 | 0.37 | 2.37 | 48.0 | 0.19 | decayed |
| ChInvIA | Change in capital inv (ind adj) | Abarbanell and Bushee (1998) | AR | 1974–1988 | 0.49 | 5.94 | 0.27 | 2.60 | 54.0 | −0.023 | decayed |
| ChNNCOA | Change in Net Noncurrent Op Assets | Soliman (2008) | AR | 1984–2002 | 0.36 | 4.21 | 0.027 | 0.34 | 7.43 | −0.12 | vanished |
| ChNWC | Change in Net Working Capital | Soliman (2008) | AR | 1984–2002 | 0.15 | 2.51 | −0.0098 | −0.15 | −6.42 |  | vanished |
| ChTax | Change in Taxes | Thomas and Zhang (2011) | JAR | 1977–2006 | 1.05 | 8.18 | 0.41 | 2.97 | 39.2 | 0.30 | decayed |
| CompEquIss | Composite equity issuance | Daniel and Titman (2006) | JF | 1968–2003 | 0.24 | 2.11 | 0.33 | 2.39 | 135 |  | holds |
| CompositeDebtIssuance | Composite debt issuance | Lyandres, Sun and Zhang (2008) | RFS | 1970–2005 | 0.31 | 4.67 | 0.16 | 1.85 | 50.6 | 0.083 | inconclusive |
| ConvDebt | Convertible debt indicator | Valta (2016) | JFQA | 1985–2012 | 0.38 | 3.86 | 0.31 | 2.09 | 81.8 |  | holds |
| DebtIssuance | Debt Issuance | Spiess and Affleck-Graves (1999) | JFE | 1975–1989 | 0.16 | 2.56 | 0.25 | 2.73 | 156 |  | holds |
| DelCOA | Change in current operating assets | Richardson et al. (2005) | JAE | 1962–2001 | 0.53 | 5.44 | 0.17 | 1.23 | 32.8 | 0.012 | vanished |
| DelCOL | Change in current operating liabilities | Richardson et al. (2005) | JAE | 1962–2001 | 0.35 | 4.19 | 0.15 | 1.19 | 43.0 | −0.021 | inconclusive |
| DelDRC | Deferred Revenue | Prakash and Sinha (2013) | CAR | 2002–2007 | 0.71 | 1.68 | 0.11 | 0.69 |  | −0.014 | not reproduced |
| DelEqu | Change in equity to assets | Richardson et al. (2005) | JAE | 1963–2001 | 0.48 | 3.19 | 0.44 | 1.90 | 91.2 | 0.29 | inconclusive |
| DelFINL | Change in financial liabilities | Richardson et al. (2005) | JAE | 1962–2001 | 0.71 | 11.2 | 0.23 | 2.67 | 32.7 | 0.10 | decayed |
| DelLTI | Change in long-term investment | Richardson et al. (2005) | JAE | 1962–2001 | 0.16 | 2.35 | 0.17 | 2.37 | 105 | 0.052 | holds |
| DelNetFin | Change in net financial assets | Richardson et al. (2005) | JAE | 1962–2001 | 0.54 | 8.66 | −0.015 | −0.14 | −2.81 | −0.15 | vanished |
| DivYieldST | Predicted div yield next month | Litzenberger and Ramaswamy (1979) | JFE | 1936–1977 | 0.56 | 4.22 | 0.61 | 9.27 | 109 |  | holds |
| EBM | Enterprise component of BM | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.30 | 3.37 | 0.13 | 1.27 | 43.7 | 0.074 | inconclusive |
| EP | Earnings-to-Price Ratio | Basu (1977) | JF | 1957–1971 | 0.37 | 2.20 | 0.27 | 2.10 | 74.5 | 0.19 | holds |
| EarnSupBig | Earnings surprise of big firms | Hou (2007) | RFS | 1972–2001 | 0.35 | 1.84 | 0.31 | 1.61 |  |  | not reproduced |
| EarningsConsistency | Earnings consistency | Alwathainani (2009) | BAR | 1971–2002 | 0.20 | 2.36 | 0.31 | 2.11 | 152 |  | holds |
| EarningsStreak | Earnings surprise streak | Loh and Warachka (2012) | MS | 1987–2009 | 1.09 | 9.23 | 0.62 | 4.16 | 56.8 |  | decayed |
| EarningsSurprise | Earnings Surprise | Foster, Olsen and Shevlin (1984) | AR | 1974–1981 | 1.16 | 5.22 | 0.44 | 4.79 | 37.7 | −0.020 | decayed |
| EntMult | Enterprise Multiple | Loughran and Wellman (2011) | JFQA | 1963–2009 | 0.85 | 4.68 | 0.20 | 0.64 | 23.6 | 0.12 | vanished |
| EquityDuration | Equity Duration | Dechow, Sloan and Soliman (2004) | RAS | 1962–1998 | 0.60 | 3.09 | 0.30 | 0.99 | 50.3 | 0.26 | inconclusive |
| FR | Pension Funding Status | Franzoni and Marin (2006) | JF | 1980–2002 | 0.28 | 1.56 | −0.46 | −1.49 |  |  | not reproduced |
| Frontier | Efficient frontier index | Nguyen and Swanson (2009) | JFQA | 1980–2003 | 2.08 | 6.25 | 0.80 | 1.90 | 38.3 | 0.71 | vanished |
| GP | gross profits / total assets | Novy-Marx (2013) | JFE | 1963–2010 | 0.30 | 2.24 | 0.80 | 2.66 | 265 | 0.78 | holds |
| GrAdExp | Growth in advertising expenses | Lou (2014) | RFS | 1974–2010 | 0.40 | 3.38 | 0.12 | 0.62 | 29.5 |  | inconclusive |
| GrLTNOA | Growth in long term operating assets | Fairfield, Whisenant and Yohn (2003) | AR | 1964–1993 | 0.36 | 3.10 | 0.016 | 0.18 | 4.39 | −0.082 | vanished |
| GrSaleToGrInv | Sales growth over inventory growth | Abarbanell and Bushee (1998) | AR | 1974–1988 | 0.30 | 3.58 | 0.096 | 1.19 | 32.0 | −0.16 | vanished |
| GrSaleToGrOverhead | Sales growth over overhead growth | Abarbanell and Bushee (1998) | AR | 1974–1988 | −0.034 | −0.23 | −0.048 | −0.51 |  |  | not reproduced |
| IntanBM | Intangible return using BM | Daniel and Titman (2006) | JF | 1968–2003 | 0.39 | 2.17 | 0.11 | 0.47 | 27.6 | 0.049 | inconclusive |
| IntanCFP | Intangible return using CFtoP | Daniel and Titman (2006) | JF | 1968–2003 | 0.51 | 3.14 | 0.19 | 0.82 | 38.0 | 0.13 | inconclusive |
| IntanEP | Intangible return using EP | Daniel and Titman (2006) | JF | 1968–2003 | 0.41 | 2.71 | 0.13 | 0.65 | 30.5 | 0.049 | inconclusive |
| IntanSP | Intangible return using Sale2P | Daniel and Titman (2006) | JF | 1968–2003 | 0.67 | 3.65 | 0.51 | 1.72 | 75.5 | 0.41 | inconclusive |
| InvGrowth | Inventory Growth | Belo and Lin (2012) | RFS | 1965–2009 | 0.85 | 6.35 | 0.31 | 1.66 | 36.9 |  | vanished |
| InvestPPEInv | change in ppe and inv/assets | Lyandres, Sun and Zhang (2008) | RFS | 1970–2005 | 0.80 | 7.69 | 0.099 | 0.92 | 12.4 | −0.023 | vanished |
| Investment | Investment to revenue | Titman, Wei and Xie (2004) | JFQA | 1973–1996 | 0.24 | 2.01 | 0.14 | 0.70 | 55.5 | 0.077 | inconclusive |
| Leverage | Market leverage | Bhandari (1988) | JF | 1952–1981 | 0.36 | 2.66 | 0.41 | 1.51 | 113 | 0.059 | inconclusive |
| MS | Mohanram G-score | Mohanram (2005) | RAS | 1978–2001 | 1.15 | 5.56 | 0.44 | 2.15 | 38.3 |  | decayed |
| MeanRankRevGrowth | Revenue Growth Rank | Lakonishok, Shleifer, Vishny (1994) | JF | 1968–1990 | 0.55 | 3.90 | 0.046 | 0.46 | 8.35 | −0.022 | vanished |
| NOA | Net Operating Assets | Hirshleifer et al. (2004) | JAE | 1964–2002 | 1.10 | 6.24 | 0.17 | 0.63 | 15.3 | 0.093 | vanished |
| NetDebtFinance | Net debt financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 0.73 | 7.14 | 0.55 | 4.22 | 75.1 | 0.41 | holds |
| NetDebtPrice | Net debt to price | Penman, Richardson and Tuna (2007) | JAR | 1963–2001 | 0.52 | 2.84 | 0.30 | 0.85 | 57.6 | 0.17 | inconclusive |
| NetEquityFinance | Net equity financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 0.68 | 2.39 | 0.86 | 2.54 | 127 | 0.78 | holds |
| NetPayoutYield | Net Payout Yield | Boudoukh et al. (2007) | JF | 1984–2003 | 0.67 | 2.35 | 0.67 | 2.48 | 100 | 0.56 | holds |
| NumEarnIncrease | Earnings streak length | Loh and Warachka (2012) | MS | 1987–2009 | 0.50 | 5.90 | 0.31 | 2.60 | 62.4 |  | holds |
| OPLeverage | Operating leverage | Novy-Marx (2011) | ROF | 1963–2008 | 0.36 | 2.18 | 0.23 | 0.72 | 63.4 | 0.17 | inconclusive |
| OScore | O Score | Dichev (1998) | JF | 1981–1995 | 1.03 | 2.76 | 1.02 | 2.90 | 99.1 |  | holds |
| OperProf | operating profits / book equity | Fama and French (2006) | JFE | 1977–2003 | 0.72 | 2.57 | 0.40 | 2.15 | 56.0 | 0.38 | holds |
| OperProfRD | Operating profitability R&D adjusted | Ball et al. (2016) | JFE | 1963–2014 | 0.34 | 1.62 | 0.82 | 1.88 |  |  | not reproduced |
| OrderBacklog | Order backlog | Rajgopal, Shevlin, Venkatachalam (2003) | RAS | 1981–1999 | 0.50 | 2.97 | −0.31 | −1.94 | −61.8 | −0.38 | vanished |
| OrderBacklogChg | Change in order backlog | Baik and Ahn (2007) | Other | 1971–1999 | 0.36 | 2.56 | 0.52 | 2.37 | 143 |  | holds |
| OrgCap | Organizational capital | Eisfeldt and Papanikolaou (2013) | JF | 1970–2008 | 0.39 | 2.82 | 0.16 | 0.94 | 41.7 |  | inconclusive |
| PS | Piotroski F-score | Piotroski (2000) | JAR | 1976–1996 | 1.05 | 3.33 | 0.58 | 1.25 | 55.2 |  | inconclusive |
| PayoutYield | Payout Yield | Boudoukh et al. (2007) | JF | 1984–2003 | 0.67 | 3.89 | 0.24 | 1.13 | 35.8 |  | inconclusive |
| PctAcc | Percent Operating Accruals | Hafzalla, Lundholm, Van Winkle (2011) | AR | 1989–2008 | 0.47 | 3.48 | 0.13 | 0.99 | 28.2 | 0.073 | vanished |
| PctTotAcc | Percent Total Accruals | Hafzalla, Lundholm, Van Winkle (2011) | AR | 1989–2008 | 0.51 | 5.02 | 0.22 | 1.52 | 42.8 | 0.081 | vanished |
| PredictedFE | Predicted Analyst forecast error | Frankel and Lee (1998) | JAE | 1979–1993 | 0.39 | 1.12 | −0.0021 | −0.010 |  |  | not reproduced |
| RD | R&D over market cap | Chan, Lakonishok and Sougiannis (2001) | JF | 1975–1995 | 1.01 | 4.67 | 0.67 | 1.57 | 65.8 |  | inconclusive |
| RDAbility | R&D ability | Cohen, Diether and Malloy (2013) | RFS | 1980–2009 | 0.30 | 1.61 | 0.27 | 1.12 |  |  | not reproduced |
| RDS | Real dirty surplus | Landsman et al. (2011) | AR | 1976–2003 | 0.50 | 4.08 | −0.066 | −0.51 | −13.1 | −0.12 | vanished |
| RDcap | R&D capital-to-assets | Li (2011) | RFS | 1980–2007 | 0.43 | 1.65 | −0.0009 | −0.0027 |  | −0.25 | not reproduced |
| RevenueSurprise | Revenue Surprise | Jegadeesh and Livnat (2006) | JAE | 1987–2003 | 0.73 | 6.06 | 0.41 | 3.09 | 55.2 |  | decayed |
| RoE | net income / book equity | Haugen and Baker (1996) | JFE | 1979–1993 | 0.33 | 2.36 | 0.36 | 1.93 | 111 |  | inconclusive |
| SP | Sales-to-price | Barbee, Mukherji and Raines (1996) | FAJ | 1979–1991 | 0.72 | 2.14 | 0.92 | 3.04 | 128 | 0.77 | holds |
| ShareIss1Y | Share issuance (1 year) | Pontiff and Woodgate (2008) | JF | 1970–2003 | 0.69 | 3.91 | 0.93 | 3.20 | 136 | 0.82 | holds |
| ShareIss5Y | Share issuance (5 year) | Daniel and Titman (2006) | JF | 1968–2003 | 0.51 | 3.27 | 0.82 | 3.18 | 160 |  | holds |
| ShareRepurchase | Share repurchases | Ikenberry, Lakonishok, Vermaelen (1995) | JFE | 1980–1990 | 0.30 | 3.37 | 0.22 | 1.83 | 72.8 |  | inconclusive |
| SurpriseRD | Unexpected R&D increase | Eberhart, Maxwell and Siddique (2004) | JF | 1974–2001 | 0.29 | 2.51 | −0.027 | −0.24 | −9.24 |  | vanished |
| Tax | Taxable income to income | Lev and Nissim (2004) | AR | 1973–2000 | 0.43 | 3.10 | 0.36 | 3.64 | 82.2 |  | holds |
| TotalAccruals | Total accruals | Richardson et al. (2005) | JAE | 1962–2001 | 0.30 | 2.55 | 0.10 | 0.49 | 33.9 | −0.031 | inconclusive |
| VarCF | Cash-flow  to price variance | Haugen and Baker (1996) | JFE | 1979–1993 | −0.59 | −1.87 | −0.056 | −0.15 |  |  | not reproduced |
| XFIN | Net external financing | Bradshaw, Richardson, Sloan (2006) | JAE | 1971–2000 | 1.07 | 3.50 | 1.22 | 3.43 | 114 | 1.11 | holds |
| cfp | Operating Cash flows to price | Desai, Rajgopal, Venkatachalam (2004) | AR | 1973–1997 | 0.33 | 1.78 | 0.66 | 1.70 |  | 0.47 | not reproduced |
| dNoa | change in net operating assets | Hirshleifer, Hou, Teoh, Zhang (2004) | JAE | 1964–2002 | 1.06 | 8.38 | 0.24 | 1.60 | 22.3 | 0.094 | vanished |
| grcapx | Change in capex (two years) | Anderson and Garcia-Feijoo (2006) | JF | 1976–1999 | 0.51 | 4.91 | 0.27 | 2.28 | 53.6 | 0.097 | holds |
| grcapx3y | Change in capex (three years) | Anderson and Garcia-Feijoo (2006) | JF | 1976–1999 | 0.60 | 4.54 | 0.18 | 1.34 | 30.0 | 0.018 | vanished |
| realestate | Real estate holdings | Tuzel (2010) | RFS | 1971–2005 | 0.28 | 1.94 | 0.17 | 0.80 |  |  | not reproduced |
| roaq | Return on assets (qtrly) | Balakrishnan, Bartov and Faurel (2010) | JAE | 1976–2005 | 1.57 | 4.89 | 1.14 | 3.01 | 72.4 | 0.95 | holds |
| tang | Tangibility | Hahn and Lee (2009) | JF | 1973–2001 | 0.69 | 2.96 | 0.16 | 0.58 | 23.3 | 0.10 | inconclusive |
| AOP | Analyst Optimism | Frankel and Lee (1998) | JAE | 1975–1993 | 0.35 | 1.68 | 0.045 | 0.34 |  | −0.19 | not reproduced |
| AnalystRevision | EPS forecast revision | Hawkins, Chamberlin, Daniel (1984) | FAJ | 1975–1980 | 0.96 | 4.10 | 0.59 | 7.13 | 61.7 |  | holds |
| AnalystValue | Analyst Value | Frankel and Lee (1998) | JAE | 1975–1993 | 0.22 | 1.14 | 0.27 | 0.81 |  |  | not reproduced |
| ChForecastAccrual | Change in Forecast and Accrual | Barth and Hutton (2004) | RAS | 1981–1996 | 0.37 | 4.05 | 0.099 | 1.46 | 27.0 |  | vanished |
| ChNAnalyst | Decline in Analyst Coverage | Scherbina (2008) | ROF | 1982–2005 | 0.62 | 1.92 | 0.11 | 0.61 |  |  | not reproduced |
| ChangeInRecommendation | Change in recommendation | Jegadeesh et al. (2004) | JF | 1985–1998 | 1.03 | 7.33 | 0.44 | 4.89 | 42.8 |  | decayed |
| ConsRecomm | Consensus Recommendation | Barber et al. (2001) | JF | 1985–1997 | 0.54 | 1.45 | 0.35 | 1.45 |  |  | not reproduced |
| CredRatDG | Credit Rating Downgrade | Dichev and Piotroski (2001) | JF | 1986–1998 | 0.51 | 2.21 | 0.36 | 1.61 | 70.2 |  | inconclusive |
| DownRecomm | Down forecast EPS | Barber et al. (2001) | JF | 1985–1997 | 0.61 | 4.16 | 0.27 | 4.25 | 45.1 |  | decayed |
| EarningsForecastDisparity | Long-vs-short EPS forecasts | Da and Warachka (2011) | JFE | 1983–2006 | 0.66 | 3.85 | 0.18 | 0.92 | 27.0 | 0.063 | vanished |
| ExclExp | Excluded Expenses | Doyle, Lundholm and Soliman (2003) | RAS | 1988–1999 | 0.25 | 2.93 | 0.16 | 1.32 | 62.1 |  | inconclusive |
| FEPS | Analyst earnings per share | Cen, Wei, and Zhang (2006) | WP | 1983–2002 | 1.48 | 2.74 | 0.51 | 1.46 | 34.1 |  | inconclusive |
| ForecastDispersion | EPS Forecast Dispersion | Diether, Malloy and Scherbina (2002) | JF | 1976–2000 | 0.71 | 2.93 | 0.33 | 1.07 | 45.9 | 0.094 | inconclusive |
| REV6 | Earnings forecast revisions | Chan, Jegadeesh and Lakonishok (1996) | JF | 1977–1992 | 1.13 | 9.20 | 0.64 | 4.41 | 56.2 | 0.045 | decayed |
| Recomm_ShortInterest | Analyst Recommendations and Short-Interest | Drake, Rees and Swanson (2011) | AR | 1994–2006 | 0.83 | 3.22 | 0.44 | 1.15 | 53.2 |  | inconclusive |
| UpRecomm | Up Forecast | Barber et al. (2001) | JF | 1985–1997 | 0.62 | 4.90 | 0.32 | 4.94 | 51.2 |  | decayed |
| fgr5yrLag | Long-term EPS forecast | La Porta (1996) | JF | 1983–1990 | 0.84 | 2.12 | −0.023 | −0.090 | −2.73 | −0.15 | vanished |
| sfe | Earnings Forecast to price | Elgers, Lo and Pfeiffer (2001) | AR | 1982–1998 | 0.82 | 2.24 | 0.49 | 0.94 | 60.1 | 0.29 | inconclusive |
| AgeIPO | IPO and age | Ritter (1991) | JF | 1975–1987 | 1.59 | 4.09 | 0.57 | 1.97 | 36.1 | 0.31 | decayed |
| DivInit | Dividend Initiation | Michaely, Thaler and Womack (1995) | JF | 1964–1988 | 0.57 | 5.00 | 0.30 | 1.83 | 52.6 |  | inconclusive |
| DivOmit | Dividend Omission | Michaely, Thaler and Womack (1995) | JF | 1964–1988 | 0.52 | 3.29 | 0.79 | 2.84 | 151 |  | holds |
| DivSeason | Dividend seasonality | Hartzmark and Salomon (2013) | JFE | 1927–2011 | 0.33 | 10.9 | 0.087 | 2.24 | 26.4 |  | decayed |
| ExchSwitch | Exchange Switch | Dharan and Ikenberry (1995) | JF | 1962–1990 | 0.46 | 2.78 | 0.77 | 4.31 | 168 |  | holds |
| IndIPO | Initial Public Offerings | Ritter (1991) | JF | 1975–1987 | 0.64 | 2.02 | 0.42 | 2.44 | 64.9 |  | holds |
| RDIPO | IPO and no R&D spending | Gou, Lev and Shi (2006) | JBFA | 1980–1995 | 0.85 | 2.46 | 0.69 | 2.96 | 81.0 |  | holds |
| Spinoff | Spinoffs | Cusatis, Miles and Woolridge (1993) | JFE | 1965–1988 | 0.39 | 2.13 | 0.063 | 0.36 | 16.0 |  | inconclusive |
| CPVolSpread | Call minus Put Vol | Bali and Hovakimian (2009) | MS | 1996–2004 | 0.98 | 3.17 | 0.48 | 3.90 | 49.3 |  | holds |
| OptionVolume1 | Option to stock volume | Johnson and So (2012) | JFE | 1996–2010 | 0.75 | 1.87 | 0.086 | 0.43 |  | −0.21 | not reproduced |
| OptionVolume2 | Option volume to average | Johnson and So (2012) | JFE | 1996–2010 | 0.57 | 2.59 | −0.086 | −0.75 | −15.1 | −0.71 | vanished |
| RIVolSpread | Realized minus Implied Vol | Bali and Hovakimian (2009) | MS | 1996–2004 | 1.05 | 2.21 | 0.22 | 0.97 | 21.3 |  | inconclusive |
| SmileSlope | Put volatility minus call volatility | Yan (2011) | JFE | 1996–2005 | 1.83 | 8.41 | 0.93 | 6.80 | 50.8 |  | decayed |
| dCPVolSpread | Change in put vol minus change in call vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 1.36 | 6.17 | 0.56 | 3.59 | 41.5 |  | decayed |
| dVolCall | Change in call vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 0.89 | 3.27 | 0.38 | 2.16 | 42.8 |  | holds |
| dVolPut | Change in put vol | An, Ang, Bali, Cakici (2014) | JF | 1996–2011 | 0.38 | 1.61 | 0.26 | 1.42 |  |  | not reproduced |
| skew1 | Volatility smirk near the money | Xing, Zhang and Zhao (2010) | JFQA | 1996–2005 | 0.63 | 2.83 | 0.27 | 1.75 | 42.1 |  | inconclusive |
| CitationsRD | Citations to RD expenses | Hirschleifer, Hsu and Li (2013) | JFE | 1982–2008 | 0.21 | 1.70 | 0.18 | 0.87 |  |  | not reproduced |
| CustomerMomentum | Customer momentum | Cohen and Frazzini (2008) | JF | 1980–2004 | 1.09 | 2.89 | 0.40 | 1.96 | 36.6 |  | inconclusive |
| FirmAge | Firm age based on CRSP | Barry and Brown (1984) | JFE | 1931–1980 | −0.016 | −0.18 | −0.16 | −1.28 |  |  | not reproduced |
| Governance | Governance Index | Gompers, Ishii and Metrick (2003) | QJE | 1990–1999 | 0.52 | 1.73 | −0.96 | −2.61 |  |  | not reproduced |
| Herf | Industry concentration (sales) | Hou and Robinson (2006) | JF | 1963–2001 | 0.22 | 1.97 | −0.090 | −0.65 | −40.9 |  | vanished |
| HerfAsset | Industry concentration (assets) | Hou and Robinson (2006) | JF | 1963–2001 | 0.18 | 1.36 | −0.24 | −1.60 |  |  | not reproduced |
| HerfBE | Industry concentration (equity) | Hou and Robinson (2006) | JF | 1963–2001 | 0.22 | 1.65 | −0.17 | −1.08 |  |  | not reproduced |
| PatentsRD | Patents to RD expenses | Hirschleifer, Hsu and Li (2013) | JFE | 1982–2008 | 0.31 | 2.68 |  |  |  |  | too few months |
| hire | Employment growth | Bazdresch, Belo and Lin (2014) | JPE | 1965–2010 | 0.51 | 5.32 | 0.15 | 0.75 | 30.4 | 0.031 | inconclusive |
| iomom_cust | Customers momentum | Menzly and Ozbas (2010) | JF | 1986–2005 | 0.42 | 1.83 | 0.23 | 1.04 |  |  | not reproduced |
| iomom_supp | Suppliers momentum | Menzly and Ozbas (2010) | JF | 1986–2005 | 0.63 | 3.06 | 0.074 | 0.41 | 11.8 |  | vanished |
| sinAlgo | Sin Stock (selection criteria) | Hong and Kacperczyk (2009) | JFE | 1926–2006 | 0.25 | 1.62 | 0.075 | 0.29 |  |  | not reproduced |
| AnnouncementReturn | Earnings announcement return | Chan, Jegadeesh and Lakonishok (1996) | JF | 1977–1992 | 1.14 | 10.9 | 0.86 | 8.46 | 75.7 | −0.12 | decayed |
| Beta | CAPM beta | Fama and MacBeth (1973) | JPE | 1929–1968 | 0.68 | 1.78 | 0.089 | 0.31 |  | −0.26 | not reproduced |
| BetaFP | Frazzini-Pedersen Beta | Frazzini and Pedersen (2014) | JFE | 1929–2012 | 0.022 | 0.074 | −0.093 | −0.17 |  | −0.22 | not reproduced |
| BetaLiquidityPS | Pastor-Stambaugh liquidity beta | Pastor and Stambaugh (2003) | JPE | 1968–1999 | 0.32 | 1.64 | 0.20 | 0.97 |  | 0.17 | not reproduced |
| BetaTailRisk | Tail risk beta | Kelly and Jiang (2014) | RFS | 1963–2010 | 0.46 | 2.94 | 0.22 | 0.81 | 47.2 | 0.18 | inconclusive |
| CoskewACX | Coskewness using daily returns | Ang, Chen and Xing (2006) | RFS | 1963–2001 | 0.29 | 3.06 | 0.40 | 2.11 | 137 |  | holds |
| Coskewness | Coskewness | Harvey and Siddique (2000) | JF | 1964–1993 | 0.27 | 1.97 | 0.23 | 1.95 | 87.0 |  | inconclusive |
| FirmAgeMom | Firm Age - Momentum | Zhang (2006) | JF | 1983–2001 | 2.22 | 5.85 | 0.77 | 2.73 | 34.5 | 0.32 | decayed |
| High52 | 52 week high | George and Hwang (2004) | JF | 1963–2001 | 0.42 | 1.80 | 0.16 | 0.40 |  | −0.25 | not reproduced |
| IdioVol3F | Idiosyncratic risk (3 factor) | Ang et al. (2006) | JF | 1963–2000 | 0.95 | 2.94 | 0.24 | 0.56 | 25.0 | −0.20 | inconclusive |
| IdioVolAHT | Idiosyncratic risk (AHT) | Ali, Hwang, and Trombley (2003) | JFE | 1976–1997 | 0.90 | 2.17 | 0.15 | 0.29 | 17.0 | −0.062 | inconclusive |
| IndMom | Industry Momentum | Grinblatt and Moskowitz (1999) | JF | 1963–1995 | 0.25 | 1.73 | 0.48 | 2.29 |  |  | not reproduced |
| IndRetBig | Industry return of big firms | Hou (2007) | RFS | 1972–2001 | 2.33 | 8.38 | 0.99 | 4.43 | 42.4 | −0.82 | decayed |
| IntMom | Intermediate Momentum | Novy-Marx (2012) | JFE | 1927–2010 | 1.26 | 5.73 | 0.68 | 1.37 | 53.8 | 0.49 | inconclusive |
| LRreversal | Long-run reversal | De Bondt and Thaler (1985) | JF | 1929–1982 | 0.80 | 3.16 | 0.36 | 1.29 | 45.4 | 0.088 | inconclusive |
| MRreversal | Medium-run reversal | De Bondt and Thaler (1985) | JF | 1933–1980 | 0.40 | 2.17 | 0.25 | 1.34 | 60.9 |  | inconclusive |
| MaxRet | Maximum return over month | Bali, Cakici, and Whitelaw (2011) | JFE | 1962–2005 | 0.85 | 2.51 | 0.18 | 0.40 | 21.6 | −0.12 | inconclusive |
| Mom12m | Momentum (12 month) | Jegadeesh and Titman (1993) | JF | 1964–1989 | 1.28 | 4.94 | 0.79 | 1.91 | 61.8 | −0.31 | inconclusive |
| Mom12mOffSeason | Momentum without the seasonal part | Heston and Sadka (2008) | JFE | 1965–2002 | 1.29 | 5.17 | 1.07 | 2.11 | 82.5 | 0.90 | holds |
| Mom6m | Momentum (6 month) | Jegadeesh and Titman (1993) | JF | 1964–1989 | 0.97 | 3.78 | 0.85 | 2.50 | 87.2 | 0.17 | holds |
| Mom6mJunk | Junk Stock Momentum | Avramov et al (2007) | JF | 1985–2003 | 2.05 | 4.60 | 0.86 | 2.08 | 42.2 | 0.54 | decayed |
| MomOffSeason | Off season long-term reversal | Heston and Sadka (2008) | JFE | 1965–2002 | 1.28 | 5.40 | 0.28 | 0.70 | 21.6 |  | vanished |
| MomOffSeason06YrPlus | Off season reversal years 6 to 10 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.61 | 4.71 | 0.44 | 2.08 | 71.4 |  | holds |
| MomOffSeason11YrPlus | Off season reversal years 11 to 15 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.21 | 2.02 | 0.28 | 1.46 | 131 |  | inconclusive |
| MomOffSeason16YrPlus | Off season reversal years 16 to 20 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.29 | 2.25 | 0.23 | 1.40 | 79.8 |  | inconclusive |
| MomRev | Momentum and LT Reversal | Chan and Ko (2006) | JOIM | 1965–2001 | 1.17 | 4.60 | 0.29 | 0.69 | 24.6 |  | vanished |
| MomSeason | Return seasonality years 2 to 5 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.82 | 5.48 | 0.10 | 0.40 | 12.7 |  | vanished |
| MomSeason06YrPlus | Return seasonality years 6 to 10 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.73 | 5.87 | 0.057 | 0.27 | 7.74 |  | vanished |
| MomSeason11YrPlus | Return seasonality years 11 to 15 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.73 | 7.51 | 0.18 | 0.99 | 24.2 |  | vanished |
| MomSeason16YrPlus | Return seasonality years 16 to 20 | Heston and Sadka (2008) | JFE | 1965–2002 | 0.61 | 5.12 | 0.41 | 2.46 | 67.3 |  | holds |
| MomSeasonShort | Return seasonality last year | Heston and Sadka (2008) | JFE | 1965–2002 | 1.35 | 8.54 | −0.031 | −0.14 | −2.34 | −0.58 | vanished |
| MomVol | Momentum in high volume stocks | Lee and Swaminathan (2000) | JF | 1965–1995 | 1.63 | 4.77 | 1.76 | 3.46 | 108 | 1.63 | holds |
| Price | Price | Blume and Husic (1973) | JF | 1932–1971 | 1.47 | 2.74 | 0.28 | 0.89 | 19.4 | −0.19 | vanished |
| PriceDelayRsq | Price delay r square | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.49 | 3.00 | 0.074 | 0.30 | 15.2 | −0.41 | inconclusive |
| PriceDelaySlope | Price delay coeff | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.15 | 1.92 | −0.012 | −0.083 |  |  | not reproduced |
| PriceDelayTstat | Price delay SE adjusted | Hou and Moskowitz (2005) | RFS | 1964–2001 | 0.15 | 1.93 | −0.0017 | −0.012 |  |  | not reproduced |
| RealizedVol | Realized (Total) Volatility | Ang et al. (2006) | JF | 1963–2000 | 0.84 | 2.38 | 0.074 | 0.15 | 8.84 |  | inconclusive |
| ResidualMomentum | Momentum based on FF3 residuals | Blitz, Huij and Martens (2011) | JEmpFin | 1930–2009 | 0.99 | 8.83 | 0.33 | 1.66 | 33.3 | −0.10 | vanished |
| ReturnSkew | Return skewness | Bali, Engle and Murray (2015) | Book | 1963–2012 | 0.43 | 4.67 | 0.25 | 1.29 | 57.9 | −0.99 | inconclusive |
| ReturnSkew3F | Idiosyncratic skewness (3F model) | Bali, Engle and Murray (2015) | Book | 1963–2012 | 0.30 | 3.80 | 0.13 | 0.82 | 42.9 | −1.03 | inconclusive |
| STreversal | Short term reversal | Jegadeesh (1990) | JF | 1934–1987 | 2.96 | 11.2 | 1.62 | 4.79 | 54.7 | −2.41 | decayed |
| Size | Size | Banz (1981) | JFE | 1926–1975 | 0.52 | 2.48 | 0.14 | 1.02 | 27.7 | −0.25 | inconclusive |
| TrendFactor | Trend Factor | Han, Zhou, Zhu (2016) | JFE | 1930–2014 | 1.74 | 12.8 | 0.34 | 1.15 | 19.7 |  | vanished |
| betaVIX | Systematic volatility | Ang et al. (2006) | JF | 1986–2000 | 1.08 | 3.77 | 0.17 | 0.84 | 15.8 | −0.26 | vanished |
| retConglomerate | Conglomerate return | Cohen and Lou (2012) | JFE | 1977–2009 | 1.36 | 7.10 | 0.39 | 1.86 | 28.7 | −0.33 | vanished |
| BidAskSpread | Bid-ask spread | Amihud and Mendelson (1986) | JFE | 1961–1980 | 0.74 | 1.71 | −0.071 | −0.20 |  | −1.69 | not reproduced |
| DolVol | Past trading volume | Brennan, Chordia, Subra (1998) | JFE | 1966–1995 | 0.78 | 3.16 | 0.36 | 2.15 | 46.7 | −0.44 | holds |
| Illiquidity | Amihud's illiquidity | Amihud (2002) | JFM | 1964–1997 | 0.39 | 2.74 | 0.030 | 0.28 | 7.84 | −0.040 | vanished |
| ProbInformedTrading | Probability of Informed Trading | Easley, Hvidkjaer and O'Hara (2002) | JF | 1984–1998 | 1.60 | 2.71 | 0.48 | 0.56 | 29.7 |  | inconclusive |
| ShareVol | Share Volume | Datar, Naik and Radcliffe (1998) | JFM | 1962–1991 | 0.76 | 4.25 | 0.078 | 0.49 | 10.3 |  | vanished |
| ShortInterest | Short Interest | Dechow et al. (2001) | JFE | 1976–1993 | 0.81 | 5.88 | 0.91 | 5.66 | 112 | 0.77 | holds |
| VolMkt | Volume to market equity | Haugen and Baker (1996) | JFE | 1979–1993 | 0.46 | 1.68 | 0.38 | 1.48 |  |  | not reproduced |
| VolSD | Volume Variance | Chordia, Subra, Anshuman (2001) | JFE | 1966–1995 | 0.39 | 3.27 | −0.028 | −0.15 | −7.33 |  | vanished |
| VolumeTrend | Volume Trend | Haugen and Baker (1996) | JFE | 1979–1993 | 0.55 | 2.53 | 0.68 | 5.51 | 122 |  | holds |
| std_turn | Share turnover volatility | Chordia, Subra, Anshuman (2001) | JFE | 1966–1995 | 0.80 | 3.58 | 0.12 | 0.27 | 14.6 | −0.057 | inconclusive |
| zerotrade12M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.63 | 3.82 | 0.10 | 0.29 | 16.3 |  | inconclusive |
| zerotrade1M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.62 | 3.89 | 0.20 | 0.58 | 31.5 |  | inconclusive |
| zerotrade6M | Days with zero trades | Liu (2006) | JFE | 1960–2003 | 0.61 | 3.63 | 0.18 | 0.50 | 29.0 |  | inconclusive |
<!-- /table -->
