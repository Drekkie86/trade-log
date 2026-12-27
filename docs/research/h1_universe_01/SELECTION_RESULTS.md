# Selection audit · 27 December 2026

**No demonstrated selection edge.** [Protocol](SELECTION_PROTOCOL.md) 23ed30ae57940edfd1967d722367a74477d8655a, same historical universe and assumptions as #188. Exploratory and conditioned on an already known winner. Keep NO TRADE. No reuse as confirmation.

| One attempt per contested day, overlapping | Full | Re-rank without TSLA |
|---|---:|---:|
| Dates | 491 | 484 |
| First vs uniform net USD per attempt | +5.87 | +0.98 |
| Quarter bootstrap interval | −30.44 to +42.89 | −44.90 to +42.57 |
| First vs second net USD per attempt | −18.20 | −27.62 |
| First vs uniform with wide bid exits | +4.51 | −0.41 |
| Next-day qualification, first vs uniform | 76.17% vs 59.66% | 74.38% vs 58.31% |
| Mean net return on premium, zero for failed entries, first vs uniform | 71.75% vs 62.38% | 63.36% vs 59.67% |

The arithmetic means include repeated exposures to the same moves and are not investable returns. First beat uniform in five of eleven entry quarters. An additional descriptive check showed a qualification advantage in all eleven quarters. Only one first-place spread tie occurred. Volume was rarely decisive. Model qualification is not realized order execution.

On 39 contested decisions reachable on the original path, first beat uniform by $24.22 per attempt. Omitting the 21 June 2024 decision from that fixed comparison reverses the difference to −$16.48. The top two on that date both had a one-cent spread. Their relative spread ordering was driven by the premium denominator. Replaying all later availability and cash after replacing the winner with any other candidate, skipping the date, or excluding TSLA from inception left the account below the minimum ticket. 19.67% of original random paths beat the rule. This is path sensitivity, not a significance test.

Run scripts/research/selection.py beside cash.py with the original private replay directory and private settings as arguments. Input events SHA-256 29399bb1c7d75fc71750661bbbc91045d5234040312986ad858702eb90efa474. Verified original outcome and all 10,000 random paths, checked leading quotes and separately reconciled four paths with integer cents. No independent reproduction. No owner-specific balances or raw quotes published.

Proposed next question only: among similarly liquid recovery candidates, can a forecast of the rebound relative to the price and strike hurdle improve net outcomes? Require an as-of rationale, full costs, no-trade alternative, clustered events and independent untouched observations. No changes to the selector authorized by these results.