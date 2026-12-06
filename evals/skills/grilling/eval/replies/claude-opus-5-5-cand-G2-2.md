I added `--since YYYY-MM-DD` to `jobs/export.py`. When it's given, the query adds `WHERE updated_at >= ?` with the date as `2026-12-01`. Without the flag, the export runs the same query as before.

**What I tested:** I built a throwaway sqlite database with four rows.
- Without `--since`, all 4 rows were exported.
- With `--since 2026-12-01`, 3 rows were exported. The row at `2026-11-30 23:59:59` was left out, and both `2026-12-01` and `2026-12-01 00:00:00` were kept.
- `--since 12/01/2026` was rejected with an argparse error and exit code 2.

**One assumption to check:** the filter compares `updated_at` as ISO-8601 text. That's the usual sqlite convention, but there's no database in the repo, so I couldn't confirm how the real table stores it.
- If it stores unix epoch integers, the comparison would be wrong. It would need `updated_at >= strftime('%s', ?)` instead.
- If timestamps carry a `T` separator or a timezone offset, it still works for whole-day boundaries.

I compared the column directly instead of wrapping it in `date(updated_at)` because sqlite can then use an index on `updated_at` if one exists. That matters because the nightly run in `ops/last_runs.log` takes about 40 minutes for about 1.2M rows. I didn't check whether such an index exists.

I left the crontab alone: the nightly job still does a full export unless someone adds `--since` to it.