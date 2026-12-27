# XM01 | Did the market underprice moves in either direction?

27 December 2026 · exploratory historical replay · **NO TRADE** · D-001 stands

**The frozen rule lost 19.96% cumulatively.** Both winning trades captured extreme moves, in opposite directions. The first 14 trades lost money. The signal overestimated the frequency and size of large payouts. Fees made an already negative result worse. Preserve the IWM observation as a question for independent work. The sample cannot settle the broader question of whether some extreme moves are underpriced.

## What was known before outcomes

The [protocol](PROTOCOL.md) was committed at d7a56cf6e484bfd1aa20d187f8c77fb172119406. We used the project's [Sinclair and Mack, Thorp and Mai readings](../../project/EDGE_PLAN.md) to compare a forecast with the cost of a specific payoff and [Natenberg](../../project/NATENBERG.md) to account for both wings, timing and liquidation. The exact monthly rule is our hypothesis. A trailing estimate could overstate future volatility just as easily as the market could underestimate it.

* Once per monthly expiration, give equal probability to either sign of each of the prior 1,260 volatility-scaled, overlapping ten-session moves. No direction forecast. Actual positions may have directional exposure.
* Price one out-of-the-money put and one out-of-the-money call. Rank by modeled payout relative to both offers and modeled expenses. Require a ratio of at least 1.20 at the signal close. Keep the chosen contracts and the premium cap at next-close entry. The ratio is not refitted or rechecked with hindsight.
* The [first screen](screen.csv) at 7f804a9 omitted December snapshots for some January expiries. Documented the [calendar correction](CALENDAR_FIX.md) at a8ddc32 before attaching outcomes. Only 22 January rows changed. Replaced the input lookup, kept all economic rules and committed the [final screen](sealed.csv) at 2da86212431a8135c23a6bb92f784efc6188f548 before calculating P&L. Preserve both versions.
* [Audit](audit.csv) contains one row per valid forecast. The signal cap, next-session status, ranking and forecast flag are separate. A row marked ready is not necessarily a purchase. Calendar coverage and hypothesis design are exploratory because previous research exposed parts of this history.

## Prediction and price

