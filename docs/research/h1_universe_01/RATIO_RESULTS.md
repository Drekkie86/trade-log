# Recovery relative to required move · EXPLORATORY FAIL

27 December 2026. Frozen at 227a84801522cb31d183f1ed742902dd6bf71148 before scoring. See [protocol](RATIO_PROTOCOL.md). D-001 stands. Reject this ranking. The design review preceded the freeze. Independent replication remains outstanding.

Both shared accounts fell below minimum cost by 21 November 2024 after 11 trades with one winner (GOOGL +381 USD). Closed peak drawdown was 573 USD each. All names lost 97.48%, worse than spread priority. Excluding TSLA lost 94.93%, marginally better than spread priority. The June 21 Tesla candidate ranked seventh of eight while HD occupied the account. The only primary path substitution was February TSLA versus INTC.

Crediting wide exit bids changed returns to +193.50% and −93.46% respectively (34 and 12 trades). The October 18 TSLA gain of 2511 USD exceeded the entire net gain. It was the only eligible candidate that day. Earlier exit proceeds changed affordability. Wide quotes are uncertain and a zero recovery is a stress convention. Neither establishes tradable returns.

## Contested entry dates

Equal-weight USD per attempt, no account constraint, missed fills zero. Parentheses give paired quarter bootstrap 95% intervals for ratio minus comparator. Only 11 quarters, reused sample.

|Universe|Changed / contested|Ratio|Spread|Uniform|
|---|---:|---:|---:|---:|
|All|315/491|31.19|61.88 (−79.81 to 9.62)|56.01 (−64.23 to 5.52)|
|Ex TSLA|304/484|32.62|54.30 (−79.29 to 34.33)|53.33 (−60.99 to 9.87)|

Fill rates in ratio, spread, uniform order were 63.54%, 76.17%, 59.66% and 63.02%, 74.38%, 58.31%. Mean hurdle fell from 14.17% to 12.30% and 12.51% to 11.74%. Mean DTE fell from 29.71 to 29.26 and 29.76 to 29.32. No interval cleared zero.

From repository root using the original private H1 snapshot and parameters, run with a fresh output directory.

```
python scripts/research/ratio.py score data/h1_48_01/run1 data/h1_48_01/ratio1
python scripts/research/ratio_eval.py data/h1_48_01/ratio1 data/h1_48_01/parameters.json
```

Verified frozen input hashes, 2917 scores, original outcomes, non-overlap and affordability. A separate integer-cent replay checked selected asks and credited bids against local chains and reproduced four terminal values. Private ledgers remain local. No new holdout or broker fills.