# FA01 | Did we anticipate easier Fed news during stress?

27 December 2026 · Quantitative Research · Exploratory failure to advance · **NO TRADE**. The forecast identified easier news at exactly the same rate as the stressed meetings it passed over. One large call gain on a false alert determined the sign of the simulation. No commercial edge demonstrated.

## Evidence sequence

[U01](../uncertainty_01/RESULTS.md) measured returns after observing the surprise. FA01 moves the forecast to two sessions before the scheduled announcement and the purchase to one session before. This moves the VIX screen back one session as well. Earlier work exposed some labels and returns. There is no fresh holdout or independent signoff.

1. Reconstructed the [advance calendar](calendar.txt) from Board releases and dated amendments. [Froze the protocol](https://github.com/Drekkie86/trade-log/blob/f12ce4b5143b36f96cf287b249c9db5648e583be/docs/research/fed_anticipation_01/PROTOCOL.md) before measuring FA01.
2. [Sealed forecasts](https://github.com/Drekkie86/trade-log/blob/0136528085619f2ba07aeb01502cc06236dcd8fa/docs/research/fed_anticipation_01/forecast.csv) before attaching Fed outcomes. No model fitting. The archived SPY close and VIX through signal night, lagged Treasury yields and previous-month macro vintages were the only market and economic inputs. [Forecast script](forecast.py) reads neither surprise nor option data.
3. [Scored meetings](scored.csv) and [call attempts](attempts.csv) use the same forecast file. The cash simulation never reads policy outcomes. [Equal-count challenge](AUDIT.md) came after the primary result. Its statistics are diagnostic.

The [books](../../project/EDGE_PLAN.md) inform the structure. Sinclair and Mack motivate the outside rate and a separate test of capture. Thorp motivates the benchmark and ledger reconciliation. Mai motivates counting disappointing or late payoffs. [Natenberg](../../project/NATENBERG.md) motivates following the same contract across the news, the planned exit and expiry. The actual four-vote score is a research choice. [Bauer and Swanson](https://doi.org/10.1086/723574) investigate public information and monetary surprises with different inputs and measures. FA01 is not a replication.

## Prediction

175 scheduled decisions from 2004–25. 56 met the VIX rule, spread over 15 calendar years. The model flagged 16. The hit definition is a decline of more than 1 bp in the next-meeting implied policy rate around the announcement. It is not a rate cut or a stock rally.

| Outcome | Flagged | Other stressed meetings | Difference | Year bootstrap 95% interval |
|---|---:|---:|---:|---:|
| Statement MP2 | 4 / 16 (25%) | 10 / 40 (25%) | 0.0 pp | −25.9 to +20.6 pp |
| Including press conference | 4 / 16 (25%) | 14 / 40 (35%) | −10.0 pp | −44.7 to +16.5 pp |
| Statement through 2016 | 4 / 12 | 6 / 21 | +4.8 pp | — |
| Statement from 2017 | 0 / 4 | 4 / 19 | −21.1 pp | — |

12 false alerts and 10 missed favourable statements. Recall 28.6%. Dropping individual years produced statement differences from −13.3 to +5.5 pp. The signal missed the 10 pp hurdle and period consistency requirements. Sixteen alerts also fall below the required 20. The interval still admits meaningful effects of either sign. Keep the specific failure without discarding policy prediction as a category.

The 2026 calendar was kept separate. Six dates did not meet the stress rule. March and December met it but lacked the October 2025 CPI observation needed for the predeclared comparison. [BLS documents the gap](https://www.bls.gov/cpi/additional-resources/2025-federal-government-shutdown-impact-cpi-faq.htm). Both were abstentions. No 2026 claim.

## From policy news to returns

Dollar SPY returns from the prior close were +0.40% on average for flagged events versus −0.16% for others by the next session. At 21 sessions after the announcement, averages were +1.32% versus +1.71%. Across all four correct forecasts the three 2008 cases had negative SPY returns by the main exit. The fourth, June 2016, was positive. A dovish surprise may accompany a deterioration in growth. The study cannot identify the causal explanation.

The 2008–25 options period had 53 stressed decisions, including 15 flags. The historical archive contained no expiration in the frozen 37–51 calendar day window for the first seven flags. This excluded all three correctly forecast 2008 decisions. We did not change maturities after seeing the results.

| One-slot simulation | Entries | Screened exits | Positive strict outcomes | Cumulative change |
|---|---:|---:|---:|---:|
| Flagged, 21 sessions after decision | 8 | 5 | 2 | +2.52% |
| Every stressed meeting, same exit | 32 | 19 | 7 | −66.55% |
| Remaining meetings, same exit | 24 | 14 | 5 | −69.07% |
| Flagged, one session after decision | 8 | 8 | 2 | −4.51% |
| Every stressed meeting, early exit | 32 | 32 | 12 | −20.08% |

These are hypothetical changes over the entire period, with no top-ups. The benchmark attempts included 19 unavailable selections and two capped entries. A failed exit gets zero receipts provisionally. All three failed selected exits were out of the money. Using their recorded bids instead gives +2.66%. Realised drawdown was 15.51%. Two extra cents per share each side gives +1.07%. Through 2016 the strict selected path lost money. No approach clears the commercial gates. The same-window whole-share illustration on 15 flags gained 7.09% with different exposure. It assumes reinvested distributions and does not verify ETF access.

Only one correct forecast reached an actual simulated purchase. For the July 2020 false alert the selected call rose modestly at the early exit and sharply at the scheduled August exit. It was out of the money by the September expiry. Removing that one main gain leaves −30.03%. Holding all eight to expiry at intrinsic value gives −31.13%. That exercise proxy does not verify funding or settlement. The all-meeting expiry alternative overlaps and cannot represent a single-slot portfolio.

**Equal exposure counts.** Every eight-trade subset of the 32 feasible entries was affordable without overlap. Of 10,518,300 subsets, 20.25% matched or exceeded the main change. Retaining selected counts by year, 38 of 504 did so. For the early exit the figures were 45.12% and 53.17%. The comparison conditions on the historic opportunity set and ignores unobserved market dependence. It does not give a future chance of success. Avoiding many losing trades helped the absolute balance versus buying every meeting. The proposed explanation, predicting Fed surprises, did not hold.

## Reproduction and limits

Code and outputs at 21337001cf247b6d783b6e6a862a794ddd0e9632. Use Python 3.13.15, NumPy 2.5.3, pandas 2.3.3, PyArrow 25.0.1 and requests. Use a private work directory outside Git with the [U01 inputs](../uncertainty_01/REPRODUCTION.md). The optional first step obtains U01 archives if needed. Data can be revised. Check [hashes](inputs.sha256) before attempting exact reproduction. Parquet bytes can depend on writer version. Never add private outputs or raw archives to Git.

```sh
python ../uncertainty_01/fetch.py "$PRIVATE_DIR"
python download.py "$PRIVATE_DIR"
python forecast.py "$PRIVATE_DIR"
python grade.py "$PRIVATE_DIR"
python cash.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
python audit.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
```

The scorer and simulator require the exact sealed forecast digest. Output names begin christiania_u02_. The scripts run separately from the trading engine. Underlying moves r1 and r21 are percentages. Binary labels are shown rather than raw rates. Dates for skipped trades denote planned times. Inputs include Philadelphia Fed [payrolls](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/employ) and [CPI](https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/pcpi), [Treasury](https://home.treasury.gov/resource-center/data-chart-center/interest-rates), [SF Fed event study](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) and the [pinned daily archive](https://github.com/anahatsingh-ui/options-dataset-hist/tree/37f6c456fe1a4775c875673fb8ef907d5cd2fd66). Only the surprise grading reads the historical policy response series, including its audit.

Calendar identifiers are original announcement dates with any release suffix. See [2006 date change](https://www.federalreserve.gov/boarddocs/press/monetary/2005/20050909/default.htm), [2006 October change](https://www.federalreserve.gov/newsevents/pressreleases/monetary20060720b.htm), [2009](https://www.federalreserve.gov/newsevents/pressreleases/monetary20090213a.htm), [2011](https://www.federalreserve.gov/newsevents/speech/bernanke20110826a.htm), [2012](https://www.federalreserve.gov/newsevents/pressreleases/monetary20120516b.htm), [2020 cancellation](https://www.federalreserve.gov/mediacenter/files/FOMCpresconf20200315.pdf) and [2025–26](https://www.federalreserve.gov/newsevents/pressreleases/monetary20240809a.htm).

Checked all 183 calendar dates against scheduled statements and combined events. Reconciled the labels, input clocks, strike/expiry choice, entry caps, exit filters, FX arithmetic, funding and non-overlap. Second run matched the forecast, outcomes, attempts and private cash ledger digests. This is same-implementer verification. The local christiania-one-pipeline checkout at fb72f2e8758db41211f21c48f1428e9e5a56f1bc differed from the #185 baseline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f. It was not edited or imported. No subscription, account access, deployment or trading.

Historical closes are archived proxies. Prior-month macro snapshots reduce revision bias. Final daily quotes cannot establish synchronized executable prices and depth, including whether the entry cap could have filled at exactly that ask. Interest, taxes and fixed costs are excluded. The code uses reference FX with modeled conversion costs. No independent reviewer or unused confirmation sample. Proposed decision for Mission Control is to park FA01 and retain D-001. Reopen only if a distinct advance-information mechanism and unused evidence justify a new approved test.
