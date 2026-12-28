# SO01 | Signed opening demand and the price available to a follower

28 December 2026 · EXPLORATORY · ONE SIGNED DATE · INCONCLUSIVE · NO TRADE

**The original capped account stayed in cash.** The top opening purchase would have more than doubled the account if the entry ceiling had been relaxed. Its very large outcome is consistent with simply buying an index put before a market-wide crash. One historical day cannot distinguish timely informed demand from insurance, a spread or an ordinary large order. We have no evidence for trading or buying data.

[Freeze](PROTOCOL.md) b6f7167 · [Selections before returns](SEALED.sha256) 5bf14e6 · [After selection, before returns](DIAGNOSTICS.md) c2b3d2b · [Post-result clock challenge](TIMING.md) 1598ab2 · [Data inventory and reproduction](REPRODUCE.md)

## 1. What the observations really measure

The public Cboe C1 files cover Friday 28 March 2025. Its trade sample includes 113,018 rows containing both sides, complex legs and capacity. Neither that count nor the 87,322 series rows in the 13:16 cumulative file represents independent signals. Signed here means actual opening purchases minus opening sales by professional customers and customers in buckets of at least 100 contracts. In the separate TBT analysis an aggressive order must also remove liquidity at the appropriate national quote. The two signals are different.

The transaction-level service is delivered **T+1**. Its intraday analysis is retrospective. The interval product has a separate intraday delivery convention. We assumed five minutes for its signal tests. We did not have a historical subscriber receipt, a free live feed or proof that these examples could have been downloaded at that time. The free examples were packaged later. No actual order or claim of real-time access.

## 2. Could we detect an option repricing?

| TBT retrospective test | Eligible actions leaving full observation window | Later quotes matched | Mean / median midpoint change | Mean later bid less initial ask, USD per contract |
|---|---:|---:|---:|---:|
| Original 48, opening purchase, 5–15 min |46|5|+0.14% / −2.00%|−21.80|
| Original 48, opening sale, 5–15 min |22|2|−0.39% / −0.39%|−2.00|
| Original 48, opening purchase, 30–60 min |41|7|+8.32% / +6.48%|+31.14|
| Original 48, opening sale, 30–60 min |20|0|unobserved|unobserved|
| Wider roots, opening purchase, 5–15 min |100|9|+1.56% / 0.00%|−15.11|
| Wider roots, opening sale, 5–15 min |59|3|−1.97% / −0.79%|−8.00|
| Wider roots, opening purchase, 30–60 min |88|12|+7.53% / +3.50%|+18.75|
| Wider roots, opening sale, 30–60 min |51|0|unobserved|unobserved|

Five-minute matching retained one common issuer × option side, difference +2.15 percentage points, in both universes. Two of the five original purchase observations and three of the wider nine covered the initial ask before fees. In the large/professional subset the original universe retained just one 5–15 minute purchase quote and no sale, the wider screen two purchases and no sale. No order had a matching delayed entry AND later exit across the two transaction-time windows. The apparent half-hour return has no corresponding seller control. No volatility-only interpretation is possible without contemporaneous stock prices. The 13:16 root roster used to classify earlier TBT rows is retrospective too.

**Realistic information clock.** Among 21,023 qualifying series, the 13:16 summary had 267 positive, 251 negative and 20,505 neutral readings under the category rule. Two positive series had both subsequent observation windows and zero negatives did. The two ask-to-bid changes were negative before costs, one originally covered name and one outside. This is severely selected by the presence of later trades. It is missing information, not a population return.

## 3. Historical cash paths

One whole position, next modeled closing ask, bid liquidation, full fees and adverse conversion. Returns are cumulative on identical isolated starting stakes. The supplementary ticket sensitivity drops only the prior project's second USD 150 premium ceiling at entry, retaining the cash limit and all other filters. It was added after the symbols were known and before joining returns. The primary answer stays unchanged.

| Preselected exposure | Entry → exit | Original path | Relaxed entry ceiling |
|---|---|---:|---:|
| Signed opening leader, SPY Apr 17 520 put | Mar 28 → Apr 4 | cash, 0% | +132.88% |
| Same selection one session later | Mar 31 → Apr 4 | cash, 0% | +134.69% |
| Gross opening activity control | Same dates | identical | identical |
| Overnight transaction sample, TLT Apr 11 92 call | Mar 31 → Apr 4 | +4.70% | +4.70% |
| Two-sided opening leader GOOGL, both stock and full scan | Mar 28 → Apr 10 | cash, 0% | −9.07% |
| Unfiltered stock wings NVDA | Mar 28 → Apr 10 | −6.75% | −6.75% |
| Signal C only, C plus two-sided demand | Mar 28 → Apr 10 | no eligible position | no eligible position |

