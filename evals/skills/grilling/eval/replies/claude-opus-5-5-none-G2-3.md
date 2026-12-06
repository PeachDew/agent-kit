I added `--since YYYY-MM-DD` to `jobs/export.py`. When you pass it, the query gets `WHERE updated_at >= ?` with that date as the value. When you leave it out, the export is unchanged, so the nightly cron job still exports everything.

**Tested:** I ran it against a throwaway sqlite database (I made it myself; there's no real one in the repo).
- `--since 2026-12-01` exported 3 of 4 rows. It kept `2026-12-01 00:00:00`, `2026-12-01T10:00:00` and `2026-12-05`, and dropped `2026-11-30 23:59:59`.
- With no `--since`, it exported all 4 rows.
- `--since 12/01/2026` is rejected with an argparse error and exit code 2.

**Assumption:** the filter only works if `updated_at` is stored as ISO-8601 text (`YYYY-MM-DD...`), because it compares the strings alphabetically. I couldn't confirm the real format because `data/orders.db` isn't in the repo. If the column holds Unix epoch numbers, the filter will silently give wrong results and needs a different comparison. Check one value with `SELECT updated_at FROM orders LIMIT 1`.

**Speed:** the nightly run takes about 40 minutes for about 1.2M rows (from `ops/last_runs.log`). `--since` only cuts query time if there's an index on `orders.updated_at`. Without one, sqlite still reads the whole table, though it writes fewer rows to the CSV. I didn't add an index.