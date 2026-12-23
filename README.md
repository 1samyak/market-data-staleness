# market-data-staleness

Audit quote timestamp age against explicit observation time and symbol freshness limits.

## Why use it

Input now, default max_age_seconds, optional symbol_overrides mapping, expected_symbols list and quotes. Uses offset-aware timestamps; flags stale, future-dated and missing symbols. Selects most recent non-future quote per instrument; future rows are still flagged. Ages are elapsed wall-clock seconds, not exchange session time: use configurable limits for market closures. Does not verify exchange entitlements or quote quality.

## Run

Python 3.11+; no dependencies or network access. Clone this repository, then run:

```bash
python market_data_staleness.py example.json
python -m unittest discover -v
```

Input is a JSON object with the fields in `example.json`. Use `-` for stdin.
Results are JSON; decimal monetary results are emitted as exact decimal strings.
Exit status: 0 no findings, 1 audit findings (inspect the `issues` array), 2 invalid input.
Import `audit(data)` for the same functionality as the CLI.

Synthetic input only; use authorized sources and verify conventions against the vendor or issuer.
This tool does not supply market data, make trades, or provide investment advice. No warranty.

## License
MIT.
