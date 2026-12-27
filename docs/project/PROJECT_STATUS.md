# Project status

Updated: 27 December 2026 — SPY exploratory screen completed.

**[Mission](MISSION.md)** — Christiania exists to generate meaningful, sustainable financial returns through systematic options trading, by identifying, validating and exploiting genuine market opportunities while controlling the risk of capital loss.

**Phase: G0 read-only inventory / paused trading.** No validated live trading source. This setup does not authorize new subscriptions, deployment, paper execution or live orders.

## Verified baseline
- [PR #184](https://github.com/Drekkie86/trade-log/pull/184) is the unmerged one-pipeline rewrite, whose inspected 8 November head is `4ad990faf7cfa0bd6184ce192cc423a48ca7016f`.
- The [closing record](../reviews/HOSTILE_REVIEW_ENGINE_V1_2026-11-07.md#closing-record-2026-11-08-stop-decision) retires V1 and V2 as sources of trades.
- V2's quote-consistency-corrected universe run failed out of sample: 127 picks, 70 expiry days, -$8,114; clustered 95% interval -$110 to -$22 per pick. Even retrospective mid fills with zero commission remained negative. See closing record for limits and assumptions.
- The repository contains reusable research utilities, pricing and data integrations, backtest machinery, and archive history. Their fitness for a new hypothesis is not established by existence.
- Default branch `main` was separately inspected at `bc1b561a0b3c696c70fd41baf4c41496b63e1bd2`. Do not deploy the November rewrite or merge it merely to consolidate documentation.

- [SPY screen 01](../research/spy_screen_01/RESULTS.md) completed under a bounded owner authorization. Six exploratory filters, none advanced. No further experiment authorized.

## Unknown / blocked
- Verified the local SPY cache for this replay only. Other instruments, current entitlements and operational readiness remain unverified.
- No strategy has passed an untouched executable holdout.

## Next action
Mission Control should retain NO TRADE and archive this family. Any new experiment needs a separate rationale, unused evidence plan and approval. Other inventory work remains read-only.
