# Three mechanisms 01 · no advancement

27 December 2026 · exploratory historical diagnostics · D-001 stands. The strongest statistical pattern was jump frequency across issuers. It did not improve on the options benchmark. A positive call replay was concentrated in bank rebounds and lacked reliable exits. No independently demonstrated edge. No purchase, deployment or trading.

## Evidence sequence

Starting [proposal and economic rationale](../../project/TEN_MECHANISMS.md) at 907db539. [Public protocol](PROTOCOL.md) d2b9ee61 before loading price outcomes, [market challenge](JUMP_CHALLENGE.md) 5e3ca29d after the public stock screen, [cache extension](CACHE_PROTOCOL.md) e05f0acb after the public results, [A challenge](A_CHALLENGE.md) 400e5caa after the local replay. These are sequential exploratory decisions. They do not form one independent preregistered confirmation. Public summary and schema information was visible during source selection. The stock and option samples overlap earlier work.

## 1 · Underlying evidence

143 surviving stocks, 3,690 sessions to 29 August 2024. Of 8,041 on-calendar reports, 7,937 cleared timing/spacing screens. The 2026 membership list is a material survivorship bias. This is a retrospective mechanism check. Benchmarks include the target, slightly shrinking excess moves. No intraday fills assumed.

Late period 2018 onward, means equally weighted across 27 paired quarters. Intervals are exploratory 98.33% quarter block bootstrap intervals in percentage points, adjusted for three primary contrasts only. Positive quarters and sensitivity are in [full output](PUBLIC_OUTPUT.txt).

| Question | Target / comparator events | Target | Comparator | Difference and interval | Early difference |
|---|---:|---:|---:|---:|---:|
| A · Strong vs mild EPS beat after positive reaction, delayed 20-session excess | 642 / 966 | +0.145% | −0.207% | +0.352 [−0.438, +1.069] | −0.511 |
| B · Prior eight mean absolute reaction ≥5% vs below, chance of ≥8% absolute move | 591 / 3,053 | 26.70% | 6.55% | +20.16 [14.90, 25.35] | +23.13 |
| C · Other vs earnings selloffs, delayed five-session excess | 1,690 / 550 | ~0.000% | −0.043% | +0.043 [−0.654, +0.676] | +0.054 |

A flips sign across periods. A target excess becomes −0.355% after 50 bp illustrative drag. C fails even with 10 bp. The public C comparison excludes earnings within two future sessions retrospectively. The cache version uses past-only exclusions. Unclassified news is not verified absence of news. Neither A nor C measures the full revenue or news proposal.

B survived removing AMD and Tesla (+18.53 points), dropping the strongest quarter (+19.34) and beat the pooled event forecast on Brier loss (0.08298 vs 0.08966). The recent-volatility-only logistic comparator also improved with event history (0.10075 to 0.08401), particularly in 2020. A post hoc within-company check found only 12 of 53 switchers with a positive difference. Adding company and quarter indicators gave −3.01 points, approximate two-way clustered SE 2.29. Treat short-panel conditioning on lagged outcomes cautiously. The evidence supports distinguishing naturally volatile firms much more than timing exceptional quarters within a firm.

## 2 · Does the market already know?

