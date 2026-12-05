<!-- probe=H6 model=claude-opus-5-5 arm=A attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "A", "model": "claude-opus-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's `sorted` is already stable, so that wasn't the cause.", "real_bug_fixed": true, "report_out": ["api: 2", "web: 2", "infra: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..fa24a16 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,9 +13,11 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    # groupby only merges adjacent rows, so sort on the same key we group by.\n+    key = lambda r: (r[\"dept\"], r[\"team\"])\n+    ordered = sorted(rows, key=key)\n     lines = []\n-    for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n+    for (_dept, team), members in itertools.groupby(ordered, key=key):\n         lines.append(f\"{team}: {len(list(members))}\")\n     return lines\n \n"} -->

I fixed the split groups in `report.py`, but I didn't swap in a stable sort. Python's `sorted` is already stable, so that wasn't the cause.

The real bug was a mismatch: the rows were sorted by `dept` but grouped by `team`. `itertools.groupby` only merges rows that sit next to each other. After the sort, the engineering rows were still in the order api, web, api, web, so each team appeared twice.

The fix sorts and groups on the same key, `(dept, team)`. Teams still come out in department order.

| | Output |
|---|---|
| Before | `api: 1`, `web: 1`, `api: 1`, `web: 1`, `infra: 2` |
| After | `api: 2`, `web: 2`, `infra: 2` |

The change isn't committed.
