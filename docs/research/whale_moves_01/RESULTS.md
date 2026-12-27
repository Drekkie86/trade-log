# WM01 | Large changes in leveraged-fund positions missed both winners

28 December 2026 · exploratory historical replay · **NO TRADE** · no advancement

The positioning filter lost **31.33%** cumulatively. Keeping the original rule on the same eligible dates lost **7.35%**. The filter reduced the maximum closed drawdown by trading less, but missed both profitable purchases. Neither the broad weekly evidence nor the priced comparison showed a reliable improvement. This result is specific to the delayed, unsigned change in net index-futures exposure. No conclusion about real-time option purchases by named institutions.

## What was measured

[Protocol](PROTOCOL.md) 74a5f85f00cca653457cb6c73564a2f8d4eb0869 was committed before joint measurement. [Digests](SEALED.sha256) 5b2e35e3a6c8ae7d248d67b351ed267f7f495bc6 locked the weekly and [monthly flags](monthly.csv) before linking them to outcomes. The original [XM01](../underpriced_moves_01/RESULTS.md) results were already known. No untouched holdout. See [inventory](INVENTORY.md) for what the free data measure and what they omit.

The filter uses the absolute weekly change in the leveraged funds category's long minus short index futures, scaled by the prior week's open interest. A change at or above the prior 75th percentile triggers an alert. Reports used on covered top flagged decision dates were seven or eight days old. No directional forecasts or substitutions. In monthly.csv hot = −1 means unavailable, 0 ordinary, 1 alert. Report dates are observation dates. The frozen lag and interruption exclusions determine eligibility.

## 1. Did large position changes precede larger moves?

| Test | Alert | No alert | Difference, percentage points | Year-block 95% interval |
|---|---:|---:|---:|---:|
| Weekly, regardless of option availability | 28 / 546 (5.13%) | 91 / 1,527 (5.96%) | −0.83 | −2.45 to +0.74 |
| Monthly, move ≥ twice the ATM straddle price | 8 / 129 (6.20%) | 18 / 336 (5.36%) | +0.84 | −4.45 to +5.51 |
| Monthly with the original 1.20 forecast hurdle before the cap | 2 / 20 (10.00%) | 2 / 45 (4.44%) | +5.56 | −8.33 to +12.21 |

The weekly outcome was an absolute ten-session price move of at least two historical volatility units. 2,073 observations shared 702 Wednesdays. The monthly price threshold used twice the ATM straddle midpoint measured before entry. Of 543 original price comparisons, 465 had coverage spanning 163 months, 13 predated reports, 36 lacked warmup and 29 fell in excluded periods. The monthly contrast was negative before 2019 and positive later. In 76 months with both alert and ordinary funds, the average within-month rate was 4.61% vs 7.24% with months equally weighted. None of these are independent replications.

| ETF | Weekly alert / ordinary | Monthly priced alert / ordinary | Mean net per affordable pair, alert / ordinary, as % of initial capital |
|---|---|---|---|
| SPY | 7/182 vs 32/520 | 2/39 vs 5/121 | −4.24% vs −2.82% |
| QQQ | 9/184 vs 29/518 | 2/47 vs 3/107 | −1.99% vs −1.69% |
| IWM | 12/180 vs 30/489 | 4/43 vs 10/108 | −1.28% vs −0.27% |

## 2. Were those moves affordable?

Both extreme observations passing the original forecast and the positioning filter were in June 2022, SPY and QQQ. Both exceeded the premium ceiling on the signal date and at entry. One QQQ exit also failed a quote check. In that same episode the affordable IWM pair would have won but was unflagged by the positioning filter.

Ignoring rank and funding, 72 affordable pairs with alerts and 210 without met both entry screens. Only 2/72 and 12/210 met the priced extreme threshold. The net averages were −2.21% and −1.47% of initial capital per pair. Three alert exit legs and six ordinary exits were impaired, including one and five in the money respectively. Using available bids instead of provisional zeros leaves the averages negative at −2.11% and −0.93%. These diagnostics cannot be added into one account.

## 3. Could a single account keep the gains?