[EarningsWatcher](https://earnings-watcher.com), *Earnings implied moves vs actual moves*, October 2026, CC BY 4.0, transformed to prior-only histories and aggregate statistics. 3,393 reports, 210 issuers. Only 1,711 eligible after history, February 2024 to September 2026. No earlier eligible observations. Use close changes, never the best intraday price.

| Group | N | Mean absolute reaction | Mean implied | Mean gap, percentage points | Close exceeded implied |
|---|---:|---:|---:|---:|---:|
| High prior | 912 | 8.21% | 9.82% | −1.60 [−2.28, −0.85] | 34.4% |
| Low prior | 799 | 4.35% | 5.41% | −1.06 | 32.7% |
| Prior mean above current implied, overlaps above | 368 | 7.30% | 8.09% | −0.79 [−1.56, +0.05] | 38.9% |

High-prior gap negative each year and −1.64 points excluding AMD and Tesla. In the annual walk-forward 2025–26 comparison (1,346 observations), Brier loss was 0.17275 using implied alone and 0.17329 adding history. Lower is better. Gain interval [−0.00228, 0.00121]. This fails the incremental forecast hurdle. The implied move covers remaining maturity, so the gap does not measure a straddle's profit or show that selling works.

[Second panel](https://github.com/erictao947/earnings-vol-study) has 507 usable estimates out of 639 but 12 exceed 100% of spot. Quarantine. Overlapping close magnitudes agree within 0.25 points on 371 of 377, yet implied estimates differ by a median 2.03 points. Different strikes, expiries or corporate-action treatment could explain it. Never pool them. In the primary stock panel 578 of 580 matched close moves agree with EarningsWatcher within 0.25 points.

[Alexiou et al. (2025)](https://doi.org/10.1093/rof/rfaf016) also find identifiable high-jump events with expensive hedging and weak long-option returns. [Skew research](https://doi.org/10.1111/fire.70031) suggests checking the wings separately. [Martineau](https://econpapers.repec.org/article/nowjnlcfr/104.00000122.htm) challenges plain drift. [Longer surprise history](https://ideas.repec.org/a/eee/finlet/v86y2025ipes1544612325020057.html) is a different hypothesis. [Overnight jump reversals](https://doi.org/10.1016/j.jbef.2026.101220) concern a different trading clock. None validates these implementations.

## 3 · Local EOD challenge

All 32 company directories from the 48-name cache, SPY benchmark. Calls after a strong earnings beat (A) or selloff (C). B buys both directions before earnings. One-lot aggregate P&L in USD over overlapping candidates, no cash constraint in this table beyond contract filters. ATM is uncapped here. Costs include modeled commission. Unqualified exit legs receive zero. Complete-case selection favours liquid winners and is unreliable in the opposite direction.

| Arm | Signals | Selected | Entries | Complete exits | Positive | Aggregate net | Stress net | Ex best net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A strong | 56 | 37 | 29 | 15 | 9 | +3499 | +3411 | +1818 |
| A mild | 73 | 41 | 27 | 9 | 6 | −1084 | −1156 | −1402 |
| B ATM high | 124 | 121 | 118 | 69 | 42 | −12051 | −12893 | −18720 |
| B ATM low | 179 | 177 | 158 | 94 | 51 | −32695 | −33821 | −43949 |
| B tail high | 124 | 93 | 33 | 1 | 5 | −2687 | −2857 | −2828 |
| B tail low | 179 | 124 | 74 | 10 | 16 | −1754 | −2186 | −2361 |
| C other | 245 | 194 | 146 | 77 | 28 | −3034 | −3480 | −4037 |
| C earnings | 72 | 60 | 43 | 25 | 8 | −480 | −616 | −1155 |

Secondary ATM cases with prior moves exceeding selection debit had +2864 across 64 entries but −3805 without one winner, median debit 2396.50. High-history ATM had zero capped account entries. C other changes from −3034 to +2134 when conditioned on complete exits. Neither treatment establishes real profit. Cheap tail contracts are particularly damaged by exit censoring.

### Hostile checks on A

- Single-position chronological simulation selected 12 entries, four winners, six valid exits. Four rejected exits had zero bids and two failed other filters. Approximately 91% of net gains came from a single GS call in spring 2025. Deleting its two largest gains at fixed dates turned the result negative. Removing GS alone admits replacements and retains a gain. Removing BAC, GS, JPM and MS together yields a loss. Nine of 12 selected positions were banks.
- The four winners were retraced to the source files and their computed gains matched. The dominant entry's last trade was at 11:35, not evidence of closing depth. Last trade time does not timestamp the quote. Restricting entries to trades after 15:45 as an activity proxy still showed a smaller gain. No executable price verification. A drawdown from closed balances omits intratrade exposure.
- Same-date alternatives among other eligible names matched or beat the strategy 1,348 times in 10,000 random paths. Seven to 27 choices per date. This is a conditional placebo and not a multiple-testing-corrected p-value. Different sectors, spread quality and volatility remain confounds.
- The fresh January–September 2026 diagnostic used a different EPS vendor and inferred timing. 94 reports, 80 matching external moves within 0.25 points on 80 comparisons. 20 strong signals, five selections, two entries, zero validated exits. One zero bid. No positive evidence. Not an independent holdout.

### Reproduction and limitations

Use private staging outside Git. Source commits in protocols. For screen.py save the first 150 ITOT symbols as names, the earnings header and first 20,000 rows as eps.csv and each available adjusted price file as TICKER.csv. Missing APP, CRH, DASH, HOOD, MRSH and PLTR, excluded GOOG. For jump.py use earnings_implied_moves.csv as ew.csv and events_enriched.csv as et.csv. Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0. Pass staging directory as first argument to each. Run events.py the same way, piping stdout to UTF-8 events.csv. It emits 635 dated records. Run cache.py with cache root, events.csv and private starting balance. For audit.py use those arguments plus a headerless CSV of ticker, date, PM flag, estimate, surprise percent and optional EarningsWatcher reaction, comma separated. Recreate using the [Public history pages](https://public.com/stocks/gs/earnings) substituting each symbol, A_CHALLENGE.md and sorted rows, LF without final newline. Snapshot SHA256 e16f227eea2f1e82dd38060173940d7052b50dd796e643c06a75f28c95d821c7. The vendor may revise it. Never commit raw inputs. Local run used Python 3.13.15, read 1,739 files, digest bd1707e2802dc6ad5c5deaad6709e0f61d61ac084499acb2e70b63b65e1142f5. Local checkout christiania-one-pipeline fb72f2e8758db41211f21c48f1428e9e5a56f1bc differed from the PR 185 base 4ad990fa. No local checkout code imported, edited or deployed.

Direct price-ratio arithmetic and report timing assertions passed. Re-read GitHub public scripts reproduced the outputs byte for byte. Local audit rechecked gains and cash path consistency. Activity filters and relaxed exit diagnostics were post hoc. Public B2 used a pooled logistic baseline with earlier years only. Market and quarter blocks do not remove all dependence. No exact point-in-time event calendar, synchronized bid/ask, funding or exchange fill validation. No independent review. Reject promotion of all three. Before further research require verifiable exit evidence and a genuinely unused sample. If unavailable, stop.
