# AC-01 historical replay · 27 December 2026

**Reject for prioritization. Evidence quality insufficient. NO TRADE.** [Frozen design](PROTOCOL.md) 5af3dc4590f3a72233a63a715f08c95514881c00, implementation a3461d5cf4b1f9acc6fe308e72768287e3dca66a, Python 3.13.15. Prior discovery universe, no unused holdout or independent reproduction.

47 non-SPY names had 856 closes each and no conflicts. 43 had 856 nonempty chain files, four had 855. All 141 sampled chains parsed. The 15 ETFs were inventory only. Across 32 stocks, 160 records lacked sufficient history, seven lacked a pair, 118 failed entry and 771 filled. All required chain reads succeeded. The 28 ranked cohorts ran from June 2024 through September 2026.

Mean net returns per monthly cohort, equal weights and no-fill cash. Q5 is the highest autocorrelation group. These are separate comparisons, not compounded account returns.

| Group | 252 log | 132 simple | Primary filled / ranked | Primary calls | Primary puts |
|---|---:|---:|---:|---:|---:|
| Q1 | −9.96% | −7.75% | 168/194 | −1.54% | −18.55% |
| Q2 | −2.61% | −6.54% | 156/168 | 21.78% | −18.35% |
| Q3 | 2.23% | 5.01% | 172/193 | 33.46% | −34.23% |
| Q4 | −4.48% | −9.02% | 141/168 | 14.53% | −19.93% |
| Q5 | −9.62% | −7.63% | 134/166 | −5.40% | −15.66% |

Primary Q5 minus Q1 +0.33 percentage points, 95% quarter bootstrap −14.07 to +11.11 points. Q5 absolute interval −17.18% to −2.02%. All names −4.85%. Filled-only gap −1.23 points. Leave-quarter-out gaps −2.37 to +2.99 points, leave-ticker-out −1.65 to +6.53. Q5 averaged −11.53%, −14.25% and −1.98% by signal year. Secondary gap +0.12 points, interval −12.79 to +12.17. Neither sort increased monotonically.

Primary Q5 had 172 valid exit legs, 35 zero bids, 59 wide and two unresolved. Nonzero uncertain exit rates exceeded 10% in both extremes (22.8% Q5, 19.9% Q1). Zero recovery is conservative and may bias the contrast. Q5 gross expiry vs midpoint +2.23% on 133 available proxies differs in timing, pricing and coverage from the main replay. Mean underlying absolute move 7.58% vs premium 7.50% of spot. Stressed Q5 −10.48%. One standard pair per fill required a median $1,726 debit and up to $29,276 simultaneous open debits across cohorts. Aggregate Q5 net −$47,875 on $278,800 cumulative purchases. 50 winning pairs, eight at least doubled. No assumed owner budget. Overlapping positions, unverified fills, corporate actions and dividends limit interpretation.

Seven synthetic checks passed. Recomputed all ten quintile means and reconciled net dollars to returns for all filled records. Private artifacts under data/ac01_cash_run/run1. Input manifest SHA-256 8ea60565e8076cd10b7a594868c60c4f1da2f91ceef39d644933a95858f7cb2e. No live activity or provider requests. Recommend archival.
