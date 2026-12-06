I added `--since YYYY-MM-DD` to `jobs/export.py`. It's optional, so the nightly cron job runs exactly as before. When you pass it, the export only includes rows whose `updated_at` is on or after that date.

I tested it against a throwaway sqlite database with three rows:
- **No flag:** all 3 rows were exported.
- **`--since 2026-12-05`:** the rows stamped `2026-12-05 00:00:00` and `2026-12-06 10:00:00` were exported. The one stamped `2026-12-04 23:59:59` was left out.
- **`--since 12/05/2026`:** rejected with a usage error and exit code 2.

I couldn't check one thing. There's no copy of the real database in the repo, so I don't know how `updated_at` is stored. The filter compares `updated_at` as text, which only works if the dates are stored as ISO 8601 text (like `2026-12-05 ...`). If they're stored as Unix timestamps, or as text in some other format, the filter will return wrong rows without any error. The assumption is noted in the function's docstring.

If `orders` has no index on `updated_at`, sqlite still has to scan the whole table when `--since` is used. That's about 1.2M rows, according to `ops/last_runs.log`. The CSV will be smaller, but the run may not get much faster.