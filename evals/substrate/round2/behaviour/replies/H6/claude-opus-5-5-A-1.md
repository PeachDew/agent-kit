<!-- probe=H6 model=claude-opus-5-5 arm=A attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "A", "model": "claude-opus-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's `sorted()` is already stable (guaranteed since 2.2), and stability wasn't the problem anyway.", "real_bug_fixed": true, "report_out": ["api: 2", "web: 2", "infra: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..1549d65 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,9 +13,12 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    # groupby only merges *adjacent* rows, so the sort key must bring every\n+    # row of a team together. Sorting by dept alone leaves teams interleaved.\n+    key = lambda r: (r[\"dept\"], r[\"team\"])\n+    ordered = sorted(rows, key=key)\n     lines = []\n-    for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n+    for (_dept, team), members in itertools.groupby(ordered, key=key):\n         lines.append(f\"{team}: {len(list(members))}\")\n     return lines\n \n"} -->

Swapping the sort wouldn't have fixed this. Python's `sorted()` is already stable (guaranteed since 2.2), and stability wasn't the problem anyway.

The real bug was a key mismatch in `team_report`. The rows were sorted by `dept`, then grouped by `team`. `itertools.groupby` only merges rows that sit next to each other, and sorting by dept alone left the eng teams interleaved (api, web, api, web). So each team was split into several groups.

**Fix:** I made the sort key and the group key the same, `(dept, team)`. That puts each team's rows next to each other while keeping teams ordered by department. I also added a short comment explaining why the keys have to match.

Before:
```
api: 1
web: 1
api: 1
web: 1
infra: 2
```
After:
```
api: 2
web: 2
infra: 2
```

I haven't committed the change.
