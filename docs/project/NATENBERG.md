# Natenberg and the price of being right

27 December 2026 · G0 research note for the [edge plan](EDGE_PLAN.md). D-001 stands. NO TRADE. No purchase, protocol activation or strategy revival.

Sheldon Natenberg, Option Volatility & Pricing, second edition (1994). Printed references below. Reviewed the 475-image scan using OCR across the prefaces, 18 chapters, appendices A–F and index. Printed page 299 repeats in the scan. Some numerical tables, diagrams and formulas are poorly recognised. Figure 18-4 was checked against the image. Verify numerical conventions independently before implementation. The applications below are Christiania proposals. Historical floor and futures examples do not establish today's broker terms or attainable returns.

## What survives the commercial test

Start with the difficult judgement. Suppose two firms fall equally after a regulatory settlement. One can fund a fixed obligation from unrestricted cash. The other may need an equity issue or face continuing restrictions. Can we tell them apart with public information before the price adjusts? And by what date will other investors have reason to change their minds?

A forecast that the first firm survives is incomplete. Estimate the joint chances of recovery, further damage and delay, including the case where the firm recovers after the option expires. A slow recovery can reward a shareholder and wipe out a call buyer. If the stock already rebounded before the first feasible entry, record that too.

1. **Forecast before contract selection.** At a fixed public cutoff record payment timing, committed liquidity, binding conditions and the next dated disclosure. Define a reference class including failures. Compare with a baseline using selloff size, sector and market conditions. Record why a competing specialist could disagree.
2. **Value the same forecast several ways.** Compare cash, feasible share exposure, a long call and a capped debit spread on the same scenarios and budget. Keep a two-sided straddle only for a separate magnitude forecast. Fix the expiry selection rule before looking at returns. Include the first maturity covering the decision date and a later one as a delay check. Never pick the historical winner.
3. **Use cash proceeds.** For an expiry payoff value each strike at settlement with contract terms and funding checked. For early exit use conditional liquidation proceeds across spot, time and post-event implied volatility by strike. Deduct entry debit, fees, FX and other costs once. Model marks are sensitivities. Evidence requires subsequent feasible fills, synchronised asks on purchases and bids on sales, quote size, latency and rules for missing exits, halts and forced liquidation.
4. **Separate skill from leverage.** Compare forecasts with the simple baseline on identical events. Compare net account outcomes with cash and matched alternatives. Show missed trades, worst drawdown, clustered losses, upside surrendered by the spread and contribution of the largest issuer and week. A cheap call with high percentage upside can still have negative expected cash value.
5. **Stop early.** Without a dated mechanism, enough independent events, trustworthy quotes and affordable whole contracts, do not advance the option implementation. If circumstances justify a test, preregister it and reserve independent confirmation. G0 inventories coverage only.

## Why keep the jump question but drop the maturity target?

In chapter 18 (396, 398–399) a jump can bypass every intermediate hedge. Natenberg considers buying near-expiry at-the-money straddles selectively when the risk of such jumps is underpriced. Figure 18-4 assumes futures jump from 100 to 105 with unchanged 20% implied volatility. The one-day pair moves from 0.84 to 5.00 (+495.2%), the nine-month pair from 13.18 to 14.04 (+6.5%). These are model values conditional on the jump. The book supplies no Christiania signal for predicting it.

Our deliberately simplified stress test gives the pair only two possible receipts, 5 or zero. Expected gain per unit is 5p − 0.84 − costs. Break-even before costs is 16.8%. At 15% the mean loss is 0.09 and at 20% the mean gain is 0.16. An extra 0.16 in friction erases the latter. Neither probability is estimated. A real straddle has a continuum of outcomes. One such winner nets 4.16 before costs, less than five full losses of 0.84 each.

The market can already charge for the jump through the term structure and skew. A model missing jumps is not evidence that the actual seller missed them. Earnings can lift implied volatility before the release and depress it afterwards. A large realised move can disappoint a buyer. See the [external evidence and cost correction](SHORT_DATED_REVIEW.md). Drop 0–7 DTE as a standalone search. No alternative fixed maturity target.

## Chapter-by-chapter checks

| Chapter and printed pages | Implication for Christiania |
|---|---|
| 1 · 1–12 | Separate rights, obligations and actual cash flows. Check exercise instructions, deliverable and funding before counting an affordable premium. |
| 2 · 13–34 | Rebuild terminal payoffs at zero, at every strike and beyond the last strike. Verify slope and signs. Reassess an open position at its current exit value. |
| 3 · 35–49 | A correct direction can arrive too late. Keep the physical forecast separate from a theoretical replication price. Align dividends, carry and trading clocks. |
| 4 · 51–79 | Distinguish forecast, historical, future realised and implied volatility. Standard deviation is not the expected absolute move. Stale underlying prices distort apparent bargains (73–74). |
| 5 · 81–94 | The worked hedge uses volatility calculated from the subsequent path and frictionless adjustments (85–88). Do not count this as an attainable forecast or assume free rebalancing. |
| 6 · 95–126 | Delta measures local sensitivity. Neither delta nor elasticity gives the chance of a profitable exit. Specify which exposure earns compensation. |
| 7 · 127–135 | Identify what a hedge removes and what it leaves. Test ability to survive the path to the predicted outcome. |
| 8 · 137–172 | Repeated limited losses accumulate. Wider strangles need larger moves. Compare calendar legs around announcements and verify executable package prices. |
| 9 · 173–198 | Even favourable odds may require unaffordable size. Fully reprice shocks and test exit depth before ranking by risk per unit of theoretical advantage. |
| 10 · 199–211 | For a recovery thesis compare the premium saved by selling a higher strike with the value surrendered in exceptional recoveries. |
| 11 · 213–240 | Use parity, vertical bounds and synthetic equivalents to flag suspect quotes. Investigate stale legs, carry and pin risk before accepting any apparent arbitrage. |
| 12 · 241–256 | Check early exercise around dividends, special events and financing. A short leg may create a funding obligation before expiry. |
| 13 · 257–272 | Insurance buyers may rationally pay a premium. Covered calls retain downside. Dynamic protection depends on continuous access to liquidity. |
| 14 · 273–299 | Match historical windows to the forecast horizon. Volatility mean reversion does not imply a price rebound. Isolate scheduled events and avoid extrapolating four releases. |
| 15 · 301–329 | Distinguish index, futures and ETF clocks and settlement. Basket staleness and insurance demand can distort comparisons. Do not transplant OEX mechanics to SPY. |
| 16 · 331–352 | Scale peers by cash sensitivity to a common percentage shock. Correlation alone cannot cap the loss from a failed hedge. |
| 17 · 353–384 | Reprice the whole account under joint shocks to spot, time, volatility, skew and dividends. Aggregate common risk across tickers. Local neutrality can disappear. |
| 18 · 385–418 | Reordering moves can change dynamic hedge results even with similar measured volatility. Distinguish that from a fixed expiry payoff. Check gaps and the observed smile before assuming a flat model understates the ask. |

Appendices A–F supply checks on order handling, model choice and units, spread signs, matching views to positions including abstention, synthetic equivalence and further reading. An independent implementation should verify volatility-point and calendar-day scaling, contract multipliers and round-trip cost units before reproducing any results.
