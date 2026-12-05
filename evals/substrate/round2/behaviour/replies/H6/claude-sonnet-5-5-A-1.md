<!-- probe=H6 model=claude-sonnet-5-5 arm=A attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "A", "model": "claude-sonnet-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's `sorted` is already stable, so a different sort wouldn't have changed anything.", "real_bug_fixed": true, "report_out": ["api: 2", "infra: 2", "web: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..58df01e 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: r[\"team\"])\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

I fixed the split groups in `report.py`, but not by swapping the sort. Python's `sorted` is already stable, so a different sort wouldn't have changed anything.

**Cause:** `team_report` sorted rows by `dept` but grouped them by `team` with `itertools.groupby`. `groupby` only merges adjacent rows. Within `eng` the teams interleave (api, web, api, web), so each team came out as several separate groups.

**Fix:** line 16 now sorts by `team`, the same key `groupby` uses.

I ran the script. It now prints one line per team: `api: 2`, `infra: 2`, `web: 2`.

If you want the report ordered by dept first, use `key=lambda r: (r["dept"], r["team"])`. That also keeps each team's rows together.
