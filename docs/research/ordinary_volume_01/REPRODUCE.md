# OV01 | Reproduction and missing scope

28 December 2026. Start with PR #206 at afa817861cb52b7c1723736c8eb871d660d7f2c8, stacked over the existing research series. Policy branch docs/christiania-mission-control #185 inspected at 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f. Its original 4ad990faf7cfa0bd6184ce192cc423a48ca7016f reference differs from SO01's last observed christiania-one-pipeline checkout fb72f2e8758db41211f21c48f1428e9e5a56f1bc. The latter could not be re-confirmed this turn. No swap to main. Code through 9d4779991fa8a84d0dda469d08c5e475b215dbb5. All data and spent amounts stay private.

## Files in private working directory

- SO01 calendar.csv, priors.csv, 1m.csv and SEALED.sha256, plus IF01 days.txt (856 dates in YYYYMMDD separated by spaces). Use the private ECB historical zip from SC01 as fx.zip. Copy days.txt to christiania_sc01_sessions.txt for the public initialization. Use sc01_core.py from the parent [SC01](../signal_c_stocks_01/sc01_core.py) on PYTHONPATH. Verify the pinned hashes in code. The SO01 calendar is a derived price comparison table and already contains historical outcomes, which were known when this test was requested.
- [Cboe daily C1 class data](https://www.cboe.com/us/options/market_statistics/historical_data/download/class/?reportType=volume&volumeType=sum&volumeAggType=daily&symbolType=osiRoot&symbol=SPY&startDate=2023-04-01&endDate=2026-11-06&exchanges=CBOE) saved as c1.csv. Calendar checks include prehistory. Only the combined class total is given. The 13:16 [Open-Close sample](https://datashop.cboe.com/cboe-options-open-close-volume-summary) has no populated aggregate field, so verify all 17 buy volume columns equal all 17 sell volume columns when summed by side. Counting one side avoids duplication and preserves ranks. The single day comparison uses the [prior SO01](../signed_opening_01/RESULTS.md) entry validity from private panel row 329.
- [Public SPY chains](https://github.com/anahatsingh-ui/options-dataset-hist/tree/main/spy), yearly options_2023.parquet through options_2025.parquet and underlying_prices.parquet. SHA-256 by year 5f80be7ffa3b855525ac4dc2b055fd44790438f200f3e2ac58a8ec62e537b520, d9bf7c14b5bfb01cf03bc413773d30eee14026afc377e2daf3d0691a92a0b38d, 77def9302fec018a926b270841a6507bfd69a5e46b3680fbb78267f73efb611e. Underlying 847e60a441eb10969d87cd4a6da604257b782d9076168f68d5730b84096c79db. Use only SPY puts. Last complete exit 12 December 2025. No timestamp of actual quote receipt. Active checks in the public panel use volume only.
- [Stratix](https://www.kaggle.com/datasets/nolancochrantrading/stratix-options-spy) spy_chains.parquet, manifest and hashes in [coverage supplement](COVERAGE.md). Volume only, distinguish 2025-12-15 source change to [aggregated minute trades](https://huggingface.co/datasets/Drece/historical-market-data). Do not use partial Dolt fallback. Check stock closes with [Yahoo Finance](https://query2.finance.yahoo.com/v8/finance/chart/SPY?range=5y&interval=1d) as y2.json and [Stock Analysis](https://api.stockanalysis.com/api/symbol/e/SPY/history?range=5Y) as stk.json. Both agree for all 152 prior sessions to the cent. Use date-pinned snapshots for rolling endpoints. The final comparator strike is implied by the cent close and SO01 ratio error but its activity remains unknown. No distribution of raw data.

## Runs

From a clean private folder with copies of the scripts and pinned SC01 dependency, Python 3.12 with pandas, NumPy and pyarrow. START_EUR is the private stake. Verify [selection seals](PICKS.sha256) before linking.

```bash
python venue.py
python volume.py . public
sha256sum -c PICKS.sha256
python volume.py . public link c16b4dddd7078d15002324fd3d4b710c36606b082af68a96d3cf01c997dd67d5
python broad.py
python cash.py "$START_EUR"
python bounds.py "$START_EUR"
python check.py "$START_EUR"
```

cash.py uses 10,000 circular four-week draws with seed 280126. Keep the 152-date calendar, treating weeks outside the public coverage as absent rather than zero. Calendar bounds enumerate feasible balances if the unconstrained loss floor cannot guarantee funding. Output files include ledger.csv, summary.csv, paired.csv and bounds.csv. The broad reconstruction and public join are hash-checked. check.py independently recalculates the C1 percentile, compares 464 quoted cash flows with source data in decimal arithmetic and reconciles 2,934 decisions across 22 isolated paths, including alternatives. Same author, no external validation. Only research scripts tested, no engine tests or trading actions.

## Pending original primary

On the computer with the existing data/backtest_cache, verify branch, commit and SC01 copy. Run volume.py with the existing SO01 private folder (holding so01_calendar.csv and christiania_xm01_fx.zip) as first argument from the cache repository root, no public switch. Inspect coverage, record a seal for ov01_cache_picks.csv, then run volume.py again with the same folder and arguments link followed by that exact checksum. Copy the resulting ov01_cache_linked.csv and ov01_cache_puts.csv to an isolated copy of the analysis folder and rerun cash.py with the same stake. Inspect coverage before interpretation. Require the previous PR results to be unchanged. The cache extraction branch has not been run or tested on live files. Do not treat it as complete. No new data entitlement is assumed.