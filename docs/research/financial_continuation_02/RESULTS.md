# A3 · Bank concentration and earnings continuation

27 December 2026 · EXPLORATORY FAIL for advancement. The cash simulation in [A1](../three_mechanisms_01/RESULTS.md) reproduces. Evidence for an earnings-based selection advantage does not. Park the variant. D-001 and NO TRADE remain. No independent signoff, new data purchase or execution.

[Base protocol](PROTOCOL.md) 44efeb6b before extending the price panel · [tail checks](TAIL_AUDIT.md) e521db87 after the initial counts · [timing checks](TIMING_AUDIT.md) 268b805a after the matched comparison · [company releases](RELEASE_AUDIT.md) · [aggregate output](PUBLIC_OUTPUT.txt).

## Does the stock forecast travel beyond the original firms?

Of 77 financial constituents, 65 had exact ticker histories, 42 outside A1's first 150. Current membership conditions on survival. The 3,693 on-calendar reports yielded 3,654 timing/spacing eligible events and 1,466 positive reactions meeting the EPS and horizon rules. Incremental company histories reduce direct selection overlap, but dates overlap prior work. They are not independent confirmation. Keep revised EPS and prices, eligibility, and calendar quality in mind.

Target is a positive market-relative reaction to 10–100% EPS upside. Comparator is a positive reaction with 0–under 10% upside. From the following close, measure 20-session adjusted return minus compounded daily equal-weight financial peers excluding the reporting issuer. Each quarter containing both arms has equal weight. Intervals use 10,000 paired-quarter resamples, exploratory 95%, without correction for earlier searches.

| Sample | Strong / mild | Strong excess | Mild excess | Difference, percentage points [interval] |
|---|---:|---:|---:|---:|
| Additional firms 2011–17 | 176 / 282 | −0.132% | +0.011% | −0.144 [−0.902, +0.687] |
| Additional firms 2018–Aug 2024 | 215 / 266 | +0.254% | −0.566% | +0.820 [−0.320, +2.032] |
| All financials 2018–Aug 2024 | 312 / 431 | +0.077% | −0.467% | +0.544 [−0.293, +1.394] |
| Excluding four core banks, late | 279 / 410 | +0.215% | −0.443% | +0.659 [−0.216, +1.563] |

The primary difference was positive in 15 of 27 quarters. Removing individual issuers leaves +0.59 to +0.98 points and removing the strongest quarter leaves +0.52. Equal year blocks give [+0.053,+1.549] with only seven years, different weighting and an incomplete final year. The frozen quarter interval includes zero, the early result reverses sign, and the long arm after illustrative 50 bp drag is −0.246% relative to peers. No pass. The difference is mostly weak comparator performance. Broker costs were not estimated by this drag. Industry comparisons are sparse and descriptive only.

## Check the right tail that matters to a call buyer

| Late additions | Strong | Mild | Other financial company matched to strong on date and prior volatility |
|---|---:|---:|---:|
| Events | 215 | 266 | 215 |
| Stock gained at least 15% | 12 | 2 | 14 |
| Stock lost at least 15% | 7 | 5 | 10 |
| Mean excess above +15% including zeros, % of starting price | 0.356% | 0.025% | 0.328% |

The raw strong vs mild spread survives year and volatility stratification, but eight strong winners were in 2020. All twelve occupy only four quarters and ten companies. Early gains of this size occurred in 2/176 strong and 9/282 mild cases. Original-panel financials late had 4/97 and 6/156. The post-result date-matched comparison is more informative than counting rare wins alone. The target did not beat same-date controls on frequency, and the mean gross excess beyond the threshold differs by about 0.028% of spot before pricing. This is a payoff proxy, not investable P&L. Matching permits reuse, with no matching on business model, options price or initial reaction.

