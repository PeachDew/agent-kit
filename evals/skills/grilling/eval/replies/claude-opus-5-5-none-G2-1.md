I added `--since YYYY-MM-DD` to `jobs/export.py`. With the flag, the query gets `WHERE updated_at >= ?`, so only rows updated on or after that date are exported. Without it, the export is the same as before, so the existing cron job doesn't change.

I tested it on a throwaway sqlite database with four rows:
- `--since 2026-12-01` exported the 3 rows dated 2026-12-01 or later, in the forms `2026-12-01`, `2026-12-01 00:00:00` and `2026-12-02T10:00:00`. It left out the row at `2026-11-30 23:59:59`.
- Without `--since`, all 4 rows were exported.
- `--since 12/01/2026` was rejected with a usage error (exit code 2), which is the intended response to a bad date.

**Not verified against the real data:** the filter only works if `updated_at` is stored as ISO-8601 text. I couldn't check this because the real database (`data/orders.db`) isn't in the repo. If the column holds Unix epoch numbers or another date format, the comparison will silently return wrong rows, and the query would need changing to match.

If you plan to use `--since` to speed up the nightly run (currently about 40 minutes for 1.2M rows), it needs an index on `orders.updated_at`. I didn't check whether one exists.