# IF01 | Can public institutional activity improve Signal C?

28 December 2026 · EXPLORATORY · NO ADVANCEMENT · D-001 stands

**The original ordering lost money under both overlays.** One secondary way of ordering purchases gained 8.61%. Both winners came from Netflix. Every other feasible opportunity the winning account skipped lost money. On 497 external stock tickers, firm activity found movement largely explained by pre-existing volatility. Actual informed opening purchases and their speed of repricing remain unmeasured.

[Protocol](PROTOCOL.md) at 64409fd · [Coverage amendment](COVERAGE.md) at 55cfcb2 · [Classification and source hashes](SEALED.sha256) at 3be8829 · [Outside stock freeze](EXPANSION.md) at 6db76e1 · [Hypothesis audit](REVIEW.md) · [Reproduction and sources](REPRODUCE.md)

## 1. What could be observed?

The [Cboe sample](https://datashop.cboe.com/download/sample/218) contained two intraday slices and a partial end-of-day file for a single Friday, 28 March 2025, zero matching signal days. Category, opening and buy/sell fields are useful. A real-time feed and synchronized tradable quotes would be needed to measure residual value after observation. A professional order can be hedging. Information remains latent even with these fields.

- **F** uses yesterday's unusually high fraction of both call and put activity in OCC firm accounts. Day refers to the previous session before C. All 94 planned reports loaded, followed by 82 test weeks after the 12-week minimum history. Assumed availability by signal close, actual dissemination latency unverified. Firm can be dealer activity. Institutions can be customers.
- **H** uses newly disclosed two-sided long holdings by continuing managers. 16 SEC bulk archives, 1,921,492 positive option records before screens. 82,208 eligible manager reports with explicit N, 1,234,507 matched valid-format option records. A cohort is usable only after quarter end plus 50 days. Thirteen disclosure cohorts enter SC01. The wider coverage check admitted blank flags and increased eligibility to 121,063 reports. Holdings obscure combinations, execution dates and short legs. A revised bulk file may differ from its first public vintage.

## 2. Did activity find underpriced moves?

C is elevated volume on both sides for the same target expiry. An extreme moves at least twice the signal ATM straddle price between the next close and exit. On each row, the comparator is **other C on the same coverage**, including when neither would be affordable. Pair figures are modeled EUR per feasible standard pair, separate from the funding path.

| Screen | Price-scaled extremes vs other C | Increment, pp [97.5%] | Raw 5% moves | Feasible extremes | Feasible wins | Mean net vs other C | Net difference [97.5%] |
|---|---|---|---|---|---|---|---|
| C + H | 7/96 vs 26/336 | −0.45 [−6.03, +5.19] | 45/96 vs 143/336 | 0/14 vs 6/88 | 1/14 | −62.13 vs −26.39 | −35.74 [−100.39, +8.39] |
| C + F | 4/39 vs 18/198 | +1.17 [−10.66, +15.93] | 18/39 vs 87/198 | 1/15 vs 4/26 | 2/15 | −30.77 vs +27.59 | −58.36 [−212.06, +84.33] |
| C + wider H | 5/103 vs 28/329 | −2.92 | 50/103 vs 138/329 | 0/24 vs 6/78 | 1/24 | −63.63 vs −21.34 | −42.28 [−110.38, +0.61] |

Eight-week resampling retains empty weeks and simultaneous names. For F, 9,997 of 10,000 resamples supported the net comparison. Absolute net intervals were [−91.86, −35.03] H and [−73.76, +60.20] F. Whole-quarter resampling for H gave [−92.65, −46.81] for level and [−101.59, +5.72] for difference. These empirical intervals miss unobserved tails. Among common weeks, priced-event differences were −0.88 pp on 65 H weeks and +0.87 pp on 23 F weeks. Only six and three weeks respectively supported a feasible same-week comparison, with mean differences −5.01 and −306.15. Discount the apparent precision.

- H without requiring C had 68/616 extremes and averaged −39.35 on 99 feasible pairs. F had 11/171 and averaged −34.53 on 37. The baseline C mean changed from −31.29 on 102 over the longer window to +6.24 on 41 in F coverage.
- Within C, H averaged −62.60 through 2024 on ten and −60.96 thereafter on four. Ten issuers. Removing its best leaves −70.78, excluding AMD and Tesla −57.38. F had no early window. Its 12 feasible pairs in 2026 averaged −49.96. Removing its best leaves −50.81. Neither AMD nor Tesla appeared.
- C + F mean debit was 77.10 and net resale 46.34. Underlying exit intrinsic averaged 35.59 against premium alone of 73.47. H had 73.20 debit, 11.07 resale, 22.04 intrinsic and 69.38 premium. Midpoint diagnostics with screened exits still averaged −19.45 F and −52.49 H. Each intersection lost credit on one unverified in-the-money leg. Even using available positive bids regardless of the quality screen gave means of −17.58 and −48.67 respectively. Midpoints and these bids are sensitivity marks only.
- Same-strike combined asks on 12 of 15 F cases changed a median −12.73% before signal and −3.33% from signal to entry. On 22 of 26 remaining C cases the medians were −22.06% and −2.15%. Corresponding H figures were −15.03% and −7.58% on 13/14 versus −18.18% and −8.00% on 73/88. Conditioning on future affordable entry, moving spot, time decay and lack of trade timestamps prevent inferring a lead, a change in implied volatility or an earlier attainable price.

## 3. Shared-account simulations

Each alternative starts with the same stake. Buy up to one pair at once. Rank by lowest combined relative spread before applying the filter in the primary path. Scan applies the condition before ranking. No replacement after rejected entry. C here always means the options-volume signal. Dates are signal dates. Returns cumulative, idle cash 0%.

| Period and rule | Picks | Buys | Wins | Net | Closed drawdown | Stress | Skip best profitable entry and rerun |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sep 2023–Oct 2026, no filter |150|31|2|−99.44%|99.44%|−99.97%|−98.80%|
| C |32|16|1|−79.26%|79.26%|−84.37%|−93.12%|
| H |25|14|1|−68.83%|70.86%|−72.86%|−75.80%|
| **C + H** |6|3|0|−13.19%|13.19%|−14.18%|−13.19%|
| C scan |82|18|0|−99.50%|99.50%|−98.13%|−99.50%|
| C + H scan |21|10|1|−40.34%|42.28%|−43.55%|−48.48%|
| C + wider H |8|5|0|−22.45%|22.45%|−23.91%|−22.45%|
| C + wider H scan |28|16|1|−62.33%|63.55%|−66.82%|−61.91%|
| Apr 2025–Oct 2026, no filter |80|26|5|−25.09%|26.99%|−33.00%|−47.04%|
| C |17|8|1|−20.17%|20.17%|−22.59%|−34.03%|
| F |22|11|2|−18.19%|27.35%|−21.83%|−41.13%|
| **C + F** |9|5|1|−7.04%|13.71%|−8.71%|−20.90%|
| C scan |40|16|3|−6.98%|24.34%|−11.98%|−26.85%|
| C + F scan |15|8|2|+8.61%|10.92%|+6.08%|−13.29%|

**Why the one positive path deserves scrutiny.** Of 15 feasible F+C pairs, 13 were NFLX and two BAC. Seven of eight purchases and both winners were NFLX. Six overlapping losers and one lower-priority losing candidate went unbought. The portfolio benefited from their exclusion. [Netflix's split](https://ir.netflix.net/investor-news-and-events/financial-releases/press-release-details/2025/Netflix-Announces-Ten-For-One-Stock-Split/) coincided with a shift in both comparisons. Before split, zero of five valid Netflix C signals met the signal-day price cap. After split, 23 of 23 did. Median weekly firm participation changed from 0.25% to 2.68% for calls and 0.43% to 4.85% for puts. Treat a structural shift in accessibility as a rival explanation. No split causality assumed. One of the included losses had an unverified exit.

**Post-result challenge.** Hold fixed the two tickers, their numbers of F labels and their own signal-day capped C opportunities (13/23 and 3/9). Rotate the labels within each issuer and rerun ranking, execution screens and funding. 22/207 rotations did at least as well including the original. Randomly reassign labels 100,000 times and 9,307 did at least as well. Conditional on exactly eight fills, 3,332/33,154 did. These are selection diagnostics with arbitrary exchangeability and overlapping exposures. They are neither fresh validation nor formal significance tests.

## 4. How much can the evidence grow?

Across all 94 OCC reports, the identical F calculation yields **240,136** eligible symbol-weeks, 4,604 roots and 11,450 alerts across 2,211 roots. The original 32 yield 2,624 readings and 304 alerts before option screens. This is 91.5 times the breadth with only 82 weekly test dates. Root changes and nonstandard contracts need mapping. Across 15 SEC quarter transitions, 72,308 checksum-valid identifiers counted by quarter have at least one reported leg among continuing managers. 2,690 identifier-quarters clear the H breadth and sign requirements before ranking. They include funds and reporting artifacts. These are inventory counts.

The [separately frozen expansion](EXPANSION.md) excludes the SC01 stocks. 38,629 potential constituent-weeks, 37,169 with F history, 33 missing endpoint returns, two missing volatility readings, 37,136 usable, **497 tickers**. Use membership at signal, not current names. The holding window spans 8–10 sessions. Same time regime, possible ticker changes and backfilled membership, stock prices only. Pooled alerts showed 1,307/3,458 absolute moves of 5% or more versus 11,633/33,678. Mean trailing daily volatility was already 2.28% versus 2.10%.

| Outcome, percentage points | Pooled difference | Same week [95%] | Same week and trailing volatility fifth [95%] | Issuer and week fixed effects (two-way SE) |
|---|---:|---:|---:|---:|
| Absolute move ≥5% | +3.25 | +2.58 [+0.79, +4.24] | +0.56 [−0.92, +2.00] | +0.30 (0.87) |
| Mean absolute return | +0.35 | +0.28 [+0.02, +0.53] | +0.04 [−0.18, +0.27] | −0.02 (0.10) |
| Twice trailing normal expected absolute move | −1.05 | −0.61 [−2.14, +0.83] | −0.42 [−1.75, +0.89] | −0.78 (0.59) |

Same-week 5% uplift was +2.31 pp in 2025 and +2.83 in 2026. Volatility-matched values were +0.13 and +0.96, both uncertain. Excluding GOOG gave +2.61 and +0.57. The activity identifies volatile stocks, with no reliable incremental extreme forecast here. This test has no option cost or imbalance data. It cannot answer how those names would have paid.

**Decision proposed.** Archive these two implementations. Preserve the signed demand question as unmeasured. Require independent data showing opening direction, paired trades, publication time and later quotes before revisiting it. No retuning, no spending and no change to G0.