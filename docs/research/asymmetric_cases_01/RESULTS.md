# AS01 | Do cash references in published long ideas select outsized gains?
28 December 2026. **No advancement. Underpowered, exploratory, historical price holdout only.** [Protocol](PROTOCOL.md) 6bf5fb5e6daae0a54084a922c7000b6c9d57dfc7 predates later case price downloads. [Case register](book.md) includes all exclusions. G0 / D-001 unchanged.

## Why this proxy
Schwager's Hedge Fund Market Wizards ch 7 describes Mai working through Capital One securitization income, then waiting for cheaper calls. A viable business and a sufficiently cheap contract are different conditions. Development contrasts include CDK recurring revenue (+41%), MGM debt reduction (+28%), AXL cash (+22%) and ARO's need for a sponsor (−94%). The test uses mentions of financial support as an intentionally cheap screen. No assessment of actual cash runway, conditional valuations, implied distribution or investor performance. The register covers potential asymmetric ideas and ordinary long controls, with no universal documented bear and bull pair. It cannot establish the return to Mai's process.

## Evidence
44 development ideas, 33 priced. Eight tagged averaged +14.1% USD and 25 others +2.7%. Neither of the two gains of at least 50% was tagged. 52 later candidates, seven excluded, one unresolved exit in ordinary controls. Among 44 complete cases 11 tagged averaged +19.4% versus +18.0% for the other 33. At least 50% gains were 2/11 versus 8/33. Cases are clustered.

|Entry March|Screen|All eligible|SPY reset yearly|
|---|---:|---:|---:|
|2019|13.7%|−12.4%|−5.8%|
|2020|63.8%|88.3%|43.9%|
|2021|1.0%|−4.9%|20.4%|
|2022|cash|−13.3%|−7.1%|
|2023|10.4%|86.0%|28.7%|
|2024|−23.0%|−21.4%|7.0%|
|2025|−2.6%|−15.8% to -3.6%|9.3%|

Seven years through March 2026. Fixed-cost outputs conditional on the private starting balance. Screen +55.76%, SPY +128.16%, all +67.32% to +91.51%, cash flat. Monthly screen drawdown 48.89% versus 18.71% SPY. Mean paired annual spread −6.16 to −7.90 percentage points. Four of seven annual wins, one-sided sign p=.50 assuming independent symmetric signs. Six active years, only 11/20 minimum entries. Twice-cost screen +42.11% vs SPY +108.16%. No exit or parameter optimisation. No orders, taxes, financing, official quote evidence, independent reproduction or option return.

## What broke
- [Columbia source archive](https://business.columbia.edu/heilbrunn/resources/graham-and-doddsville-newsletter) Winter 2019 p13 lists Nordstrom originally at 64.30 with 94 target. March 2020 to 2021 was 15.34 to 37.87. The delayed rebound and pitch conclusions differ. Post-hoc keep cash for the March 2020 cohort and terminal return falls to roughly −5% before accounting for fixed-fee path differences.
- Spring 2023 p18 Simpson Manufacturing's bull/base economics need revaluation at entry. The 190 base valuation for 2025 was below the 205.18 delayed entry. Fall 2018 Qorvo p20 described 60 and 150 scenarios. Entry 71.73, exit 80.63. These are spot checks. The fixed delay can buy expired theses.
- [Secondary archive](https://lab.kudithipudi.org/value-investing/) uses retrospective summaries. LYV 2016 even refers to a later pandemic. Names and some metadata known before freeze. No causal, fully unseen or point-in-time claim. Excluded missing listings include tagged FDC. Stock proxies allow fractional amounts, annual rotations at simultaneous closes and adjusted returns including distributions. No execution proof. 
- [Enstar settlement](https://www.sec.gov/Archives/edgar/data/1363829/000110465925065337/tm2519642d2_ex99-1.htm) at 338 and Nuance at 56 held as USD until exit give all +90.46% as a diagnostic. Frozen missing scenarios stand.

## Reproduction and handover
Split code in protocol as directed. Use pandas, numpy, curl, inputs/ with p1.json through p15.json, the [ECB historical zip](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip) as fx.zip and fetch('SPY') from inventory.py. Check SHA256SUMS against original snapshots as dynamic sources change. Run python replay.py BUDGET then python audit.py BUDGET with private EUR amount outside Git. Sanity tests cover counts, unique issuers and cash recomputation at both cost settings. Reproduction requires equivalent inputs. 01/02 work stacked on OV01 4b970ce. 03 should independently reconstruct original publication dates, stated scenarios, expiry and actual option quotes on fresh cases if commissioned. No further spend justified.