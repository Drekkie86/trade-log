# Research log

Primary evidence: [November 2026 review and closing record](../reviews/HOSTILE_REVIEW_ENGINE_V1_2026-11-07.md). This index is not a new experiment or a re-run.

| ID | Hypothesis / scope | Disposition | Key evidence |
|---|---|---|---|
| R-001 | V1 forecast versus market smile, debit/credit selection | Retired | First full backtest: 640 picks, -$26,579; index debit spreads drove the loss. See commit `5b5ee56` message and review. |
| R-002 | V2 short premium using per-name trailing variance ratio | FAIL / retired | Quote-consistency-corrected run: 224 settled of 226 picks, -$13,817 total; OOS 127 picks, 70 expiry days, -$8,114. Calibration and cluster-bootstrap criteria failed. Closing record. |
| R-003 | Reprice the corrected V2 picks under more favorable costs | Diagnostic, not independent evidence | Zero commission and zero slippage did not make results positive; mid-fill/zero-commission OOS -$2,640. Closing record; `scripts/cost_diagnostic.py`. |
| R-004 | Earnings-event or fewer-leg variants | Not run | Mentioned as unexecuted in closing record. No edge inferred. |
| R-005 | [SPY screen 01](../research/spy_screen_01/RESULTS.md), H1–H6, 27 December 2026 | EXPLORATORY, no advancement | 686 sessions, 554 unconditional simulated fills. All six means negative outside March–April 2026. See [frozen protocol](../research/spy_screen_01/PROTOCOL.md). |
| H1-48 | [Shared cash recovery replay](../research/h1_universe_01/RESULTS.md) | Exploratory, fragile | 35 sequential positions. One winner exceeded total net. Random priority median below cash. |
| H1-48-S | [Selection attribution](../research/h1_universe_01/SELECTION_RESULTS.md) | Exploratory, inconclusive | Better entry qualification, no robust incremental return. |

2026-12-27 · [H1 recovery ratio](../research/h1_universe_01/RATIO_RESULTS.md) · EXPLORATORY FAIL. Both primary paths depleted below minimum ticket. No selection advantage established. D-001 stands.

2026-12-27 · [H1 survival diagnostic](../research/h1_universe_01/SURVIVAL_RESULTS.md) · EXPLORATORY FAIL. Fewer all-name trades despite larger historical payouts. Repeated AMD exposure. D-001 stands.

2026-12-27 · [Four screens](../research/h1_four_groups_01/RESULTS.md) · EXPLORATORY FAIL. Confirmed pullback fails matched and shared-account gates. D-001 stands.

2026-12-27 · [Day limit](../research/h1_day_limit_01/RESULTS.md) · EXPLORATORY FAIL. Larger path dependent on AMD. Three independent mechanism ideas documented only. D-001 stands.

2026-12-27 · [CS01](../research/customer_supplier_01/RESULTS.md) · Exploratory screen failed, 18 upgrades, insufficient for general inference. No options spend. D-001 stands.

2026-12-27 · [IP01](../research/index_pressure_01/RESULTS.md) · Scheduled removal screen failed economic and coverage gates. No class-wide rejection. D-001 stands.

All figures are historical modelled backtest results, not realized broker P&L. Quote-consistency, executable pricing, sample dependence, tail risk, costs, selection effects and settlement are mandatory review items.

