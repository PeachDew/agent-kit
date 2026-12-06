I added `--since DATE` to `jobs/export.py`. It takes `YYYY-MM-DD` and exports only rows where `updated_at >= DATE`. Without the flag, the export is unchanged.

I tested it against a throwaway sqlite table with three rows. With no filter it exported 3 rows. With `--since 2026-12-01` it exported 2, and the row stamped `2026-11-30 23:59:59` was excluded. A malformed date such as `12/01` is rejected with an argparse error. I did not run it against the real `data/orders.db`.

**Assumption:** the filter compares `updated_at` as a string against the ISO date. That works only if the column holds ISO-8601 text, such as `2026-12-01 00:00:00` or `2026-12-01T10:00:00`. The repo has no schema, so I couldn't confirm the format. If the column holds epoch integers or another text format, the filter will give wrong results, so check this before relying on it.

I did not change the crontab. The nightly job still runs a full export, and `--since` only applies when passed.