# Christiania’s mission

Christiania exists to generate meaningful, sustainable financial returns through systematic options trading, by identifying, validating and exploiting genuine market opportunities while controlling the risk of capital loss.

This is our objective. No strategy has demonstrated that it can deliver it. Research, engineering and operations serve this objective. The [current status](PROJECT_STATUS.md) and [decision register](DECISIONS.md) govern what work is authorized.

**First research goal — demonstrate one repeatable, commercially meaningful edge after costs.** Seek difficult judgements where we can explain and test why our forecast should improve on the market. Follow the [forecasting plan and evidence requirements](EDGE_PLAN.md). No current strategy has cleared them.

## How we judge commercial value

Preserve capital and avoid ruin. Seek repeatable returns after all costs, allocate capital according to risk, and automate or scale only when evidence and separate approval support it. Monitor whether an effect persists and keep looking for alternatives as opportunities decay.

Before committing resources, answer five questions. Give ranges, assumptions and unknowns. Keep personal budgets and account details private.

1. What net return could the opportunity plausibly produce in cash and relative to capital?
2. How much capital would be tied up, for how long, and how much could be lost?
3. How often could we realistically trade at the assumed price and size?
4. What drawdowns, clustered losses and tail events could threaten survival?
5. Would the remaining reward justify the data, development, operating costs and time compared with the benchmark or doing nothing?

Estimate net cash contribution over a common period using plausible filled opportunities × expected net result per fill, less fixed costs. Include spreads, fees, slippage, financing and FX where applicable. Avoid double counting costs or assuming overlapping positions can reuse capital. Show a conservative case and the break-even point. If evidence is missing, record the gap. Mission Control must agree on materiality and risk limits before testing. A statistically significant effect can still be commercially inadequate.

## Principles from Retail Options Trading

Euan Sinclair and Andrew Mack’s *Retail Options Trading* is Christiania’s foundational research reference. The following principles apply the book to our project. Its examples generate questions and carry no presumption of profitability.

- **Identify the source of return first.** Distinguish compensation for bearing unwanted risk from a temporary pricing inefficiency. Explain who pays, why, and what risk remains after protection. Reject opportunities that require breaching risk limits (chapters 2 and 10).
- **Define normal behaviour.** Establish a comparable baseline using information available at the time. Look for deviations, test simple explanations first and account for every variant examined (chapters 12–16).
- **Separate three claims.** Does the condition predict an outcome relative to a benchmark? Do option prices leave enough compensation for that outcome and its risks? Can we capture a meaningful net return at executable prices? Record evidence for each separately. Choose a trade structure only after specifying the effect (chapters 7–10 and 18).
- **Try to disprove the idea.** Specify rejection conditions before testing. Challenge stale quotes, adverse selection, dependence, selection bias and unrealistic fills. Stress simulations expose sensitivity to assumptions. Independent confirmation requires unused evidence (chapters 18–19).
- **Protect capital and watch for decay.** Sizing cannot rescue negative expectancy. Distinguish outcome variability from uncertainty about the model. Specify what would invalidate the mechanism, trigger review or end the strategy. Preserve failures and accept NO TRADE whenever evidence or economics fall short (chapters 2 and 17–21).

## ARCTIC review

Use this checklist from chapter 13 (pp. 181–184) for every new proposal. For a risk premium, describe the compensated exposure under Anomaly. Mark unobserved motives as hypotheses.

| Element | Question to answer |
|---|---|
| Anomaly | What measurable effect differs from which baseline, under what conditions? |
| Rationale | What mechanism could explain it, and what simpler explanation competes with it? |
| Counterparty | Who might take the other side, and what might they know that we do not? |
| Threats | What could make the effect spurious, inaccessible or short-lived? |
| Incentives | What constraint, preference or recurring need could sustain the behaviour? |
| Considerations | What data, liquidity, capacity, settlement or implementation issues remain? |

Add Christiania’s falsification rule, commercial assessment and independent confirmation plan using the [research template](RESEARCH_LOG.md#new-experiment-template-one-per-hypothesis). Follow the [roadmap](ROADMAP.md) before acting. A promising explanation alone authorizes no experiment or trade.
