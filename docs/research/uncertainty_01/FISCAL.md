# U01 appendix | actual enactments and delayed resolution

27 December 2026. A separate exploratory replication defined after U01, including cash results, before extracting these specific windows. Data overlap and broad period knowledge prevent confirmation. Preserve the three main families unchanged.

From [CRS funding gaps table 1](https://www.everycrsreport.com/reports/RS20348.html), include every full-day US federal funding lapse from SPY inception through 2025, regardless of length. Onset is first unfunded day. From [CRS debt suspensions table 2](https://www.everycrsreport.com/reports/IN11829.html) include every extraordinary-measures onset listed, aggregating 2021 until the final December restoration per the table footnote. Add the [2023 Treasury onset](https://home.treasury.gov/news/press-releases/jy1196), absent from table 2 after a dollar increase, and include the [2025 increase](https://www.everycrsreport.com/reports/IN10837.html). Do not count the October 2021 stopgap as independent. These are deadlines resolved by statute. They cannot identify a US default counterfactual. This screen misses anticipated resolutions that prevented lapses altogether.

```csv
kind,start,law
funding,1995-11-14,1995-11-19
funding,1995-12-16,1996-01-06
funding,2013-10-01,2013-10-17
funding,2018-01-20,2018-01-22
funding,2018-12-22,2019-01-25
funding,2025-10-01,2025-11-12
debt,2012-12-31,2013-02-04
debt,2013-05-20,2013-10-17
debt,2014-02-10,2014-02-15
debt,2015-03-16,2015-11-02
debt,2017-03-16,2017-09-08
debt,2017-12-11,2018-02-09
debt,2019-03-04,2019-08-02
debt,2021-08-02,2021-12-16
debt,2023-01-19,2023-06-03
debt,2025-01-21,2025-07-04
```

Record whether each episode resolves by the 20th trading session after onset (later is a failed timing forecast). Measure SPY and call outcomes for all mature resolutions including delayed ones. Roll both dates forward to a trading day. Pool identical signal dates once. Use U01 next close, 20 sessions, same option rules, same control date algorithm treating all enactments as one family. Separate onset and resolution cash paths. Compare to the 3-family wallet after adding enactments as a sensitivity (tie order after the original three). No new gate, never imply that correctly anticipating a signed bill was feasible. Count negative underlying reactions even after favourable news.

## Data-quality diagnostics

The main exit screen failed for eight pooled trades. Separately check all original picks with same-day bid ignoring exit size, spread and volume only where a noncrossed market exists, and a distinct intrinsic-only proxy on exit day for those eight. Neither is evidence of execution. Report the cost and risks of waiting. For the Fed permutation result show within-year contrast, number of informative years, and whether any one year dominates. No threshold changes.
