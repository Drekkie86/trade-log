# H1 universe replay · 27 December 2026

**Fragile. No promotion or trading.** [Rules](PROTOCOL.md) frozen at cc68bc20d1f09ad3a699b5cf39170528477245b9. Replay at 0aa63cc319c892b17fbf675eb1f4fba6cbbf2a35. Same archive and familiar conditions as #186. No new holdout. Full details of the owner balance, currency settings, account history and instrument-level quotes remain private.

All 48 names were evaluated. 47 signaled. 4,101 signals produced 1,184 no-contract records, 805 quality rejects, 371 cost rejects and 1,741 hypothetical qualifying entries. These overlap across 606 dates with signal-stage candidates. In the shared account, 558 dates were blocked by an existing position. Of 48 attempted dates, 39 offered competing names. Ten failed quality and three failed cost. The 35 completed positions across 20 instruments included eight winners. The primary spread-priority path finished above cash and SPY alone. One winning call contributed more than the entire net gain. Accepting otherwise eligible wide exit bids made no difference to the ending balance.

Of 10,000 random priority paths on the same history, 24.8% finished above starting cash and 72.24% ended below the minimum ticket. These measure sensitivity to name selection only. No predictive probability, causal execution benefit or evidence of sustainable income follows.

Python 3.13.15. Input digest for the private hashes.json file 5227182bc4c4bc2abddebda0c4a3fa422176405a97c770225b8a6c2e04e6f072. SPY-only reproduced 35 signals, 27 qualified opportunities and all five original sequential outcomes. Checked all primary, wide and SPY cash movements against source quotes. EOD quotes cannot verify live execution. Corporate actions beyond documented splits, FX changes and taxes remain unresolved. No independent reproduction.

Run from repository root with a fresh private output path. Private parameters JSON uses eur, usd_per_eur, cash_usd and seed (271226). Do not commit the inputs or output.

```
python -B scripts/research/h1.py scan data/replay_h1
python -B scripts/research/cash.py data/replay_h1 data/parameters.json
python -B scripts/research/audit_h1.py data/replay_h1 data/parameters.json
```