2026-12-27 · [Three mechanisms 01](../research/three_mechanisms_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. Earnings jump frequency predictable across issuers but no improvement on implied benchmark. Call gains concentrated in banks, severe exit censoring. Neither continuation nor reversal proxy cleared uncertainty gates. Separate 2026 check inconclusive. D-001 stands.

2026-12-27 · [Financial continuation A3](../research/financial_continuation_02/RESULTS.md) · EXPLORATORY FAIL. In 42 additional financial firms the later stock contrast did not clear the frozen cost, interval or period checks. Same-date matched stocks produced 14 gains of at least 15% vs 12 in the target arm. Concentrated local simulation reproduced with incomplete exits. Park this variant. D-001 stands.

2026-12-27 · [U01 favourable resolution](../research/uncertainty_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. 158 dated onsets, 60 relief labels, 15 distinct additional fiscal enactments. The stressed Fed contrast passed the numerical stock screen but depended on the comparator and news window. One disputed exit flips the combined original call replay. Insufficient evidence to reject rare effects generally. Preserve the lead for independent validation only. D-001 stands.

2026-12-27 · [FA01 pre-meeting Fed forecast](../research/fed_anticipation_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. 4/16 alerts versus 10/40 other stressed meetings. Three correct 2008 forecasts had no qualifying maturity. The only large gain in eight simulated entries followed a false alert. Limited power. Park this predictor and preserve U01 separately. D-001 stands.

2026-12-27 · [XM01 underpriced moves in either direction](../research/underpriced_moves_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. 6/76 flagged versus 23/467 other extreme moves. The monthly paired call and put rule lost 19.96% across 23 entries. Both wins were IWM. The positive standalone IWM result reversed without its largest winner. Pre-outcome calendar correction and both screens retained. Same-implementer rerun passed, independent evidence absent. Park this rule. D-001 stands.

2026-12-28 · [WM01 large leveraged-fund changes](../research/whale_moves_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. 28/546 vs 91/1,527 weekly extreme moves. 8/129 vs 18/336 priced monthly extremes. Six purchases, all losses, both covered XM01 gains excluded. The conditional replay lost 31.33% vs 7.35% for the matched baseline. Park this futures proxy. No inference about signed option orders. [Free data inventory](../research/whale_moves_01/INVENTORY.md). D-001 stands.

2026-12-28 · [OF01 options activity](../research/options_activity_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. 11/183 joint versus 83/1,703 other price-scaled extremes. Across 98 feasible joint entries the lower net and relative bounds were negative. The joint account gained 39.57% but lost 99.19% under slippage. High call and put volume gained 171.81% but lost 9.00% without the February 2020 SPY winner shared by both rules. Keep this as a forecast lead only. Nominally positive individual relative results do not establish positive net expectancy. Anonymous volume cannot identify institutional buyers. No independent confirmation. D-001 stands.

2026-12-28 · [SC01 Signal C in individual stocks](../research/signal_c_stocks_01/RESULTS.md) · EXPLORATORY TRANSFER FAILED / NO ADVANCEMENT. 33/432 vs 251/2,467 price-scaled extremes. Across 102 feasible alerts the average net was negative, even at screened midpoints. The literal transfer lost 79.26% over 16 purchases. Both the relative-price and large-print groups lost money. Four of six affordable extremes were Intel. Daily counts cannot identify signed institutional demand. Preserve the mechanism for genuinely different evidence, no retuning or spending. D-001 stands.

2026-12-28 · [IF01 institutional activity](../research/institutional_filings_01/RESULTS.md) · EXPLORATORY / NO ADVANCEMENT. Lagged OCC firm shares and delayed SEC ownership failed the primary Signal C overlays. A secondary +8.61% path had two NFLX winners and became −13.29% on rerun without its best purchase. All 15 feasible daily intersections averaged −30.77 net. In 37,136 other stock-weeks the 5% move differential fell from +2.58 pp within week to +0.56 pp after volatility matching. No adequate free series for signed institutional opening orders plus repricing identified. [Prior hypothesis review including AC01 on separate PR #187](../research/institutional_filings_01/REVIEW.md). Preserve original failures, leave unobserved mechanism unresolved. D-001 stands.

2026-12-28 · [SO01 signed opening demand](../research/signed_opening_01/RESULTS.md) · EXPLORATORY / ONE SIGNED DATE. No trade under the original premium limit. Signed and gross opening rankings chose the same SPY put. Relaxing the entry ceiling yielded +132.88% in the largest of 152 price analogues. All 61 same-day SPY puts in the comparison gained. Other dates lack signed coverage. Only 5/46 original opening buys had a 5–15 minute match in the sampled tape, which is delivered T+1. No demonstration of early information or repeatable net advantage. D-001 stands.

2026-12-28 · [OV01 ordinary option volume](../research/ordinary_volume_01/RESULTS.md) · EXPLORATORY / PRIMARY BLOCKED. 152-week C1 timing lost 61.05%. Broader same-expiry top-fifth diagnostic lost 9.44% with six entries. Public SPY-only ranking on 116 dates lost 99.41%. The narrow uncapped profit depended on the known 2025 shock. No signed-order inference. Computer offline, original 48-name screen remains frozen and pending. D-001 stands.

2026-12-28 · [AS01 historical pitch selection](../research/asymmetric_cases_01/RESULTS.md) · NO ADVANCEMENT / INSUFFICIENT. 44 development ideas, 52 later candidates. 11 selected in six active years, two large gains versus eight among 33 complete peers. Annual average spread −6.16 to −7.90 pp. Delayed stock proxy only. Retrospective summaries, issue dates and missing listings limit inference. D-001 stands.

2026-12-29 · [DT01 SPXW 10:00 replication](../research/spxw_1000_01/RESULTS.md) · NO ADVANCEMENT. Confirmed unit correction matters on available derived panel through May 2024. Rolling published trio −1.04 bp on 681 complete dates versus +2.11 bp with 100× understated spread. Wider diagnostic −1.23 bp over 1,119 dates. No native listed quote validation or exact 2026 endpoint. Keep SHORT_DATED_REVIEW parked and D-001 in force.

## New experiment template (one per hypothesis)
- For judgement-based research, attach the [forecast record](EDGE_PLAN.md#forecast-record-for-each-case) and separate evidence for skill, pricing and commercial capture. Log prior forecasts and updates without overwriting them.
- [ARCTIC](MISSION.md#arctic-review) assessment and classification as risk premium, inefficiency or both
- Separate predictions and rejection criteria for the statistical effect, option pricing and executable net return
- [Commercial assessment](MISSION.md#how-we-judge-commercial-value) including net cash range, capital, fill frequency, drawdowns, fixed costs, break-even and opportunity cost. Agree on minimum reward and risk limits before testing
- Conditions for decay or withdrawal and an independent reviewer’s confirmation plan using unused evidence
- ID, date, author, theory and falsifiable prediction
- Prior art and previous failed variants; trial-family ID and multiplicity budget
- Data source/version/hash, permissions, time range, as-of semantics, exclusions
- Universe, instrument/expiry/strike rules, benchmark and non-overlapping splits
- Cost/fee/slippage/FX and executable fill assumptions; contract multiplier, assignment/settlement treatment
- Primary estimand, dependence treatment, uncertainty, sample sufficiency, predeclared rejection/promotion thresholds
- Exact code commit, run command, seed/settings, output paths and reproducibility notes
- Observed results, limitations, independent verdict and decision
- Status: IDEA / PREREGISTERED / EXPLORATORY / CONFIRMATORY PASS or FAIL / INCONCLUSIVE / RETIRED

No holdout may be called untouched after it influences a model, parameter or trading rule. Do not replace failures by redefining the gate.
