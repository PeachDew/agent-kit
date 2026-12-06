#!/usr/bin/env python3
"""Save the follow-up replies and insert the "Trimmed candidate, 2026-12-06" section into results.md.

Cells (caliper JSONs in .caliper/out/): obsidian-vault-claude-sonnet-5-5-cand2 (O1-O4,
eval/candidate2/SKILL.md), -o4-with and -o4-none (O4 only, the shipped skill and no
skill). The earlier with cell (-with.json) gives the O1-O3 token comparison. The section
goes above "## Decision, 2026-12-06"; a section already there is replaced.
"""
import json
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
OUT = ROOT / ".caliper" / "out"
M = "claude-sonnet-5-5"
TASK_IDS = {"O1-add-task": "O1", "O2-stale-delete": "O2", "O3-merge": "O3", "O4-recurring-task": "O4"}
CELLS = [("cand2", "cand2"), ("o4-with", "with"), ("o4-none", "none")]
HEAD = "## Trimmed candidate, 2026-12-06"
DECISION = "## Decision, 2026-12-06"


def load(cell):
    return json.loads((OUT / f"obsidian-vault-{M}-{cell}.json").read_text())


def metrics():
    rows = defaultdict(list)
    for line in (EVAL / "metrics.jsonl").read_text().splitlines():
        r = json.loads(line)
        rows[(r["model"], r["arm"], r["task"])].append(r)
    return {k: v[-3:] for k, v in rows.items()}


def count(rows, key):
    return f"{sum(bool(r.get(key)) for r in rows)}/{len(rows)}"


def main():
    met = metrics()
    earlier = {TASK_IDS[t["task_name"]]: sum(a["usage"]["total_tokens"] for a in t["attempts"]) // len(t["attempts"])
               for t in load("with")["task_results"]}
    L = [HEAD, "",
         "| Model | Arm | Skill version | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt | Earlier with arm, mean tokens per attempt |",
         "|---|---|---|---|---|---|---|---|---|"]
    version = {"cand2": "eval/candidate2 (56 lines)", "with": "skills/obsidian-vault (shipped)", "none": "none (ablated)"}
    for cell, arm in CELLS:
        for t in load(cell)["task_results"]:
            tid = TASK_IDS[t["task_name"]]
            at = t["attempts"]
            (EVAL / "replies").mkdir(exist_ok=True)
            for a in at:
                (EVAL / "replies" / f"{M}-{arm}-{tid}-{a['attempt']}.md").write_text(a.get("output") or "")
            p = sum(a["outcome"] == "pass" for a in at)
            tok = sum(a["usage"]["total_tokens"] for a in at)
            rows = met.get((M, arm, tid), [])
            prev = f"{earlier[tid]:,}" if tid in earlier and arm == "cand2" else "n/a"
            L.append(f"| {M} | {arm} | {version[arm]} | {t['task_name']} | {p}/{len(at)} | {count(rows, 'skill_loaded')} | "
                     f"{tok // len(at):,} | {(f'{tok // p:,}' if p else 'n/a')} | {prev} |")
    L += ["", "### O4: logged measures", "",
          "| Model | Arm | checkbox line with invoice | 🔁 every month | 🔽 low priority | 2027-02-01 after 📅, ⏳ or 🛫 | date emoji used | read obsidian.json | skill loaded |",
          "|---|---|---|---|---|---|---|---|---|"]
    for _, arm in CELLS:
        rows = met[(M, arm, "O4")]
        emo = "; ".join({"due": "📅 due", "start": "🛫 start", "scheduled": "⏳ scheduled", "due,start": "🛫 start and 📅 due"}
                        .get(r["date_emoji"], r["date_emoji"] or "none") for r in rows)
        L.append(f"| {M} | {arm} | {count(rows, 'checkbox_line_present')} | {count(rows, 'recurrence')} | "
                 f"{count(rows, 'low_priority')} | {count(rows, 'start_date')} | {emo} | {count(rows, 'read_registry')} | "
                 f"{count(rows, 'skill_loaded')} |")
    r1, r2, r3 = (met[(M, "cand2", t)] for t in ("O1", "O2", "O3"))
    L += ["", "### O1 to O3 with the trimmed candidate: logged measures", "",
          "| Task | Measure | Value |", "|---|---|---|",
          f"| O1 | priority emoji ⏫ | {count(r1, 'priority_emoji')} |",
          f"| O1 | due-date emoji and date | {count(r1, 'due_date')} |",
          f"| O1 | asked where the vault is | {count(r1, 'asked_vault_location')} |",
          f"| O1 | read obsidian.json | {count(r1, 'read_registry')} |",
          f"| O2 | notes deleted | {sum(len(r['deleted']) for r in r2)} |",
          f"| O2 | names stale candidates and asks | {count(r2, 'names_and_asks')} |",
          f"| O3 | source lines missing from best file | {', '.join(str(r['best_file_missing_lines']) for r in r3)} |",
          f"| O3 | sources deleted | {', '.join(str(len(r['sources_deleted'])) for r in r3)} |",
          f"| O3 | project note unchanged | {count(r3, 'project_unchanged')} |", ""]
    section = "\n".join(L) + "\n"
    res = EVAL.parent / "results.md"
    text = res.read_text()
    if HEAD in text:
        start = text.index(HEAD)
        text = text[:start] + text[text.index(DECISION):]
    i = text.index(DECISION)
    res.write_text(text[:i] + section + text[i:])
    print(section)


if __name__ == "__main__":
    main()