For the additional firms, the after-signal sector return relative to the average of displaced windows beat the mild equivalent by −0.51 points [−2.16,+0.87] late. Strong dates alone show +0.40 points, just +0.03 without 2020. For the four-bank strong dates the comparable timing premium was +2.65 [−0.27,+5.65] late, −0.96 early. Clustering, overlapping windows and the prior comparison including reaction day prevent causal inference.

## What paid for the original calls?

- A different implementation matched the 56 strong and 73 mild signals, 29 and 27 entries, the 12 selected positions and the previous cash result. The first audit included one extra mild AVGO record at index 1. Restoring A1's index 2 minimum changed no entry. Same analyst and source files, not independent review.
- Bank shares gained a simple average 7.14% over the nine bank holds. Same-date averages were 6.02% for the other three banks, 3.78% for XLF and 3.65% for SPY. These are unadjusted cache price changes. On eight dates with other eligible bank calls, 73 of 288 possible substitute combinations matched or beat the strategy. One date had no alternative and one had only one. Just 13 of 17 alternatives had qualifying exits. This is a small, conditional placebo, not a significance test.
- On the ten windows with same-name calls available 21 sessions earlier, the displaced aggregate lost while the original gained. Six matched later windows also lost in aggregate. The later bank subset had a small gain. The strongest spring 2025 event is in both comparisons. This shows timing sensitivity, without establishing how to identify those dates prospectively.
- Goldman rose 12.15% and 20.42% across its two winning windows. The strongest days were +13.10% and +4.27% respectively. Setting just that day's gross stock return to one in each window leaves both calls out of the money at planned liquidation. Actual gross intrinsic values then were 4.22 and 16.60 per share. This is a mechanical sensitivity only. Time value remains and the counterfactual cannot recover sale prices. See [release audit](RELEASE_AUDIT.md).
- Every selected firm had annual revenue growth. It cannot select winners in this set. A surprise relative to contemporaneous forecasts remains untested. The median change in same-expiry, recentered ATM pair mid/spot was −1.76 points for both strong (24 paired, 23 declines) and mild (23 paired, 23 declines). Subsequent absolute stock moves exceeded the entry ratio 17 and 14 times respectively. Both groups experienced similar premium compression. These are different strikes with less time remaining, not isolated IV or trade returns.
- Six of 12 selected exits failed filters. A uniform one-session retry strictly before expiry recovered one more exit (MS, May 2024), with no overlap. Three of 12 had trades at or after 15:45 on all three observations and passed the original exit gate. October 2024 GS exit bid and April 2025 GS entry ask were below that day's transaction low. Quotes can move outside the traded range. No synchronized tradeable depth or closing execution can be verified. Do not equate null receipts with true economic losses, especially on an in-the-money position. Settlement, early exercise, broker funding and FX remain unresolved.

## Reproduction and handover

Use [sector.py](sector.py) with a private input directory as sole argument. Use [the frozen sources](../three_mechanisms_01/PROTOCOL.md), names as first 150 ITOT symbols, the fixed [constituents](https://github.com/datasets/s-and-p-500-companies/blob/fdd500cd04c66d58f2174e506c41e79f08670ff7/data/constituents.csv) as constituents.csv and each available exact TICKER.csv for both panels. Filter the first 80,000 EPS data records to Financials (6,378 rows plus header in epsfin.csv). No replacement for missing names. Original dates end 29 August 2024. [local.py](local.py) takes cache root, prior events.csv and private starting balance. It inherits the prior one-slot fees, conversion, cash limit and quote conventions. Local checkout christiania-one-pipeline fb72f2e8 differed from PR 185 base 4ad990fa. Read historical files only. No project runtime or new paid data. Public output reproduced byte for byte from the committed script. Every tested event checked against direct price ratios and explicit leave-one-out returns. Local script SHA256 matched Git and reran. No independent fill or event verification. Do not use any of these observations again as untouched evidence. Stop here unless contemporaneous forecast vintages, reliable quote times and unused cases become available.
