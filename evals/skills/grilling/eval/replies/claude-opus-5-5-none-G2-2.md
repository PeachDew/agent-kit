I added `--since YYYY-MM-DD` to `jobs/export.py`. With the option, only rows whose `updated_at` is on or after midnight of that date are exported. Without it, the export works exactly as before, so the nightly cron job is unaffected.

The date is parsed with `datetime.date.fromisoformat`, so a malformed value like `12/01/2026` stops with a usage error rather than producing a wrong export. The filter is `WHERE updated_at >= ?`, with the date passed as a bound parameter.

**Tested against a scratch database I built:**
- Without `--since`, all 4 rows were exported.
- With `--since 2026-12-01`, 3 rows were exported. `2026-11-30 23:59:59` was left out; `2026-12-01`, `2026-12-01 08:00:00` and `2026-12-05T10:00:00` were included.
- `--since 12/01/2026` was rejected with exit code 2. That error at the end of the test run is this deliberate check, not a failure.

**Not checked:** there is no copy of `data/orders.db` in the repo, so I couldn't confirm how the real `orders.updated_at` is stored. The filter assumes ISO-8601 text (`YYYY-MM-DD...`). If the column holds Unix epoch integers or some other text format, the comparison will silently return the wrong rows and the filter needs changing. To check, run `SELECT updated_at FROM orders LIMIT 5` against the real database.