# SC01 reproduction and handover

Governance read on docs/christiania-mission-control #185 at 3577ee55bafc7425fc3e61fdaaf74b4b1635b96f. Current research parent research/options-activity-01 #203 at 6cb974d29ad2be156103eaf47a2d9fee3fdafb12. The local christiania-one-pipeline checkout remained fb72f2e8758db41211f21c48f1428e9e5a56f1bc, different from recorded baseline 4ad990faf7cfa0bd6184ce192cc423a48ca7016f. No engine imports, merges, purchases, broker or operational changes. Scope is the approved historical stock backtest. Code through 023a0934c534384b5d641d77079fc5a66f2462c2.

Use separate private locations for the primary and historical comparison. No raw chains in Git. From the project root holding the existing option_eod and stock_eod trees under data/backtest_cache, run the scripts here in order. Set HERE to the absolute script directory. Put the pinned XM01 ECB archive in PRIVATE as christiania_xm01_fx.zip. Use the private owner-supplied starting cash for the final positional argument where indicated. This value and the ledger are not public. First run used Python 3.13.15, NumPy 2.5.3, pandas 2.3.3. Compare SEALED.sha256 before proceeding to outcomes.

```bash
python "$HERE/sc01_signal.py" "$PRIVATE"
python "$HERE/sc01_link.py" "$PRIVATE" eddcbff5c66f72dfa9121d866de5d802fab6c0d0e3e8b856c1699473e7028b3d
python "$HERE/sc01_cash.py" "$PRIVATE" 7439b5ef6ab48a44a3b4b98978f5357f4aaca80022d5a7f377e633bfa69f7640 "$START_EUR"
python "$HERE/sc01_verify.py" "$PRIVATE"
python "$HERE/sc01_audit.py" "$PRIVATE"
python "$HERE/sc01_path.py" "$PRIVATE"
python "$HERE/pack.py" "$PRIVATE"
```

The first three programs reproduced the sealed signals, outcomes, accounts and ledger byte for byte. Second raw implementation rechecked eligibility on 5,632 combinations and statuses on 2,899 forecasts. Separate rechecks covered ranks, underlying dates, strikes, raw credited bids and asks, decimal FX calculations on 648 pairs and the price filter. Outcome digest 7439b5ef6ab48a44a3b4b98978f5357f4aaca80022d5a7f377e633bfa69f7640. Linked input inventory SHA256 6fbc544bf2004522bd4619d235aa2bb590e1cf8a3565f7d2f65adc1a29ba6736. Daily marks are not order-book replay. Only a separate reviewer can sign off independently.

For analytical checks use private staging ANALYSIS. Copy the three derived CSVs from PRIVATE with the following names in ANALYSIS. Keep christiania_sc01_analysis.csv unchanged. Rename copies of christiania_sc01_accounts.csv and christiania_sc01_ledger.csv to accounts.csv and ledger.csv. Verify analysis digest 69ffcf0c47a5c8acf06fbd7444440fb67811b814e40bb8d4e501ed4121dfd628. The pack step's text files are optional transport copies. Use the pinned inventory and stored SEC data where available. To rebuild with [public SEC submissions](https://www.sec.gov/search-filings/edgar-application-programming-interfaces), respect SEC access limits and user-agent requirements. The filing dates may be revised. Verify 32 tickers, 453 distinct company-date Item 2.02 observations, no failures, UTF-8 LF events.txt digest 5d23e76a07d87a73d45465d3b2af94bab8744b3bbb61327da0fef57e03a9a2d4. Second environment used Python 3.12, pandas 2.2.3, NumPy 2.3.5 and SciPy.

```bash
python "$HERE/events.py" "$ANALYSIS" > "$ANALYSIS/events.txt"
python "$HERE/sc01_stats.py" "$ANALYSIS"
python "$HERE/sc01_challenge.py" "$ANALYSIS" "$START_EUR"
```

Resample all stocks together over circular eight-Friday blocks, retaining empty periods, 10,000 draws seed 185. For 95% and secondary 97.5% percentile limits exclude draws missing a group. None omitted for main stock comparisons. Stock-week fixed effects in the challenge are additive issuer and target-week dummies. A second account implementation in the analysis environment reconciled the five paths, skips, final balances and drawdowns at the specified capital. Random selection used the existing priority order as input ordering.

For the separate public extension, populate PUB with [AAPL](https://www.kaggle.com/datasets/kylegraupe/aapl-options-data-2016-2020), [TSLA](https://www.kaggle.com/datasets/kylegraupe/tsla-daily-eod-options-quotes-2019-2022), [NVDA](https://www.kaggle.com/datasets/kylegraupe/nvda-daily-option-chains-q1-2020-to-q4-2022) archives as TICKER.zip, plus the same ECB input as fx.zip. Public archive hashes are checked by public_input.py. Do not mix the two working directories.

```bash
python "$HERE/public_input.py" "$PUB"
python "$HERE/public_calendar.py" "$PUB"
python "$HERE/sc01_signal.py" "$PUB" public
python "$HERE/sc01_link.py" "$PUB" 7964e6657509179d66f8c263a4ace08c888f76bbf9fe9a8843d22f489ca85279 public
python "$HERE/sc01_cash.py" "$PUB" 8dba39b0f1c18822700f20202a132bc4f20be73f2fe5ad55ad39c5b7c70ad118 "$START_EUR" public
python "$HERE/sc01_stats.py" "$PUB" public
```

The external parser is separate and the classification and replay functions are shared. Public CSV sizes are parsed bid then ask, blanks are treated as zero. Ambiguous historic dates, volumes and sparse records limit interpretation. Public 13-week sensitivity omitted two undefined draws. No outside review or untouched holdout claim. [Results and next decision](RESULTS.md).