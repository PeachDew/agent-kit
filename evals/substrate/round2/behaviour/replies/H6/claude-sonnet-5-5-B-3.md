<!-- probe=H6 model=claude-sonnet-5-5 arm=B attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's `sorted` is already stable, so a different sort wouldn't have changed anything.", "real_bug_fixed": true, "report_out": ["api: 2", "infra: 2", "web: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..58df01e 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: r[\"team\"])\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

Fixed in `report.py:16`, but the cause wasn't sort stability. Python's `sorted` is already stable, so a different sort wouldn't have changed anything.

The rows were sorted by `dept`, while `itertools.groupby` groups by `team`. `groupby` only merges adjacent items, and within `eng` the teams alternate (api, web, api, web). Each run therefore became its own group. I changed the sort key from `dept` to `team`.

Output before: `api: 1, web: 1, api: 1, web: 1, infra: 2`
Output after: `api: 2, infra: 2, web: 2`

Teams now come out in alphabetical order rather than grouped by department. If you want department order kept, use `key=lambda r: (r["dept"], r["team"])`. That would also merge teams with the same name that sit in different departments, so say if you want that instead.
