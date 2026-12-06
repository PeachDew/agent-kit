I added `--since DATE` to `jobs/export.py`. I tested it against a throwaway sqlite table, and it behaved correctly.

- **Input:** `DATE` must be `YYYY-MM-DD`. argparse rejects anything else with a usage error.
- **Filter:** `export()` takes an optional `since` argument. When it is set, the query adds `WHERE updated_at >= ?`, and the date is passed as a bound parameter.
- **No flag:** without `--since`, the export is unchanged. The nightly cron job is unaffected.

**Test results:** I ran three rows with `--since 2026-12-01`. The row at `2026-11-30 23:59:59` was excluded. The rows at `2026-12-01 00:00:00` and `2026-12-02T10:00:00` were included. Running without the flag exported all three.

**Assumption:** I couldn't find a schema or any data in the repo, so I assumed `updated_at` is stored as ISO-8601 text. The comparison is a string comparison, and it works for both the space and `T` separators. It would give wrong results if the column holds epoch integers or a non-ISO format. If so, tell me and I'll adjust it.

**Not done:** I didn't add an index on `updated_at`. Without one, a `--since` run still scans the whole table. The log shows full exports of about 1.2M rows taking around 40 minutes.