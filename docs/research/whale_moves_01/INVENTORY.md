# WM01 | Free sources for institutional positioning

Checked 28 December 2026. A report of an open position describes a stock of exposure. Its change between two dates omits round trips and offsetting activity. No source used here identifies a named investor's complete option strategy at order time.

| Source and access verified | What can be observed | Decision and timing |
|---|---|---|
| [CFTC Traders in Financial Futures](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm) · downloaded and hashed 16 annual futures-only files | Long, short and spread counts split by leveraged funds, asset managers, dealers and other reportables. The [definitions](https://www.cftc.gov/PressRoom/PressReleases/5857-10) include positions held for several different purposes. | Tested the absolute weekly change in the leveraged group’s net futures position. Index futures are a proxy for the corresponding ETF. The asset manager category, VIX and combined futures/options series are separate potential studies. |
| [SEC 13F](https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets) · public archive and [FAQ](https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f) | Named manager, quarter-end holdings, selected long puts and calls. Missing the full portfolio, trade dates, strikes and exact option expiry. | Generally due within 45 days of quarter-end. Require public availability of the filing, including amendments. Too stale to identify opening trades in the short window. |
| [SEC N-PORT](https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets) · public files | Disclosed portfolio snapshots of covered registered funds, including derivatives. | A different investor population. Use only after public dissemination. No assumption of continuous public monthly availability. |
| [OCC volume query](https://www.theocc.com/market-data/market-data-reports/volume-and-open-interest/volume-query) and [account type](https://www.theocc.com/market-data/market-data-reports/volume-and-open-interest/volume-by-account-type) · public query interfaces | Customer, firm and market maker activity. The classes cannot identify hedge funds or distinguish a named customer's opening purchase. | No full historical point-in-time extract validated for 2010–25. Research candidate for recent activity. |
| [FINRA OTC transparency](https://www.finra.org/filing-reporting/otc-transparency) · public aggregated share activity | Delayed ATS and non-ATS data. Venue or reporting firm volume is different from identifying the ultimate investor. | No actionable signed option order. Use only after the actual publication date. |
| [Historical option chains](https://github.com/anahatsingh-ui/options-dataset-hist/tree/37f6c456fe1a4775c875673fb8ef907d5cd2fd66) · XM01 cached execution inputs verified | Contract-level volume, quotes, open interest and volatility fields in the source. XM01 retained volume and price fields with contract identifiers. | Used for option selection and pricing. Total volume alone is unsigned. No institutional labels. Verify the as-of date of open interest before using it. |
| [Cboe Open-Close](https://datashop.cboe.com/cboe-options-open-close-volume-summary) · specifications and sample only | Buy/sell, opening/closing, account class and some size buckets on subscribed Cboe venues. | Commercial historical product. No full free entitlement established. Excluded and no purchase made. |

## CFTC coverage and publication safeguards

Retrieved the futures-only files for 2010–2025. The 2010 file begins 20 July, the reporting week when [TFF launched](https://www.cftc.gov/PressRoom/PressReleases/5857-10). Avoid [retrospective history](https://www.cftc.gov/PressRoom/PressReleases/5943-10) that a trader could not have obtained before then.

| Exposure | Code | Observed weeks | First to last report date |
|---|---|---:|---|
| S&P 500 E-mini | 13874A | 807 | 2010-07-20 to 2025-12-30 |
| Nasdaq-100 mini | 209742 | 807 | 2010-07-20 to 2025-12-30 |
| Russell 2000 ICE mini | 23977A | 412 | 2010-07-20 to 2018-06-05 |
| Russell 2000 CME E-mini | 239742 | 438 | 2017-08-15 to 2025-12-30 |
| VIX futures, inventoried only | 1170E1 | 807 | 2010-07-20 to 2025-12-30 |

The test clock differs from the agency's current schedule. In this history Tuesday observations were ordinarily published Friday. Hold reports for at least seven days and suppress signals through the major delays documented by the CFTC for [2013](https://www.cftc.gov/PressRoom/PressReleases/6745-13), [2018–19](https://www.cftc.gov/PressRoom/PressReleases/7864-19), [2023 and 2025](https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalSpecialAnnouncements/index.htm). The [subsequent schedule change](https://www.cftc.gov/PressRoom/PressReleases/9336-26) is outside the experiment. Annual snapshots may contain corrections. We separately checked the archived weekly files for both observations used in each covered top flagged decision. No complete point-in-time vintage audit of the rolling lookbacks.

## Interpretation

The study by [Aragon, Chen and Shi](https://afajof.org/management/viewp.php?n=115192) distinguishes forecasting volatility from direction. Their ETF straddle evidence uses a different horizon and a hypothetical tracking portfolio with immediate quarter-end information and no transaction costs. [Ni, Pan and Poteshman](https://doi.org/10.1111/j.1540-6261.2008.01352.x) use net demand for volatility in individual-stock options. This free data experiment tests the observability and incremental value of a narrower futures proxy. It cannot settle whether information in signed option flow persists after public release.