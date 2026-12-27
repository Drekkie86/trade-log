# Survival diagnostic · 27 December 2026 · EXPLORATORY FAIL

[Freeze](SURVIVAL_PROTOCOL.md) c2a6b0ba890d1401c081229f0917955fef57ebca on #190. The all-name fill count fell, violating the joint gate. Retire this sizing proposal. Preserve the observed tail concentration as a diagnostic only. No promotion or parameter search. D-001 stands.

|Universe / rule|Terminal return|Fills|5x proceeds|Closed drawdown USD|Median rolling return|Below minimum /22|Capture /22|Positive /22|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|All original|270.35%|35|1|979|−91.46%|12|3|4|
|All capped|956.92%|24|5|651|720.88%|2|15|15|
|Ex TSLA original|−97.48%|17|0|681|−90.91%|11|2|3|
|Ex TSLA capped|907.81%|24|4|651|720.88%|2|15|15|

Only ex TSLA original depleted in full history. Wide bids changed capped returns to 957.47% and 908.36%. One AMD gain of USD 3921 exceeded the largest original gain (TSLA 1809) and represented 74.8% of capped all-name profit. Largest original ex TSLA gain was 478. Post hoc AMD exclusion before ranking returned +241.88% all others and +192.77% also excluding Tesla. In each capped universe 11 of 15 positive windows included the same AMD winner. No inference of independent replication. Cap changes timing and exposure. No matched test of signal or option mispricing. 

Run python scripts/research/survival.py data/h1_48_01 with original private inputs from repository root. Event SHA checked. Integer-cent accounting matched original replay on all 96 runs. Secondary script survival_audit.py takes the same folder and checks five large winners against stored quotes plus post hoc sensitivity. EOD quotes do not establish fills. No independent validation or unused sample. Next decision is whether a mechanism warrants a matched benchmark before any further sizing research.