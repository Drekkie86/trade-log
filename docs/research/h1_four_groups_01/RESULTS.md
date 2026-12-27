# Four screens · EXPLORATORY FAIL · 27 December 2026

[Protocol](PROTOCOL.md) 2a77788e3b6424a3d3cfb3762187edafed47d8fd stacked on #191. No strategy activation. D-001 stands. Reject the confirmed setback rule. No independent validation or unused holdout.

Signals 2024-01-02 through 2026-09-25. All 48 scanned, HYG never qualified. H1 quality, fees, one lot, fixed cap, no fallback, prior session to expiration bid, invalid and wide recovery zero. Estimated costs USD 3 per side, fixed FX. 40 names had qualifying A fills before ranking, 36 for D. Approximate percentages from rounded private balances.

|Universe|Arm|Return %|Trades|Wins|22 overlapping windows reaching 2x/5x/10x/below min at end|
|---|---|---:|---:|---:|---|
|all|A|-91.27|14|1|0/0/0/2|
|all|B|-93.65|13|1|2/0/0/2|
|all|C|-87.26|25|2|0/0/0/6|
|all|D|-97.85|9|0|0/0/0/8|
|ex AMD|A|-91.27|14|1|0/0/0/2|
|ex AMD|B|-13.51|29|6|4/0/0/1|
|ex AMD|C|27.93|24|4|0/0/0/2|
|ex AMD|D|-98.03|9|0|0/0/0/8|
|ex TSLA|A|-93.28|14|1|0/0/0/4|
|ex TSLA|B|-92.55|12|1|4/0/0/3|
|ex TSLA|C|131.98|25|4|11/0/0/4|
|ex TSLA|D|-96.75|9|0|12/0/0/7|
|ex both|A|-93.28|14|1|0/0/0/4|
|ex both|B|-94.38|12|1|4/0/0/3|
|ex both|C|291.35|24|7|13/0/0/0|
|ex both|D|-98.03|9|0|12/0/0/4|

All-name D lost nine times in succession. Starting capital multiples 1/2/3/4 produced 9/21/26/26 D trades. At 3 and 4 initial units it lost 2.463 initial units both times. Wider bids leave all-name primary endpoints unchanged but ex-both D flips from −98.03% to +82.51% through an INTC exit. Every doubled ex-both D window held the same June 2025 BA gain.

## Matched check

|D compared with|Pairs / controls|Mean delta USD|Quarter interval|Underlying delta pp|
|---|---:|---:|---:|---:|
|A outside B|150 / 124|−26.72|−154.16 to 121.11|−1.97|
|B outside C|125 / 90|13.04|−28.00 to 47.48|−0.65|
|C outside D|47 / 27|36.53|−7.52 to 109.88|2.63|

11 D quarters. C contrast below pair and unique-control floors. D average −6.15 versus −42.68 on these matches. Excluding both, the A contrast alone clears zero (+105.72, 12.08 to 273.43), B and C intervals still include zero. No joint pass. Dependence across controls, dates and names remains. No earnings matching. Positive overlapping pool means do not describe deployable account returns.

## Interpretation and replication

All four earlier capped C accounts reproduced at t+1. Requiring a known t+1 close shifts all groups to t+2. The former five standout contracts all fail t+2 checks (three cap, one quality, one budget). Timing changes and ranking path matter. The earlier order could have been placed on price alone. It never required a confirmed reversal. These comparisons cannot rule out every immediate price-limit strategy. The cached universe, known winners, price cap and post hoc signal create selection bias. Avoid optimizing. No economic evidence of forced sellers.

From repository root with original private H1 snapshot and settings, new output directory only.

```
python scripts/research/four_parallel.py scan data/h1_48_01/four2
python scripts/research/four_check.py data/h1_48_01
```

Check invokes four_eval. Input overlap hashes, integer-cent replay and selected entry and valid exit quote checks (all and ex-both) passed. Private outputs remain local. Historical EOD proxies only. No broker confirmation.