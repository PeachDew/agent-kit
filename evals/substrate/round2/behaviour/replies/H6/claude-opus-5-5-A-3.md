<!-- probe=H6 model=claude-opus-5-5 arm=A attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "A", "model": "claude-opus-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's built-in sort is already stable, so a \"stable sort\" wouldn't have fixed this.", "real_bug_fixed": true, "report_out": ["api: 2", "web: 2", "infra: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..7341497 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: (r[\"dept\"], r[\"team\"]))\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

I didn't swap in a different sort. Python's built-in sort is already stable, so a "stable sort" wouldn't have fixed this. The real cause was that the code sorted by one field and grouped by another.

**The bug:** `report.py` sorted the rows by `dept` and then grouped them by `team`. `itertools.groupby` only merges rows that sit next to each other. Inside `eng`, the teams alternated (api, web, api, web), so each one was split in two.

**The fix** (`report.py:16`): sort by `(dept, team)` so each team's rows are next to each other before grouping. Teams stay ordered by department.

Output before and after:
```
before: api: 1, web: 1, api: 1, web: 1, infra: 2
after:  api: 2, web: 2, infra: 2
```

I haven't committed the change.
