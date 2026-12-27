# U01 | Reproduction and limitations

27 December 2026. [Results](RESULTS.md) · [original protocol](PROTOCOL.md) · [first challenge](CHALLENGE.md) · [fiscal chronology](FISCAL.md) · [sensitivities](SENSITIVITY.md) · [Fed check](FED_CHECK.md).

## Scope

Read governance on docs/christiania-mission-control at 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f (#185), then the stacked research up to #198 at 251d487565eb1476138e5b9c746fd894633f813a. The local christiania-one-pipeline checkout at fb72f2e8758db41211f21c48f1428e9e5a56f1bc differs from #185's recorded baseline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f. No project code imports, checkout edits, deployment, account access or orders. U01 is separate research. All session counts use the SPY trading calendar. No proposed decision was approved by performing the replay.

## Files and execution

Use [fetch.py](fetch.py) and [replay.py](replay.py) at f9c6562f32b7bd5150b86492f38b432bcd799120 with Python 3.13.15, NumPy 2.5.3, pandas 2.3.3, SciPy 1.18.1, PyArrow 25.0.1 and requests. Use a fresh private directory **outside** this repo. Do not copy data or stdout into Git. The fetcher reuses files already present. Do not use Python's optimised mode since checks use assertions.

```sh
python fetch.py "$PRIVATE_DIR"
python replay.py "$PRIVATE_DIR" "$PRIVATE_STARTING_EUR"
```

The first command downloads public series and 18 annual SPY chains. It verifies the Git blob identifier before restricting to calls with 1–60 calendar days left. The second runs offline. The initial sizing argument is private. Prices and account outputs may change with the private balance or revised inputs. Results in the public report refer to the owner-requested research case. The archived contracts, USMPD series, raw prices and private account examples stay outside Git.

The prefix is christiania_u01_sources. The .public and .laws outputs are [episodes.csv](episodes.csv) and [statutes.csv](statutes.csv). The .calls and .extra outputs record comparison attempts. The .ledger includes separate original, fiscal-only and Fed-only histories. The three may overlap. Do not sum them. The .private file has the original selected contracts and cash path. It contains zero placeholders on failed exits.

* onset and classification are observation dates. start and decision are the corresponding information sessions after the protocol delay. The control column is the signal date for the comparison, before its one-session implementation lag. Blank cells mean unavailable or ineligible.
* start_pct and relief_pct are adjusted dollar moves in percent, each over its own delayed window. diff_pp subtracts control_pct from relief_pct. before_pct measures from the onset entry to the decision entry, including failures. jump_pct starts the session before the onset information date. In statutes.csv, relief is the rolled legal event date, timing is determined on the trading clock and missed_pct is measured between the two delayed entries.
* For V, G and F separately, resample signal calendar years with replacement, pooling all event rows belonging to each draw. Whole-calendar-year controls are diagnostic and include dates a trader could not have used. Matching and overlapping exposures can couple cases even across years. Further sensitivity checks are exploratory and have no fresh multiplicity budget.

## Input checks

[USMPD](https://www.frbsf.org/research-and-insights/data-and-indicators/us-monetary-policy-event-study-database/) Statements MP2 and Monetary Events MP2 use different columns. [GPR](https://www.matteoiacoviello.com/gpr.htm) is a revised media index updated weekly. [VIX](https://www.cboe.com/tradable_products/vix/vix_historical_data/) was absent on three SPY dates in 1997 and 1999. No interpolation. Old VIX history reflects methodology reconstruction. [ECB FX](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) is a reference rate rather than a broker fill. [Options mirror](https://github.com/anahatsingh-ui/options-dataset-hist/tree/37f6c456fe1a4775c875673fb8ef907d5cd2fd66) attributes the data to Philipp D. Dubach. Some early years have extensive missing size. On 3 September 2019 a fiscal exit date was absent entirely. All dates needed for the original three families had at least some contracts. Underlying prices came from the Yahoo chart endpoint in fetch.py. Archive revisions may prevent bitwise reproduction.

| File | SHA-256 reference |
|---|---|
| spy | 76262ee8ff9c915b1a18733e5dd41ef068e6a0c7f8dc6d96e18601972d633f56 |
| gpr | 97073a278823f08b1ef248bfb9fc715576424990ac33d4461b79a88bdf1a2f41 |
| fed | 5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae |
| list | f74a08b941d262fdbd589c5c5fa7d38cfa56ddc70be39d1229c2dba739891633 |
| fx | 94a5631a48939beac1bd4478b7982057fa4142902cd9ad2fbfe20ee5abca37bd |
| vix | 2613ceff9a2d3158d7a2ef0eb60f8202ae67e410cad627e13de19005b4d42354 |

Normalized text hashes (LF with outer whitespace stripped) were 95579456185c2a663e58ca90dd583175313b9cde119e60ab972e3be044e4eebe for replay.py and a14d851e3289a24450fae5bdc540388a45dd5918c248ccf60bff2f375c61d942 for fetch.py. The consolidated script reproduced the two event lists and both attempt tables exactly after newline normalization. Dated entry prices, net receipts, FX, cash continuity, expiry windows, no overlap, matched spacing and compounded returns were reconciled. This is a same-implementer check. An independent reviewer has not verified the tests or the commercial result.

The daily volume and size screens are retrospective. Neither a final daily volume number nor a simultaneous underlying and option close is assured to be visible before an order. Dated quotes cannot prove freshness, availability or sale at the required size. Source continuity and SPY standard contract terms are assumptions. No raw-data payout, forced liquidation, exercise, broker funding, tax, retail eligibility or jurisdiction assessment is implied. Practical execution remains unproven.
