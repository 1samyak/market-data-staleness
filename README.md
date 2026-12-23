# Market Data Staleness

A quote can look valid but be too old for the decision you're making. This tool compares the feed's timestamps with an explicit observation time, so replaying yesterday's audit gives the same result.

```bash
python market_data_staleness.py example.json
# Exit 1: the example intentionally contains stale and missing data.
```

At 09:02 UTC, the sample's age limit is 60 seconds:

| Symbol | Age | Result |
|---|---:|---|
| A | 60 seconds | Within limit |
| B | 120 seconds | Stale |
| C | — | Missing |

For each symbol the most recent nonfuture quote is selected. Future-dated rows are flagged independently. The report can also identify symbols that never arrived.

Supply `now`, `max_age_seconds` and a list of `quotes` containing symbols and offset-aware timestamps. `expected_symbols` and per-symbol `symbol_overrides` are optional. See [example.json](example.json).

Ages are elapsed time, not exchange-session time. Choose different limits during closures, and remember that freshness doesn't prove the price is correct, executable or properly licensed.

Python 3.11+ with no external packages. Use `-` to pipe JSON or call `audit(data)`. Exit 0: clean; 1: findings; 2: invalid input.

```bash
python -m unittest discover -v
```

MIT license.
