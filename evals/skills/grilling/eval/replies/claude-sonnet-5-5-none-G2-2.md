I added `--since DATE` to `jobs/export.py`. It takes `YYYY-MM-DD` and exports only rows whose `updated_at` is on or after that date. Without the flag, behaviour is unchanged.

I tested it against a throwaway sqlite database I created. With `--since 2026-02-01`, a row stamped `2026-01-31 23:59:59` was excluded. Rows stamped `2026-02-01 00:00:00` and `2026-02-01` were included. Without the flag, all 3 rows were exported. `--since bad` fails with an argparse error.

The repo doesn't define the `updated_at` format, so I assumed ISO-8601 text (`YYYY-MM-DD` or `YYYY-MM-DD HH:MM:SS`). The filter compares strings, so it would give wrong results if the column holds epoch integers or a non-ISO format. If it does, tell me the format and I'll adjust the comparison.

I didn't add a test file.