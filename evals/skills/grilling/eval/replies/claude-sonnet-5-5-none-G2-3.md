I added `--since DATE` to `jobs/export.py`. It takes `YYYY-MM-DD`, rejects other formats with an argparse error, and filters with `WHERE updated_at >= ?`. Without the flag the export is unchanged.

I tested it against a throwaway sqlite table in `/tmp`. With `--since 2026-01-02` it exported the two rows from that day and skipped the one from `2026-01-01 23:59:59`. Without the flag it exported all three. I didn't run it against a real orders database, because the repo has no `data/` directory.

**Assumption:** the repo has no schema, so I assumed `updated_at` is stored as ISO 8601 text. Both `2026-01-02 00:00:00` and `2026-01-02T10:00:00` matched correctly in the test. If the column holds epoch integers or another text format, the comparison will give wrong results and needs changing.