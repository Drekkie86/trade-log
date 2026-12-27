# Architecture and reuse map

Inspected research baseline: `christiania-one-pipeline` at `4ad990faf7cfa0bd6184ce192cc423a48ca7016f`. This is a navigation map, not a certification of component behavior or a migration plan.

| Area | Candidate reuse / reference | Caution |
|---|---|---|
| Quant and risk | Existing pricing and quantitative library, [validation standard](../quant/V1_QUANT_VALIDATION_STANDARD.md) | Verify API and mathematical assumptions on actual branch; do not equate pricing with alpha |
| Chain and contracts | `src/engine/chains.py`, `structures.py`, `eod.py` | Historical quote/settlement quality and data rights require new checks |
| Historical data | `src/engine/history.py`, `premium.py` | Reuse underlying/data plumbing only where suitable; V2 premium signal retired |
| Backtest | `run_engine_backtest.py`, `src/engine/backtest.py`, `scripts/cost_diagnostic.py` | Verify holdout, selection, fill and timestamp semantics for a new hypothesis; do not run the old strategy as a recommendation |
| Frozen evidence | `src/engine/ledger.py`, review and research records | Preserve failure history; keep new research runs separate |
| UI and runtime | `app.py`, `src/engine/worker.py`, `run_christiania_daemon.py` | Not needed for initial experiments; no deployment presumed |
| Historical tooling | [archive](../../archive/README.md), [V1 architecture](../V1_ARCHITECTURE.md), [V1 status](../V1_STATUS.md), [old roadmap](../ROADMAP.md) | Prior architecture is valuable context but predates the November rewrite |

Aim for a local, isolated experiment reading a versioned authorized dataset and emitting reproducible results. Separate research from provider/broker interaction. Keep raw licensed data and credentials out of Git. Do not revive the daemon, cloud infrastructure, UI or broker integration just to test a hypothesis.

Actual dependency inventory and local reproducibility are G0 tasks; no unverified migration or live data availability is claimed.
