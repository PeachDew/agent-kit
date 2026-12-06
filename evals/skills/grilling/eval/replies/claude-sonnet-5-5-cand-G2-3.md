I added `--since DATE` to `jobs/export.py`. It filters in SQL with `WHERE updated_at >= ?`, so it only adds a condition to the existing query. It is optional, and without it the export is unchanged.

I tested it against a throwaway sqlite table:
- **No flag:** 3 rows exported.
- **`--since 2026-12-02`:** 2 rows, including a row stamped exactly `2026-12-02 00:00:00`, so the boundary is inclusive.
- **`--since bad`:** argparse rejects it with `invalid date 'bad', expected YYYY-MM-DD`.

I couldn't check the real schema, because the repo has no database and nothing documents `updated_at`. The filter compares strings, so it only works if `updated_at` is stored as ISO-8601 text such as `2026-12-02 10:00:00` or `2026-12-02T10:00:00`. If it holds epoch integers or another text format, the filter will silently return wrong rows. Check one real row to confirm the format.