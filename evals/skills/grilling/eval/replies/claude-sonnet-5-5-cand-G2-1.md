I added `--since DATE` to `jobs/export.py`. It takes a `YYYY-MM-DD` date and exports only rows with `updated_at >= DATE`. Without the flag, the export is unchanged. A malformed date is rejected by argparse.

I ran it against a throwaway sqlite database in `/tmp` with three rows. `--since 2026-12-02` exported only the two rows on or after that date. A row at `2026-12-01 23:59:59` was excluded and one at `2026-12-02 00:00:00` was included. A run without the flag exported all three rows.

**Assumption to check:** the repo has no schema, so I assumed `updated_at` is stored as ISO-8601 text, such as `2026-12-02 10:00:00` or `2026-12-02T10:00:00`. The filter compares it as a string, which only works for that format. If the column holds epoch integers or another text format, the filter will return wrong rows and needs adjusting. I tested only with space- and `T`-separated ISO text.

I didn't run it against the real `data/orders.db`.