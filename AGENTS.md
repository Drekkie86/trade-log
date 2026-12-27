# Christiania — repository working agreement

## Start every task
1. Read the [mission and research principles](docs/project/MISSION.md), [project status](docs/project/PROJECT_STATUS.md), [decisions](docs/project/DECISIONS.md), and [roadmap](docs/project/ROADMAP.md).
2. Confirm the actual checked-out branch and commit. The November closing record lives on `christiania-one-pipeline`; `main` is older. Do not equate latest research with deployed or merged software.
3. Identify the workstream, one specific deliverable, and its acceptance criteria. Consult [research log](docs/project/RESEARCH_LOG.md) and [architecture map](docs/project/ARCHITECTURE.md) before touching related code.
4. Ask before changing the strategy, activating a hypothesis, spending on data or infrastructure, deploying, interacting with a broker, or taking live financial risk.

## Operating rules
- Aim for meaningful, sustainable net returns while protecting capital. Apply ARCTIC and the commercial assessment to every new proposal. Report the predicted effect, market pricing and executable economics separately. Research serves that financial objective. An engineering test pass is not evidence of positive expectancy. Preserve failures and negative results.
- Keep the November stop decision in force unless the owner explicitly approves a new research brief. Do not use the retired engines as trade recommendation sources.
- No automatic orders. No secrets, broker/account details, paid data, or personal financial information in Git or public issues.
- Prefer small, reproducible experiments with already available, authorized data; do not assume provider subscriptions or historical caches are available.
- Preregister hypothesis, universe, timestamps, realistic fill/cost assumptions, primary metric, split, sample sufficiency and pass/fail rules before examining the holdout. Track multiple tests and distinguish exploratory findings from confirmation.
- Fail closed on missing/crossed/stale quotes, non-executable fills, look-ahead, split errors or invalid settlement. Do not label midpoints executable without evidence.
- Keep existing data, archival code and evidence intact; use a feature branch and a focused PR. Run relevant tests and report what was not run.
- Separate proposer, implementer and independent challenger roles. A critique is not proof; a review must name its evidence, limitations and verdict.
- Do not overwrite or silently change historical preregistrations, outcomes, or acceptance gates. Amend via a dated, traceable record.

## Finish every task
Leave a handover in the PR or issue using the [chat playbook](docs/project/CHAT_PLAYBOOK.md). Update the living project documents only if their content materially changed; record new decisions as proposed until owner-approved. No generic status claims without evidence. Do not merge unrelated PRs, deploy, or enable a runtime merely to complete documentation.
