# U01 | Favourable resolution and the price of waiting

27 December 2026 · Quantitative Research · Exploratory · **NO TRADE**. No broadly repeatable upside or commercially validated call strategy. Keep the narrower Fed observation for independent challenge. The test did not rule out rare opportunities in other situations.

## What was measured

[Protocol at 9028ea0](https://github.com/Drekkie86/trade-log/blob/9028ea00753c3350f1cb4d7e56f4f12723a90d0c/docs/research/uncertainty_01/PROTOCOL.md) preceded return calculations. [Episodes](episodes.csv) cover 1993–2025. All 158 onsets were identified independently of subsequent SPY moves and option availability. They share market exposures, and some come from the same crises. They are not 158 independent bets. Sixty meet a relief definition, 98 do not. None of the three classifications uses the subsequent SPY direction. Only one of 60 returned at least 10% in the next 20 sessions after delayed entry, following 20 March 2001. Twenty-three were negative. No such upside event occurred in the 34 option-era windows.

Use the [project readings](../../project/EDGE_PLAN.md) of Sinclair and Mack, Thorp and Mai to define the denominator, test timing and count the competing outcomes. Apply [Natenberg](../../project/NATENBERG.md) to the specific strike, paid premium and remaining time. For example, the 2 November 2022 F signal preceded a 9.68% adjusted SPY rise during the holding window. The selected call was still out of the money at exit and lost value. An accurate directional forecast alone does not establish a bargain.

| Signal | Cases meeting definition | SPY after entry | Matched SPY | Difference in pp with 98.33% year interval | Pre-2017 / later difference |
|---|---:|---:|---:|---:|---:|
| V · market stress subsides | 13/28 | +1.11% | +0.51% | +0.60 [−3.52, +5.28] | −0.08 / +1.38 |
| G · elevated geopolitical news fades | 16/22 | +0.49% | +1.28% | −0.79 [−3.39, +2.40] | −0.89 / −0.61 |
| F · easier next-meeting repricing during stress | 31/108 | +0.92% | −3.40% | +4.31 [+1.37, +7.02] | +3.71 / +8.37 |

V and G are index-based proxies. V had 9 escalations and 6 persistent cases. G had 3 of each. F includes 53 neutral and 24 adverse outcomes. The signal is a one-basis-point threshold in futures repricing around a statement, not an actual rate cut. Adjusted dollar returns start at the next close. Matched dates are research comparisons and can be in the future.

**The cost of waiting.** V eventual successes averaged +4.28% between the first possible onset entry and the first possible entry on confirmation. The subsequent +1.11% beat controls by just 0.60 pp, falling to −0.40 pp after dropping the strongest pair. Buying at the start averaged +4.81% for future successes and −6.12% for escalation. This split is impossible to know in advance. Averaged over all V onsets including zeros in cash, waiting earned +0.51% versus +0.59% for buying every onset. G produced +0.36% versus +1.00%. F produced +0.26% versus +0.73%. These are opportunity averages with different exposure, not portfolio returns.

## Why F passed the stock screen and still needs work

The F contrast passed the original numerical stock gate. Two 2008 comparisons reuse the same −18.4% control. All six favourable 2008 signals lost money in absolute terms. Excluding dates around other favourable events uses future classifications and affects which stressed periods survive. The five nearest controls produced +4.07 pp. Removing the exclusion around other favourable signals cut the difference to +1.04 pp. Only four favourable statements are from 2017 onward.

[First challenge](CHALLENGE.md), recorded after seeing the stock results, and [regime checks](SENSITIVITY.md) gave the following.

* Versus the 77 other stressed meetings the raw difference is +0.27 pp (95% year interval −1.47 to +2.40). Favourable and other meetings each produced exactly one gain of 10% or more.
* Only 13 years contained both types. The weighted within-year advantage is +2.82 pp [1.29, 4.37] with 10 positive years. It is +3.02 early and +1.92 later. Removing one year gives +2.48 to +3.31. Adjusting for prior VIX, recent SPY performance and same-day reaction gives +2.60. The one-sided within-year permutation fraction was 0.0198. This presumes exchangeability and omits the broader search. Clustering years does not eliminate selection bias.
* Year weighting removes between-year differences in crisis severity and favours years with both outcomes. It is a different estimand. Across the other 147 scheduled meetings with low prior VIX, the corresponding advantage was −0.66 pp [−2.02, +0.72]. For all 255 it was +0.70 [−0.46, +1.82]. The data support investigating the stress interaction. They do not prove one.
* [Final check](FED_CHECK.md) compared with the most recent eligible non-favourable stressed meeting in the preceding year, known by the signal. Thirty pairs used only 20 distinct controls. The difference was +2.63 pp, with 95% interval +0.32 to +4.75 and 98.33% interval −0.32 to +5.20. The broader statement plus press-conference window added four favourable labels. Against the prior meeting this produced +2.23 pp over 33 pairs using 18 controls (95% +0.12 to +4.36, 98.33% −0.42 to +4.91). Within-year advantage fell to +1.89. Unconditional favourable versus other returns were +0.67% versus +0.75%, and +1.52% versus +3.99% since 2017. The only qualifying complete 2026 stress meeting was not favourable by either rule.
* [Monetary Momentum](https://www.nber.org/papers/w24748) motivates a drift question but includes a substantial pre-meeting component. [Gu, Kurov and Wolfe](https://doi.org/10.1016/j.jempfin.2018.08.003) study relief after Fed announcements. [Acosta et al.](https://www.frbsf.org/research-and-insights/publications/working-papers/2025/12/financial-market-effects-of-fomc-communication-evidence-from-a-new-event-study-database/) distinguish statement and press-conference news. None validates this call replay.

## Actual resolutions

The separately frozen [fiscal extension](FISCAL.md) follows 6 federal funding gaps and 10 debt-limit episodes. [All 16 dates and outcomes](statutes.csv) include 11 delays past the 20-session deadline. Deduplicate 17 October 2013 for 15 distinct enactment dates. Twelve gains and three losses. After delayed entry SPY averaged +1.96% versus +0.76% on controls, +1.21 pp (95% −0.58 to +3.53). Pre-2017 +2.89 pp, later +0.09 pp. Removing the best pair leaves +0.40 pp. Every episode ultimately ended by law. Delay, adverse price responses and an outright default are different outcomes. This sample offers no US default comparison. It excludes other corporate and political resolutions, and cannot speak for them.

## Commercial evidence

2008 through 12 December 2025 archive. One position at a time. Cash and private ledger details stay outside Git. Separate paths below start afresh. Strict returns are simulated portfolio changes over the entire period, including a full debit provision when no acceptable exit was available. A zero receipt is an accounting stress. It is not proof of total loss.

| Path | Signals | Entries | Screened exits | Positive strict trades | Strict change |
|---|---:|---:|---:|---:|---:|
| V + G + F | 34 | 22 | 14 | 7 | −20.39% |
| V only | 8 | 7 | 5 | 2 | +0.65% |
| G only | 12 | 10 | 6 | 4 | −16.75% |
| F only | 14 | 6 | 4 | 1 | −6.92% |
| Fiscal only | 13 | 12 | 4 | 2 | −21.80% |
| Four families pooled | 47 | 30 | 17 | 9 | −21.16% |

Main skips comprise eight missing selections, three over the entry cap and one overlapping position. Seventeen of 22 entries saw SPY rise. Main realised drawdown reached 26.85%. Extra two cents per side produced −24.48%, removal of the best gain −43.37%. Both periods lost. Waiving size alone in the separate diagnostic gave −23.71%. Matched calls had just 7 usable exits from 19 entries and the onset policy had 19 from 41. Their strict changes of −71.52% and −98.54% are dominated by censoring and cannot establish superiority. F alone lost less than non-favourable calls, which had only 9 usable exits out of 23. F with press conferences had 4 usable exits in 10 entries.

Seven of eight disputed main exits were out of the money with bids no higher than transaction costs. On 10 October 2017 the ask was about two cents below intrinsic using the underlying close. Relaxing spread, size and volume alone left the charge in place. Marking that discrepant bid moved the whole main result to +5.09%, and using exit-day intrinsic for all eight gave +5.54%. Carrying every entry to expiry gave −2.60%. The alternative whole-share illustration gave +7.27% across 33 trades. No reliable commercial conclusion follows from the favourable marks.

Fiscal-only recorded-bid and expiry changes were +16.01% and +21.52%. Removing the best expiry gain reduced the latter to roughly zero. F expiry-only showed +17.82% and +2.36% excluding the best, on only six entries. These are post-result sensitivities. The combined four-family expiry replay had one overlap, so it cannot describe the single-slot policy. Exercise funding, assignment handling, tax, eligibility, quote synchronization, historical availability, fixed expenses and execution remain unverified.

## What the sample can rule out

The estimated 80% detectable contrasts under independent sampling and the three-way correction are 6.17 pp (V), 4.32 (G), 4.45 (F). A true 1 pp effect would require roughly 495, 299 and 616 independent pairs at observed dispersion. These are planning estimates, not required sample sizes for all future studies. None of the three primary upper bounds is below 1 pp. Zero 10% rallies in 34 option-era signals would occur about 71% of the time at a 1% independent event rate. Clustering and history reuse reduce confidence further.

Preserve the November failures for the exact engines and data. Prior [35-trade recovery](../h1_universe_01/RESULTS.md), [18 upgrade](../customer_supplier_01/RESULTS.md) and [bank transfer](../financial_continuation_02/RESULTS.md) results limit advancement. They cannot exclude a broad class of effects. Historical concentration and unreliable prices remain genuine defects even when statistical power is low.

**Handover.** Proposed park for the tested calls. Preserve the F stress effect as an exploratory lead for Workstream 03. An independent reviewer should reconstruct the complete Fed communication window from contemporaneously observable data, predefine an absolute premium hurdle and a contemporaneous benchmark, then seek unused evidence. No repeated tuning of this sample, no spending, no deployment, no change to D-001. [Reproduction and source checks](REPRODUCTION.md).
