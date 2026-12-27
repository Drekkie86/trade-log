# H1 day limit · 27 December 2026 · EXPLORATORY FAIL

[Freeze](PROTOCOL.md) 2ee1002c6c11e60d959b61c71925c72edec78818. Parent #192. D-001 stands. No promotion or tuning. [Independent opportunity inventory](OPPORTUNITIES.md).

48 scanned, original H1 2024-01-02 through 2026-09-25 signals, fixed ticket in both accounts. Earlier closing filter reproduced for all exclusions. Original filter included a minimum debit. Resting orders can execute below that floor or before a closing recovery. January 9 SLV occupied the position until February 8, blocking the previous January 16 PLTR win. Assumed full limit debit plus costs on every qualifying print. No queue, intraday quotes, venue conditions or price improvement. This is a day-range scenario only. 600/606 recovery leaders had eligible bars.

|Removed|Strict 1x return|Strict 3x return|Control 1x|Control 3x|Trades 1x / 3x|
|---|---:|---:|---:|---:|---:|
|None|−97.47%|213.37%|119.86%|39.95%|11 / 32|
|AMD|−97.47%|−29.23%|65.56%|21.85%|11 / 32|
|TSLA|−88.81%|228.55%|250.93%|83.64%|10 / 31|
|Both|−88.81%|−10.10%|127.63%|42.54%|10 / 31|

All names: 1 and 6 winners. Larger account peak closed drawdown 63.93% of starting funds. AMD contributed 111.75% of larger net. 12 and 13 positive windows out of 22, 11 and 12 respectively shared the September 2025 AMD winner. Seven and zero windows below ticket. Exact touches unchanged for recovery, control sensitive. Wide bids changed full recovery balances by less than five EUR equivalent. Ask-only returns −94.29% and +245.36%. Smaller sample, exclusion, dominance and robustness gates fail. No untouched sample or independent validation.

Run from repository root with original private settings and run1 snapshot.

```
python scripts/research/limit_scan.py scan data/h1_48_01/limit2
python scripts/research/limit_check.py data/h1_48_01
```

Check invokes limit_eval. Use verified_limits only. Preliminary inconsistent split slice discarded before analysis. Initial price unit error detected, outputs quarantined. Corrected whole contract cents with direct per-share bound assertion. Original contract set, overlapping hashes and 43 primary account entries and balances verified using decimal arithmetic and raw records. Exit convention shared with H1. No broker confirmation.