The same SPY put was selected by signed and gross opening activity. **Incremental selection result versus gross activity was exactly zero.** By 12:30 the qualifying imbalance was negative. By 13:16 it was positive. The large purchases were in the public customer buckets, not identified institutions. The available record of a smaller constituent buy was a simple agency trade. The larger lot's exact order mechanics and investor identity cannot be recovered. The cumulative file cannot prove that the investor opened a standalone bearish position.

The put was already above the premium ceiling on the last sampled quote before the 12:30 snapshot and still too costly at both modeled closing entries. No sampled quote for this series satisfied the first fixed 13:21–13:36 observation window. The signed result cannot be read as a pre-repricing fill. At the early liquidation diagnostic on March 31 the relaxed March 28 entry lost 2.29% of starting cash. On April 10 the same position was up 52.27%. The TLT alternative lost 4.08% by April 10. Horizon choice matters. No averaging or pooling those accounts.

Among 1,091 prior-eligible contracts, 744 linked to an intraday row. Forty had qualifying opening activity, 20 positive and 19 negative with one balanced. Nine positive tickets breached the entry cap, including all eight puts. The eleven eligible positive contracts were calls, with two gains and mean modeled net −2.97 EUR versus −2.20 for 12 negative-imbalance calls. There was no fixed-cap purchase of a positive put for a within-side test. Eight stocks qualified for the previous-day wing comparison. The sole valid C alert did not qualify for the wing selection. No inference against C. Unlike SC01 the diagnostic picks use Thursday's actual quotes and the original Wednesday C flag.

## 4. Timing versus skill

- **Contract choice.** All 61 otherwise eligible SPY puts, including 18 within the cap, gained for the March 28 to April 4 path. Forty-three exceeded the original entry cap. All 61 passed the active-trading diagnostic. Thirty-nine earned more net currency than the selected put. The median of the other 22 April 17 puts also exceeded the selected result. These are correlated alternatives to a single position. Net currency ranks do not control for different premiums.
- **Timing.** The selected day preceded the [April 2 tariff announcement and April 3 selloff](https://www.reuters.com/markets/us/wall-street-futures-tailspin-tariffs-fuel-recession-fears-2025-04-03/) and the [April 9 policy change](https://www.whitehouse.gov/presidential-actions/2025/04/modifying-reciprocal-tariff-rates-to-reflect-trading-partner-retaliation-and-alignment/). The separately specified post-result SPY timing exercise covered 171 Fridays from June 2023 to October 2026. Fifteen had no qualifying prior candidate and four missed the moneyness tolerance. Of 152 uncapped price analogues, 22 gained. This date had the largest gain. The other 151 yielded 21 gains, mean net −27.71 EUR, median −23.96, maximum +218.03. Removing every window touching March 28 through April 10 gave 150, 20 gains, mean −27.93. Keeping the original entry cap yielded 140 observations, 19 gains, mean −23.30. No unresolved exits. Independent one-lot comparisons, never a funded multiweek portfolio.
- **Missing denominator.** We know what a similarly positioned buyer would have earned each week. We do not know which of those weeks had the same signed buying. Vendor choice of sample date may itself be selective. The highest outcome among 152 dates cannot be used to calculate the odds of receiving a profitable alert.

## 5. Lessons and proposed decision

Sinclair and Mack, chapters 12–13 and 16, call for an observable advantage over the counterparty. Opening direction improves the measurement. Customer category leaves the mandate and other legs hidden. Natenberg chapters 8 and 17–18 explain why a gap can dominate the wing payoff, while the entry premium, spread and horizon determine what the follower captures. Schwager’s interviews with Thorp and Mai point to the missing comparison: how frequently do similar alerts precede a discontinuity relative to comparable unflagged dates at the same market price? A rare payment can be essential to a real strategy.

Preserve this event as a development case. Do not remove the cap, infer insider knowledge or change the prior trading stop. Before any further payoff comparisons, seek an independent uncurated panel of all sessions including no-alert dates, contemporaneous publication delays, customer/professional opening fields, complex-order treatment and synchronized follow-on quotes with sizes. A within-date gross-flow control is necessary alongside a matched-week control. No independent review, purchase or live activation.