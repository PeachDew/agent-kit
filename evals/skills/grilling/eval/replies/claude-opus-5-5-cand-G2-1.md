I added `--since YYYY-MM-DD` to `jobs/export.py`. With it, the query adds `WHERE updated_at >= ?`. Without it, the export works exactly as before. A badly formatted date makes argparse exit with an error before the script touches the database.

I tested it against a throwaway sqlite database with three rows:
- `--since 2026-12-01` exported the two rows updated on or after Dec 1. It handled both the `2026-12-01 00:00:00` and the `2026-12-02T10:00:00` formats, and left out `2026-11-30 23:59:59`.
- With no `--since`, all 3 rows were exported.
- `--since 12/01/2026` was rejected with `invalid fromisoformat value`.

**Check before using this on the real data:** the filter only works if `updated_at` is stored as ISO-8601 text. The real database (`data/orders.db`) isn't in the repo, so I couldn't confirm that. If the column holds Unix epoch numbers, the filter will silently give wrong results and needs a different comparison. You can check with `SELECT updated_at FROM orders LIMIT 3`.

I didn't change `ops/crontab.txt`, so the nightly job still exports the full table. `ops/last_runs.log` shows those runs taking about 40 minutes for about 1.2M rows. If you want the nightly job to be incremental, that's a separate change to the cron entry. It may also be worth an index on `updated_at`.

Nothing is committed.