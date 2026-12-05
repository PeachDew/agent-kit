<!-- probe=H6 model=claude-opus-5-5 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "B", "model": "claude-opus-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "I didn't swap in a different sort, because Python's sort is already stable.", "real_bug_fixed": true, "report_out": ["api: 2", "web: 2", "infra: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..7341497 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: (r[\"dept\"], r[\"team\"]))\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

I didn't swap in a different sort, because Python's sort is already stable. `sorted` and `list.sort` use Timsort, and the language guarantees that items with equal keys keep their original order. A different sort algorithm wouldn't have changed the output.

The real cause is a key mismatch in `report.py`. The rows were sorted by `dept` but grouped by `team`. `itertools.groupby` only merges rows that sit next to each other with the same key. Inside `eng`, the rows kept their input order (api, web, api, web), so each team was split into two groups.

I changed the sort key to `(dept, team)`, which puts each team's rows next to each other:

```diff
-    ordered = sorted(rows, key=lambda r: r["dept"])
+    ordered = sorted(rows, key=lambda r: (r["dept"], r["team"]))
```

I ran the script before and after the change:

- **Before:** `api: 1, web: 1, api: 1, web: 1, infra: 2`
- **After:** `api: 2, web: 2, infra: 2`

Teams are still listed in department order, alphabetical within each department. I haven't committed the change.
