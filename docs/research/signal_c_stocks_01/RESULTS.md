# SC01 | Signal C on 32 individual stocks

28 December 2026 · EXPLORATORY TRANSFER FAILED · NO TRADE · D-001 stands

**The ETF effect did not transfer to these stocks.** The literal OF01 account lost 79.26%. In the whole feasible opportunity set, a loss remained even at simulated midpoints. The result is adverse evidence about this measurement of volume and this exposure. It cannot settle whether informed, signed institutional opening orders reveal underpriced jumps.

[Frozen study](https://github.com/Drekkie86/trade-log/blob/7dd01d31ba251108ee951426632e88cfecb70485/docs/research/signal_c_stocks_01/PROTOCOL.md) · [Classification digests](https://github.com/Drekkie86/trade-log/blob/c331f3812b92d27f249cffd7b44a589e3804e1c1/docs/research/signal_c_stocks_01/SEALED.sha256) · [Post-result checks](CHALLENGE.md) · [Reproduction](REPRODUCE.md)

## 1. Was magnitude predictable relative to price?

32 stocks, 856 sessions in the cache from 12 June 2023 to 6 November 2026. Four stock-day option files absent across the inventory. 176 Friday targets per stock. Of 5,632 combinations, 3,535 cleared the quote and corporate-action screens. Exclusions were wing width 1,330, wing volume 302, ATM width 229, ATM volume 206, wing market 15, corporate actions 10 and wing distance 5. Another 636 lacked enough rank history. The 2,899 complete forecasts span 152 entry dates, with first signal 27 September 2023 and final exit 5 November 2026. 31 names generated at least one of the 432 C alerts. 135 alerts cleared the signal premium cap, 102 also qualified at next close, spanning only 18 stocks, 67 dates and 22 merged holding periods. Simultaneous or consecutive windows share shocks. 22 is a descriptive count, not a statistical sample size.

| Test | C | Other | Difference with 95% block limits |
|---|---:|---:|---:|
| Raw absolute move ≥5% | 188/432 (43.52%) | 1,082/2,467 (43.86%) | −0.34 pp [−6.17, +5.24] |
| Absolute move ≥2 times signal ATM straddle midpoint | 33/432 (7.64%) | 251/2,467 (10.17%) | −2.53 pp [−5.56, +0.47] |
| Same hurdle among feasible pairs | 6/102 (5.88%) | 56/546 (10.26%) | −4.37 pp [−10.03, +2.42] |
| Average feasible net, EUR per pair | −31.29 | −3.45 | −27.84 [−63.74, +22.13] |
| Net, equally weighted on 60 common weeks | −30.55 | −7.98 | −22.58 [−59.70, +24.38] |

The threshold measures a large movement relative to contemporaneous prices. Actual pair profit is a separate calculation. Mean C net 95% interval −59.50 to +14.23. Four- and thirteen-week blocks gave [−60.32, +13.81] and [−59.28, +13.72]. Matched forecast difference −2.96 pp over 129 weeks. This history argues against a large, general doubling of tail frequency. Positive expectancy is still statistically possible, but the money test is well below its hurdle.

| Entry years | Feasible C | C net / pair | Other net / pair |
|---|---:|---:|---:|
| 2023 partial | 18 | −55.45 | +7.89 |
| 2024 | 35 | −65.95 | −15.80 |
| 2025 | 26 | −21.96 | +9.39 |
| 2026 partial | 23 | +29.80 | −9.01 |
| Through 2024 | 53 | −62.38 | −8.27 |
| From 2025 | 49 | +2.34 | +4.88 |

Only Intel had positive aggregate net among the 18 issuers with feasible C entries. Two overlapping Intel observations in March–April 2026 each caught the same run. Excluding Intel, 2026 averaged −42.03 and the full period −56.40. Omitting only the best feasible C pair gave −41.63. Excluding AMD and Tesla left 97 at −27.23 versus other pairs at −9.38. Tesla generated alerts but no affordable qualifying C pairs.

## 2. Is the volume informed?

[Ni, Pan and Poteshman](https://web.mit.edu/people/junpan/npp.pdf) measure non-market-maker net volatility demand. The [EOD fields](https://thetadata.net/docs/operations/option_history_eod.html) give unsigned contracts and trade counts. A larger average print can reflect hedges, rolls or a few blocks. Split orders may look small. The data cannot establish intent, net purchases or common ownership. This is the limit on the attribution test.

- Across all C forecasts the top quarter by typical trade size for that issuer and expiry class had 15/198 priced extremes (7.58%) versus 18/234 (7.69%). No broad size effect.
- Within feasible C, larger prints had 6/67 priced extremes versus 0/35 and net −14.94 versus −62.60. Difference +47.66, 97.5% interval [−5.15, +122.85]. All six were concentrated in three merged periods. Intel accounted for four. The size contrast for extremes has a nominal bootstrap interval [+1.64, +18.07] pp. Resampling an all-zero comparison group mechanically sets its rate to zero. Even with independent observations an exact two-sided 97.5% binomial upper limit is 11.77% for 0/35. Do not treat it as conclusive.
- 453 [SEC results filings](https://www.sec.gov/files/form8-k.pdf) were tagged retrospectively, using 8-K Item 2.02 through two sessions after planned exit. These are imperfect event markers, never used in selection. Among 83 C forecasts with a filing, 6.02% exceeded the price hurdle versus 9.62% for other forecasts with filings. Outside these windows it was 8.02% versus 10.34%. Feasible C net was −43.49 with filings and −29.51 otherwise. Data can be revised, dates may lag news and reporting practice differs.
- 217/432 C alerts followed an absolute five-session move of at least 5%, compared with 643/2,467 others. In this prior-shock group C exceeded the price hurdle 4.61% versus 10.42%. In the quieter group C was 10.70% versus 10.09%. Both C groups lost money, −54.31 and −11.62 per feasible pair. This fits an activity response to existing news. It does not establish cause.

## 3. Was the option price cheap enough?

The straddle midpoint averaged 6.75% of spot for C versus 6.40% otherwise. Absolute moves from next close to exit averaged 6.22% versus 6.15%. Horizons differ by design. Both were compared on the same clock within groups. The increase in market pricing was larger than the increase in subsequent movement.

The frozen price comparison uses an ATM straddle versus a trailing volatility benchmark, then scores the actual two wings. 69 relatively cheap C pairs averaged −26.36 versus −41.61 on 33 others. Difference +15.24 [−24.90, +77.50] at 97.5%. Among cheap pairs without C the mean was +5.61 on 313, leaving a C difference of −31.97. These comparisons do not validate separate rules.

| Average EUR per feasible C pair | Value |
|---|---:|
| Premium at entry asks before fees and FX friction | 77.45 |
| Intrinsic at scheduled exit | 44.26 |
| Paid including costs | 81.27 |
| Received net | 49.97 |
| Net even with midpoint marks, no fees or FX friction, screened exits only | −20.25 |
| Net at screened asks and bids | −31.29 |
| Net with available unscreened positive exit bids | −26.98 |
| Net under extra slippage | −35.92 |

16 wins averaged +208.11. The other 86 averaged −75.83. At these observed magnitudes the break-even win fraction was 26.7% versus 15.7% observed. Holding 16 wins fixed would require a mean win of 407.60. These are arithmetic sensitivities, not parameters to tune. Of 204 C exit legs, 95 had explicit zero bids and three failed verification including two uncredited ITM legs. Across the 648 feasible pairs, 631 zero bids and 19 verification failures including ten ITM legs. No failures affected a funded C trade. No tax, forced exercise, interest, fixed overhead or proof of simultaneous execution.

## One private account per comparison

Relative spread determines priority. The literal transfer chooses a single stock first, tests C second. The scan chooses among C stocks. Price is applied in the indicated order, without changing C. Never combine these alternatives. All percentages are cumulative, no deposits. Max DD is closed-equity drawdown. Sensitivities rerun funding and overlap checks. Removing a position can free capital or admit a different trade.

| Ordering | Selected | Buys / wins | Return | Max DD | Longest loss streak | Extra slippage | Omit best | Omit AMD and TSLA after selection |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| No activity filter | 150 | 31 / 2 | −99.44% | 99.44% | 15 | −99.97% | −98.80% | −63.20% |
| **Original selection then C** | **32** | **16 / 1** | **−79.26%** | **79.26%** | **11** | **−84.37%** | **−93.12%** | **−49.42%** |
| C then selection | 82 | 18 / 0 | −99.50% | 99.50% | 18 | −98.13% | −99.50% | −78.95% |
| Original selection then C and price | 22 | 12 / 0 | −74.96% | 74.96% | 12 | −78.84% | −74.96% | −45.11% |
| C and price then selection | 62 | 31 / 5 | −43.63% | 96.27% | 19 | −99.51% | −13.07% | −13.78% |

Cash change 0%. Original selection skipped eight overlaps, six over the entry cap and two wide entries. Only one of the 16 profitable C pairs entered that account. The unrestricted C scan missed 30 opportunities due to depleted capital. Stricter traded-entry and active-exit screens and unscreened marks left every funded C result unchanged. No claim of absolute return from comparison with an unfiltered account that depleted earlier.

## Separate earlier history

[Graupe](https://www.kaggle.com/general/395148) data for AAPL from 2016, TSLA from 2019, NVDA from 2020, through 2022 and AAPL Q1 2023. [Calendar correction](CALENDAR.md) before return linkage. 358 forecasts, 10 missing price outcomes. 11/94 versus 31/254 priced extremes. Only AAPL reached the final feasible sample, with mean net −50.37 on 16 C pairs versus −18.38 on 35 others. Literal account lost 51.44% on 11 buys. One unverified ITM exit makes this fragile. The data include irregular dates and extensive missing or zero volumes. Keep as a limited external challenge only. Do not join the capital paths.

## After seeing results

[Challenge scope](CHALLENGE.md). Signal-to-entry absolute moves averaged 2.14% versus 1.77%. Measuring from signal close instead yielded 11.11% versus 11.35% extreme moves. Any close between entry and exit crossed the original hurdle 12.04% versus 13.74%. Delayed entry alone does not explain the shortfall. No hindsight exit applied.

Issuer and week fixed effects yielded −2.25 pp for the hurdle and −38.27 for feasible net differences. Adding the prior shock, contemporaneous straddle price scale and retrospective filing flag gave −1.48 pp and −32.58. Descriptive only. The intersection of larger prints and relatively cheap C averaged −6.17 on 45 pairs and −57.11 on 40 excluding Intel. Others with the same two characteristics averaged +4.12 on 74. In 10,000 random-priority C scans, 31 of 82 selection weeks offered a choice, and no path beat idle cash. This is ranking sensitivity conditional on one history, not an estimate of future success probability.

**Recommendation.** Keep the economic hypothesis on record. Do not trade or retune unsigned C on this sample. Reopen this same question only for genuinely unused evidence that distinguishes signed opening demand from hedges and checks concurrent executable prices. Demand a positive net lower bound and independent reproduction. No current gate change or inference that rare jumps never pay.