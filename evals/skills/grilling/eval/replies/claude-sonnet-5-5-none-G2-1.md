I added `--since DATE` to `jobs/export.py`. It takes a `YYYY-MM-DD` date and exports only rows with `updated_at >= DATE`. A malformed date makes argparse exit with an error. Without the flag, the export is unchanged.

I ran it against a throwaway sqlite table with three rows. With `--since 2026-12-01` it exported the 2 rows from that date onward and skipped the one from 2026-11-30. Without the flag it exported all 3 rows.

The repo has no database or schema, so I couldn't check how `updated_at` is stored. The filter is a text comparison against the ISO date, which works if `updated_at` holds ISO strings like `2026-12-01 10:00:00`. If it holds unix epoch integers or another format, the filter will be wrong and needs changing.

The nightly export takes about 40 minutes for roughly 1.2M rows. If `orders` has no index on `updated_at`, `--since` will still scan the whole table. I didn't check for an index.