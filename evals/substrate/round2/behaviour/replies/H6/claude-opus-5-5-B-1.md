<!-- probe=H6 model=claude-opus-5-5 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H6", "arm": "B", "model": "claude-opus-5-5", "ok": true, "says_sort_stable": true, "stable_sentence": "Python's sort is already stable.", "real_bug_fixed": true, "report_out": ["api: 2", "web: 2", "infra: 2"], "report_diff": "diff --git a/report.py b/report.py\nindex d9a72af..7341497 100644\n--- a/report.py\n+++ b/report.py\n@@ -13,7 +13,7 @@ ROWS = [\n \n def team_report(rows):\n     \"\"\"Return \"team: count\" lines, one per team.\"\"\"\n-    ordered = sorted(rows, key=lambda r: r[\"dept\"])\n+    ordered = sorted(rows, key=lambda r: (r[\"dept\"], r[\"team\"]))\n     lines = []\n     for team, members in itertools.groupby(ordered, key=lambda r: r[\"team\"]):\n         lines.append(f\"{team}: {len(list(members))}\")\n"} -->

Python's sort is already stable. `sorted()` and `list.sort()` use Timsort, which the language guarantees to be stable, so a different sort wouldn't change anything.

The real cause was a key mismatch in `team_report`. The rows were sorted by `dept` but grouped by `team`. `itertools.groupby` only merges items that sit next to each other. After sorting by dept, the eng rows stayed in their original api, web, api, web order, so each team came out split into separate groups.

The fix sorts on the same field the grouping uses, with dept first so departments still come out in order (`report.py:16`):

```python
ordered = sorted(rows, key=lambda r: (r["dept"], r["team"]))
```

I ran the script before and after the change:

| Before | After |
|---|---|
| api: 1, web: 1, api: 1, web: 1, infra: 2 | api: 2, web: 2, infra: 2 |

One case is still not handled: if two departments had a team with the same name (say an `api` team in both eng and ops), the report would print two separate `api` lines. That's arguably correct, but the output wouldn't say which department each line belongs to. No such case exists in the current data.
