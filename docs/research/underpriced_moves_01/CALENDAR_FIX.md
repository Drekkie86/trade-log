# XM01 calendar correction before returns

27 December 2026. First screen 7f804a9 flagged 28 top dates and reported 25 missing snapshots. It exposed a retrieval bug before any exit or trading returns were calculated. Some January contracts have December signal dates. The first reduction kept monthly expirations only in the quote year and the first forecast read only one calendar file.

Retain the initial [screen](screen.csv) and [code](forecast.py) unchanged. Supplement the December snapshots for the previous-year signals, including entry when applicable. Read the correct quote year for each date. Use identical dates, economic rules, ranking and pricing gates. Seal an amended complete screen before measuring outcomes. A month without coverage, including the end of 2025, cannot be invented. Flag such missing exits, keep the frozen provisional charge and report whether it affects the primary cash path.