[Dubach archive mirror](https://github.com/anahatsingh-ui/options-dataset-hist/tree/37f6c456fe1a4775c875673fb8ef907d5cd2fd66), 51 annual files. SPY and IWM 2008–2025, QQQ 2011–2025. Daily Yahoo ETF closes and ECB reference rates. Dated snapshots only. No guarantee of original as-published spot data or simultaneous historical fills.

612 fund-months, of which 543 in 195 different months were scorable (186 SPY, 167 QQQ, 190 IWM). Three lacked snapshots and 66 failed market, spread or volume checks. An extreme is an absolute fund move between entry and planned exit of at least twice the signal-date at-the-money straddle midpoint.

| All scorable forecasts | Fund-months | Distinct months | Mean forecast extreme rate | Observed | Up / down |
|---|---:|---:|---:|---:|---:|
| Flagged | 76 | 37 | 19.4% | 6 / 76 (7.9%) | 3 / 3 |
| Others | 467 | 178 | 6.2% | 23 / 467 (4.9%) | 6 / 17 |

The difference of roughly 3 percentage points had a 95% year-block bootstrap interval of −5.2 to +9.2 points. Months overlap across rows. The model produced large apparent discounts far more often than observed outcomes justified. The design measures end-to-end changes and misses moves that reverse before exit.

388 forecasts passed the signal premium cap in 178 months. Of the 76 flags, 43 passed that cap. Without ranking, 33 passed both dates and entry checks across just 24 months. Three were profitable, all IWM. A separate 37 flagged pairs exceeded the cap at either date but passed the other entry checks. Six won, mean net was negative, and two in-the-money exit legs failed checks. Six more flags failed entry-spread rules. These observations cannot be combined into an account.

## One monthly selection

29 top signals, four too expensive at entry, two excessive spreads, 23 funded in 11 years and no capital skips. Both purchases at the next closing asks, sales at the bids one session before the last trading session. The [protocol](PROTOCOL.md) details conversion and commission assumptions. No positions overlapped. Of 46 exit legs, 21 had zero bid across 17 pairs. Eleven pairs had zero net receipts. No invalid or missing primary exit. The three missing December 2025 exits affected unflagged, over-budget pairs only.

| Separate accounts on the same history | Purchases | Winners | Cumulative change | Closed-balance drawdown |
|---|---:|---:|---:|---:|
| Primary, highest affordable flagged ratio | 23 | 2 | −19.96% | 66.77% |
| Only SPY | 9 | 0 | −48.30% | 48.30% |
| Only QQQ | 7 | 0 | −23.54% | 23.54% |
| Only IWM | 17 | 3 | +22.92% | 26.10% |
| Highest affordable ratio, no threshold | 48 | 5 | −99.59% | 99.59% |
| Tightest relative spread, no forecast | 45 | 5 | −98.40% | 98.40% |

No-trade cash earned zero. The two frequent controls hit capital constraints 109 and 110 times, respectively. Both provisional results include three failed exit legs, two in the money, marked at zero. Using their recorded bids adds about 21 percentage points on the same funded trades and would change future buying capacity. Avoid treating those depleted paths as reliable evidence for the filter.

The primary per-trade net mean was −0.87% of initial simulated capital, 95% interval −5.45% to +6.14%. Unflagged feasible top-ranked pairs lost 1.30% per trade on average (134 trials, ignoring depletion, four failed in-the-money exits). The incremental +0.43 percentage points has an interval of −4.39 to +7.39 points. Year blocks retain correlated outcomes. Of 10,000 random 23-trade subsets of the 157 feasible monthly choices, 38.6% matched or beat the rule before cash constraints. This is a descriptive benchmark with unequal timing and cost, not a significance test.

## Why the rule failed

* Only 2 of 23 funded trades were extreme, against 17.4% forecast on average. Actual mean intrinsic at expiry was about 35% of the projected ten-session payout and 71% of mean entry premium. The forecast starts at the signal, the purchase occurs later and the primary sale is before expiry. This comparison diagnoses magnitude on a nearby clock. It does not isolate a volatility forecast from changes during the delay.
* After bid-ask spreads, before commissions and FX markups, the primary lost 11.36% of starting capital. With the extra slippage stress it lost 26.63%. At expiry intrinsic it lost 40.78% with no exercise feasibility implied. The invalid-exit sensitivity was unchanged. Omitting the best trade produced a 77.61% loss. Early and late results were negative (5 entries through 2016, 18 thereafter).
* IWM fell 13.17% in the June 2022 trade and rose 10.60% in the December 2023 trade. The standalone IWM comparator also captured a January 2019 rise of 10.27%. The primary selected SPY that month and its entry price broke the cap. No substitution was allowed.
* [Post-result checks](CHALLENGE.md) on the prespecified IWM comparator found gains under added slippage (+17.66%) and at expiry (+20.79%). Omitting December 2023 left −34.73%, omitting the best year left −29.46%, and the early period lost money. Its mean per trade had a 95% interval of −5.26% to +9.90% of initial capital. In 10,000 equal-count random selections of 17 of 151 feasible IWM dates, 14.39% matched or beat the result ignoring depletion. Multiple views of shared events cannot serve as replication.

## Reproduction and decision

Implementation at 3a30b6f17da242436804beb6df8a804f7a3a7c03. Use a new private directory outside the checkout. Supply the original simulated starting balance privately. No raw chains, balances or trade ledgers in Git. Python 3.13.15, NumPy 2.5.3, pandas 2.3.3, PyArrow 25.0.1 and requests. Run from this directory. The old forecast.py exists for audit only.

```bash
python download.py "$PRIVATE_DIR"
python forecast_corrected.py "$PRIVATE_DIR"
python replay.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
python statistics.py "$PRIVATE_DIR"
python verify.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
```

Compare [input hashes](inputs.sha256) before replay. A new spot or FX download may have changed. The replay checks the full forecast digest. Annual files were checked against their Git blob identifiers. A second run from the same cached snapshots reproduced the full forecasts, observations, public audit and private cash ledger byte for byte. Sealed screen SHA256 98ef18d3cd6cae47bbd9c78a88517be9f720da7a0dec9289cf2f6123bf43d6ac and audit b3d228ffae6bdcbda3443d45542210394926df3ae9c8c95e5f29effbdbc0c3d1. Random seed 185 and 10,000 draws per check. Separate calculations rechecked all 543 pricing signals, dates, source quotes, cash arithmetic with decimal conversion for ready trades, and the contributing winners. Same implementer. No independent signoff, verified live fills, untouched sample, tax, exercise funding, fixed service charges or cash yield.

**Proposed decision.** Park XM01. The primary missed the 30-entry minimum. Its lower uncertainty bound, both subperiods, stressed result, result without the best trade and return over cash were all negative. Negative evidence for this rule does not eliminate direction-free tail mispricing. Only consider the IWM lead with an independent reviewer, an economic reason for a small-cap effect and unused evidence with tradable quotes. No retuning on this panel. G0 / D-001 unchanged.

Governance read from #185 at 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f and the cumulative research parent #200 at f6fdc277b586e61f680703aee768c32b53fa4084. The recorded christiania-one-pipeline baseline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f differs from the observed local checkout fb72f2e8758db41211f21c48f1428e9e5a56f1bc. The standalone scripts run outside that checkout with no imports from the engine. No baseline change, live activity or purchase.