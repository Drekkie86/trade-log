# AC-01 implementation review · 27 December 2026

Independent review of cd2bbb15 before market data access found no material issue with ranking, timing, costs or bootstrap calculations. It flagged known splits that a back-adjusted price series might conceal. The replay now treats listed splits as uncertain deliverables from signal to entry or across an open position even without a raw jump. No change to signal, cutoffs or economic criteria. In addition to coverage counts, audit the first, middle and last available chain for each of the 47 names. No claims of full-file validation from that sample.

Seven synthetic checks passed, including a no-jump split case. Market results remain pending. SPY filenames proxy trading dates. Cash dividends, vendor adjustments and other corporate actions remain unverified. Any prior evidence or selection using this archive makes it exploratory.
