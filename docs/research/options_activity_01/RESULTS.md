# OF01 | Does unusual option activity identify underpriced extremes?

28 December 2026 · EXPLORATORY · NO ADVANCEMENT · NO TRADE

**The three-of-four rule failed the prespecified standard.** Its feasible pairs earned a small positive sample average with wide uncertainty. Both that rule and the strongest individual screen depended on the same SPY position in February 2020. Preserve simultaneous put and call activity as a lead about the size of moves. No rule here establishes positive net expectancy.

[Protocol at freeze](https://github.com/Drekkie86/trade-log/blob/dd7bf036faa5c07ab09080c3b2c736a3fc85b2ca/docs/research/options_activity_01/PROTOCOL.md) · [Classification seal before forward outcomes](https://github.com/Drekkie86/trade-log/blob/74dbb649984f3d479a6b7aa1f2e475141fff57d8/docs/research/options_activity_01/SEALED.sha256) · [Data inventory](inventory.csv) · [Book applications](../../project/EDGE_PLAN.md) · [Pricing](../../project/NATENBERG.md)

## What the archive can answer

[51 yearly files](https://github.com/anahatsingh-ui/options-dataset-hist/tree/37f6c456fe1a4775c875673fb8ef907d5cd2fd66) contain 53,407,120 daily contract records for SPY and IWM from 2008 and QQQ from 2011 through 2025. Daily aggregates cannot identify institutions, their side, opening orders or a paired transaction. [OCC education](https://www.optionseducation.org/news/open-interest-why-it-matters) explains the distinction between volume and outstanding contracts. The analysis uses lagged matched open interest. Informed demand, reactive hedging and rolls are possible explanations.

Of 2,660 ETF and Friday combinations, 458 had no target chain and 254 failed quote, distance or activity checks. 1,948 had eligible quotes, 62 lacked one or more ranks. Missing ranks overlap (37 volume, 51 open interest, 49 IV and 49 price scale). 1,886 complete rows on 702 signal dates remained from 2 June 2010 to 10 December 2025, including 678 SPY, 598 QQQ and 610 IWM. The warm-up and liquidity requirements matter. Early crisis data are sparse. No untouched holdout.

Following Sinclair and Mack, compare the market outcome with an outside rate and report the losses and omissions. Following the project's reading of Thorp, Mai and Natenberg, separate the magnitude forecast, the cost of buying time on both sides and the achievable account path. Every pair used one OTM call and one OTM put. Trades start at next-session closing asks, end at screened bids one session before the last session and include the protocol's commissions and FX. Signals are anonymous. No changes to the earlier XM01 price screen in the monthly comparison.

## Size and price

The price-scaled event is an absolute change of at least twice the signal ATM straddle midpoint over the holding window. This is a fixed hurdle, distinct from a break-even calculation. Whole entry-year resampling, 10,000 draws, seed 185. Intervals for J are 95% and for A–D are 98.75% per comparison within the four-test family. No undefined draws. These exploratory limits do not account for the whole project search.

| Screen | Price-scaled events, alert | Other | Difference, percentage points [limits] | Absolute moves ≥5%, alert / other |
|---|---:|---:|---:|---:|
| A · high total volume | 26/536 | 68/1,350 | −0.19 [−3.10, 1.98] | 77/536 vs 168/1,350 |
| B · high positive OI growth | 23/498 | 71/1,388 | −0.50 [−3.55, 3.17] | 78/498 vs 167/1,388 |
| C · high volume on each side | 18/277 | 76/1,609 | +1.78 [−2.29, 5.25] | 45/277 vs 200/1,609 |
| D · volume high versus IV | 19/338 | 75/1,548 | +0.78 [−2.33, 4.76] | 26/338 vs 219/1,548 |
| **J · at least three** | **11/183** | **83/1,703** | **+1.14 [−2.62, 4.11]** | **22/183 vs 223/1,703** |

Of 1,150 feasible at entry, 1,072 also passed the signal cap, on 555 Fridays across 16 entry years. They may overlap or use the same shock. The following table compares all feasible pairs, before choosing a single ETF, checking funding or excluding overlap. Prices are net EUR per hypothetical one-lot pair. Other means the same pool without that particular alert.

| Rule | Alert pairs / dates | Mean [limits] | Other mean | Difference [limits] | Through 2016 / from 2017 | SPY / QQQ / IWM |
|---|---:|---:|---:|---:|---:|---:|
| A | 299 / 231 | −17.48 [−40.50, 17.10] | −29.78 | +12.30 [0.14, 28.61] | −23.32 / −12.87 | +2.89 / −24.74 / −25.43 |
| B | 267 / 210 | −25.03 [−55.68, 34.19] | −26.79 | +1.76 [−23.34, 43.05] | −38.99 / −14.47 | −26.59 / −7.68 / −34.08 |
| C | 146 / 122 | +3.86 [−36.75, 73.99] | −31.11 | +34.97 [4.04, 87.09] | −12.71 / +15.42 | +40.87 / −16.16 / −10.22 |
| D | 209 / 160 | −3.32 [−42.75, 108.57] | −31.93 | +28.61 [−4.99, 130.65] | −31.43 / +17.53 | +8.73 / +8.48 / −15.62 |
| **J** | **98 / 86** | **+1.29 [−44.73, 79.50]** | **−29.13** | **+30.42 [−9.48, 95.34]** | **−32.59 / +17.72** | **+59.76 / −31.93 / −16.64** |

A and C had positive relative lower bounds. Neither had a positive absolute lower bound. Overall mean −26.35. Replacing the suspect vendor IV rank in D with the quoted price scale gave 20/344 versus 74/1,542 extremes and −3.02 net on 212 pairs. That substitution still produced a negative average. 153 of the 183 joint alerts also met C. The votes overlap mechanically.

## One funded account per alternative

Weekly selection fixed one ETF by relative spread before applying the signal. No refill, fractional contracts or fallback. Results below are cumulative percentage changes from the private starting balance. Drawdown uses closed equity only. Stress pays two additional US cents per share on each leg each way and reruns funding. Omit removes the largest positive purchase and reruns the path.

| Screen | Selected | Buys / wins | Active years | Return | Max drawdown | Stress | Omit | Monthly buys / wins | Monthly return |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| No activity screen | 611 | 50 / 6 | 5 | −98.73% | 98.73% | −99.18% | −99.96% | 21 / 2 | −11.33% |
| A | 166 | 47 / 7 | 8 | −98.16% | 98.16% | −99.48% | −99.02% | 7 / 1 | +25.52% |
| B | 157 | 36 / 4 | 7 | −97.07% | 97.07% | −97.86% | −97.07% | 8 / 0 | −39.31% |
| C | 85 | 61 / 17 | 15 | +171.81% | 41.46% | +153.92% | −9.00% | 2 / 1 | +52.39% |
| D | 119 | 43 / 3 | 9 | −98.84% | 98.84% | −99.20% | −99.69% | 2 / 1 | +52.39% |
| **J** | **62** | **46 / 5** | **15** | **+39.57%** | **87.21%** | **−99.19%** | **−98.91%** | **2 / 1** | **+52.39%** |
| Price-scale check on D | 120 | 44 / 3 | 8 | −99.17% | 99.17% | −98.26% | −98.39% | 2 / 1 | +52.39% |

Cash returned zero by assumption. In J, nine alerts overlapped, four exceeded the entry cap and three failed spreads. C lost 13 to overlap, five to cap and six to entry quotes. Out of 79 positive outcomes among 533 feasible preselected weekly picks, J missed 74 and C missed 62. In the equal-count diagnostic, 147 of 10,000 random samples of 55 of 533 equalled or beat J before overlap and capital limits. This draw ignores clustering, matching and path dependence and cannot substitute for the year analysis.

The same 13–27 February 2020 SPY put and call accounted for more than all net gains under C and J. It met A, C and D. The underlying fell 11.73%. Both entry asks and the exit put bid had displayed size in the annual file. The call had a zero bid. Daily snapshots cannot prove executable simultaneous fills. Under stress J could no longer pay for that trade. C retained enough. The useful question is how often comparably large payoffs recur at feasible prices.

The monthly overlay retains 26 of 29 original top flags with all inputs. It reuses 21 purchases. The original, wider XM01 result remains −19.96% on 23. C, D and J lead to the same two IWM trades in April and December 2023. Removing December turns each negative. They supply one shared win.

**Exit uncertainty.** In 1,072 pairs, 1,141 legs had explicit zero bids and 43 more failed verification, with 14 in-the-money legs uncredited. Missing records include targets 30 August 2019 and 26 December 2025. Crediting available unscreened positive bids changes overall mean to −20.04, C to +16.18 and J to +4.64. One funded J leg failed verification and was out of the money. C had none. Neither cash case changes with those alternative marks. D's cash loss becomes 96.25%. No tax, forced exercise, interest, fixed overhead, live liquidity test or broker confirmations.

## Challenge after seeing results

[Separately documented diagnostics](CHALLENGE.md), without promotion rights. Among feasible pairs C tagged 12/146 price-scaled extremes versus 41/926. Removing all 2020, 11/140 versus 37/888 remained, yet C averaged **−13.50**. J had 6/98 versus 47/974, or 5/95 versus 43/933 outside 2020 and averaged −25.18 outside 2020. Removing only each best pair reduces the C and J means to −14.82 and −26.66 respectively. Merging overlapping alert windows left 69 C periods with ten containing extremes, and 55 J periods with six. Episodes can remain dependent.

| Matched ETF comparison, equal weight by week | C | J |
|---|---:|---:|
| Price-scaled uplift in percentage points | +2.83 [−0.34, 5.59] on 159 weeks | +1.17 [−2.36, 4.62] on 128 |
| Feasible net difference per pair | +23.61 [−3.63, 81.61] on 79 | +30.66 [−1.20, 103.29] on 57 |
| Same net difference excluding the SPY winning week | +7.74 [−8.11, 31.97] on 78 | +8.69 [−4.87, 32.24] on 56 |

In the last row flagged means themselves were −24.76 and −32.53. Descriptive 95% year intervals. A better warning of movement could still lose money on the selected contracts.

## Reproduction and handover

Governance #185 at 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f. Parent #202 at 91fe003fa7054657e796824bddb94923c177c484. Recorded christiania-one-pipeline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f differs from observed local fb72f2e8758db41211f21c48f1428e9e5a56f1bc. The test scripts are standalone and import no engine. Analysis code through b507fa7328b2a7e44a2b7f72bfe668fbf02736e3. Python 3.13.15, pandas 2.3.3, NumPy 2.5.3, PyArrow 25.0.1 and requests. First prepare the pinned private [XM01 snapshots and derived files](../underpriced_moves_01/RESULTS.md), including metadata JSON, charts, FX, sealed and opportunities. Current downloads may differ. Use a private directory with no unrelated data. Then run from this directory.

```bash
for stage in inventory reduce signal link effect cash verify challenge
do
  python "christiania_of01_${stage}.py" "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR" || exit 1
done
```

All annual sources checked against pinned Git blobs and SHA256. Signal, outcome and cash ledger digests reproduced from the cached extracts on a second pass. Outcome SHA256 7c11b9d87e97e273b1fa703f4b3cdcbaec4eb565b6176efc85b15d1e63233104. Classification and outcome audit SHA256 d4ccc197192fac00c9bde337c2103e5220327892a50bca0011cf6597b76a0aab. The checks reconciled 612 earlier monthly eligibility decisions, 516 common monthly outcomes, prior-only ranks, timing, all 1,072 pairs' raw entry asks and credited exit bids, funding, drawdowns and stress across 14 account paths. Same implementer. No independent signoff. No raw chains or account balances committed.

**Decision proposed.** Park J, A, B and D as trading rules. Retain C as a candidate forecast of large absolute moves. An independent reviewer should reproduce lag and fill assumptions, then test unchanged C against predeclared same-date controls on unused periods or instruments. Require positive lower net and relative bounds, repeatable tail payoffs and a viable cash path before reconsideration. No tuning on this panel. G0 / D-001 and the V1/V2 stop stand.