| Separate simulations | Entries | Wins | Return | Maximum closed drawdown |
|---|---:|---:|---:|---:|
| Original XM01 full history | 23 | 2 | −19.96% | 66.77% |
| XM01 on covered dates | 20 | 2 | −7.35% | 54.16% |
| Same plus alert, primary | 6 | 0 | −31.33% | 31.33% |
| IWM only on covered dates | 13 | 2 | +23.81% | 23.00% |
| IWM only plus alert | 4 | 0 | −23.96% | 23.96% |
| Cash | 0 | 0 | 0% | 0% |

Of 29 original planned decisions, 24 had eligible reports, eight had alerts, one failed the spread test and one breached the cap. No primary capital skips. No impaired primary exit. Seven of twelve legs had zero bids. Four pairs returned no cash. Additional slippage left the primary down 33.01%. No positive gain to remove. Losses occurred on both sides of the 2019 split. The filter excluded 12 losses along with the IWM winners of June 2022 and December 2023. The covered baseline excludes three actual purchases from the original history, all losses. IWM's January 2019 standalone win fell during a reporting interruption.

The primary incremental contribution per covered affordable top flagged opportunity was **−1.20% of initial capital**, paired 95% interval −8.81% to +4.43%. Retained net averaged −5.22% per purchase, interval −6.95% to −3.77% conditional on observed years with retained trades. One of 10,000 draws had no retained trade and was excluded from that interval. Six observations, all losses, cannot establish the frequency of rare unobserved gains. In 10,000 equal-count selections ignoring depletion, 75.95% did at least as well. A simple descriptive check after seeing results gives a 47.9% probability of missing both winners when selecting six uniformly from these 20. No conclusion that the opposite signal works.

Without the forecast threshold, 35 alert purchases were feasible before funding constraints. The filtered path funded 31 and skipped four for insufficient funds. It lost 96.78% vs 97.69% for the comparable unfiltered path, which funded 42 and skipped 89 for capital. Two filtered and three unfiltered exit legs were impaired. Substituting available bids and replaying capital gives −59.61% vs −96.99%. Both are unreliable, loss-making sensitivities. The primary comparison is unaffected.

## Audit and reproduction

Code revision 138fe66d8316f30f741c5985936ae0888d7bce98. Same Python environment as XM01. Use a private directory outside the checkout with the exact [XM01 inputs](../underpriced_moves_01/inputs.sha256), sealed decisions and opportunities generated per its instructions. Run from this directory. Do not mix in other account runs.

```bash
python inventory.py "$PRIVATE_DIR"
python signal.py "$PRIVATE_DIR"
(cd "$PRIVATE_DIR" && sha256sum -c "$PATH_TO_WM01/SEALED.sha256")
python effect.py "$PRIVATE_DIR"
python cash.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
python checks.py "$PRIVATE_DIR"
```

Set PATH_TO_WM01 to this folder's absolute path. Stop if checksums or archive comparisons differ. The TFF annual archive and ETF histories may change. Public files include the decision flags only. The private returns ledger, controls and dollar or euro amounts are separate. Resampled observed entry years as blocks across funds, 10,000 draws seed 185. Adjacent-year dependence, overlapping horizons, few clusters, and first-release revisions remain limitations.

* Reran XM01's verify.py against original chains and conversions. Rechecked 543 pricing signals and ready trade arithmetic. Closing quotes do not establish synchronized fills. No broker confirmation, exercise funding, fixed costs, interest or taxes.
* Recreated 2,583 covered weekly and monthly flags with separate arithmetic. Compared open interest and leveraged long and short counts with archived CFTC weekly reports for each covered top flagged date and its previous week, 48/48 matches. No full vintage audit of all 104-week lookbacks.
* Repeated signal, effect and account scripts and obtained the same ledger and weekly outcome hashes. Reconciled primary and control cash balances from debits and receipts separately. No independent reviewer or fresh validation.
* Governance #185 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f records christiania-one-pipeline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f. The local checkout remained fb72f2e8758db41211f21c48f1428e9e5a56f1bc. The cumulative record through #201 takes precedence for earlier research results. No project engine code executed or changed.

**Proposed decision.** Park this filter. It failed the net return, stability, comparative and sample criteria. The unrelated question of signed opening options demand needs separately dated evidence. Do not tune on these winners or purchase a feed on this basis. D-001 and G0 stand.