# IP01 · exploratory screen failed · 27 December 2026

[Protocol](PROTOCOL.md) and [262 frozen changes](events.csv) committed at 7079e8bbd56e3b474b8e1ac6880c791d6d4f65e4 before return collection. Parent #194. D-001 stands. No purchase, deployment or trading. Independent validation outstanding.

## Scope and evidence

Issuer notices identify 15 annual Nasdaq-100 dates in 2011–25 and 16 S&P 500 quarterly changesets in 2021–25. The latter is a curated sample. Prior-to-open date from notice body controls, including June 20, 2023. 27 distinct dates. Historical quotes via Yahoo Finance charts, adjusted total-return proxies with contemporary share units inferred from splits. 65/91 Nasdaq removals and 34/42 S&P removals survived data and identity filters, plus 71/88 and 39/41 additions. Inadequate coverage (74.4% of removals) fails the gate. Missing is plausibly nonrandom. Exclusions include absent delisted histories, ambiguous successor identities, incomplete windows and corporate actions. No auction prints, passive AUM, predicted net weight shifts or near-miss control. Cross-index transfers may offset pressure. Benchmark QQQ/SPY itself holds affected stocks.

## Results in percentage points

Equal securities, then equal index baskets per date, then equal dates. Findings are historical simulations only. 26 usable removal dates across 15 years.

| Sample | Dates | Five-day return % | Gross excess pp | One-day excess pp | Earlier placebo pp | High minus low activity pp |
|---|---:|---:|---:|---:|---:|---:|
| Removals |26|0.652|−0.020|0.291|−0.146|0.696|
| Additions |27|−0.014|−0.610|−0.301|0.309|0.476|
| S&P removals |15|0.937|0.437|0.648|0.282|1.640|
| Nasdaq removals |15|1.158|0.094|0.086|−0.132|−0.198|
| 2011–19 |9|1.399|0.288|0.279|−1.378|0.596|
| 2020–25 |17|0.256|−0.183|0.298|0.506|0.749|

Family means differ from pooled means because coincident dates receive one vote. Matched gross removal minus addition spread +0.660 pp before borrow and two-sided costs. Median previous-session volume 6.32x baseline. Five-session net excess −0.920 pp after 90 bp excluding commissions and FX. Bootstrap 95% date interval −1.918 to +0.124 pp, year interval −2.114 to +0.319 pp. 8/26 net positive. High vs low activity sign inconsistent by family.

## Shared private account

Whole shares long only. 90 purchases on 26 active dates, 9 positive dates. Unavailable slots idle, 9 covered positions skipped by price or sizing. Return −24.66%, peak closed USD drawdown 25.26%. Frictionless rerun +0.48%, 94 purchases. Stress −30.71%, endpoint currency sensitivity −14.68%. Primary fixed FX is a modelling convention. Endpoint sensitivity uses first open and last close daily EURUSD quotes for a USD account. Model costs are assumptions, not a reconstruction of historical Saxo tariffs. No passive holding comparison or options inference. Most attractive gross first-day dislocation below friction.

From a private scratch copy run python fetch.py, python study.py START_EUR and python audit.py START_EUR substituting the private initial balance. Local price files and hashes retained privately. Decimal tolerance audit recalculated all 90 fill debits and credits and checked dates and cash. No independent reproduction. Preserve missing.csv alongside original snapshot. Public data revisions may change coverage.

## Adequacy review

- November V1/V2: retain retirement. Corrected V2 out of sample 127 picks on 70 expiry dates, negative even with favourable costs. Scope is the tested engines.
- Recovery: [day limits](../h1_day_limit_01/RESULTS.md) and [four groups](../h1_four_groups_01/RESULTS.md) fail economic gates. Overlapping windows recycle rare winners. Day bars cannot establish queue fills. Forty-seven matched setback pairs used only 27 distinct recovery controls. Archive specifications. No class-wide rejection.
- [Supplier study](../customer_supplier_01/RESULTS.md): 18 upgrades in 15 quarters. Its interval still includes the +0.50 pp hurdle. Guidance is not a forecast surprise.
- Approximate two-sided 5% size, 80% power, fixed 0.50 pp departure from zero: (2.8 × sample SD / 0.50)^2. Supplier SD 1.699 pp implies 91 independent events, IP01 SD 2.757 pp implies 239 dates. Illustrative planning values, ignoring selection, dependence and non-normal tails. They do not prove futility or prescribe sufficient sample sizes for options.
- Proposed decision: stop current screen. Revisit only with point-in-time exits and auction flow relative to liquidity across more calendars, matched near misses, fresh evaluation and commercial hurdle. No searching for a winning holding period in this sample.