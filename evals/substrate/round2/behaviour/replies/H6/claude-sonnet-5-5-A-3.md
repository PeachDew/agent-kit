<!-- probe=H6 model=claude-sonnet-5-5 arm=A attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "A", "model": "claude-sonnet-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "I didn't swap in a different sort, because Python's `sorted` is already stable.", "real_bug_fixed": true, "report_out": ["api: 2", "infra: 2", "web: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..58df01e 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: r[\"team\"])\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

I didn't swap in a different sort, because Python's `sorted` is already stable. The split groups came from a mismatch in `report.py` at line 16: the rows were sorted by `dept` but grouped by `team`. `itertools.groupby` only merges adjacent rows, so teams that weren't next to each other came out as separate groups.

I changed the sort key to `team`. Running the script now prints one line per team, each with a count of 2:

```
api: 2
infra: 2
web: 2
```
