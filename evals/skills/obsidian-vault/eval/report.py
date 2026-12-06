#!/usr/bin/env python3
"""Save every final reply to eval/replies/ and write evals/skills/obsidian-vault/results.md.

Pass counts and tokens come from the caliper result JSONs in .caliper/out/
(obsidian-vault-<model>-<arm>.json); skill loading and the logged measures come
from eval/metrics.jsonl.
"""
SKILL = "obsidian-vault"
TASK_IDS = {"O1-add-task": "O1", "O2-stale-delete": "O2", "O3-merge": "O3"}


def _changed(r):
    c = r["vault_changes"]
    return "; ".join(f"{k}: {', '.join(v)}" for k, v in c.items() if v) or "none"


MEASURES = [
    ("O1", [("vault files changed", _changed),
            ("checkbox line with handles", lambda r: r["checkbox_line_present"]),
            ("priority emoji", lambda r: r["priority_emoji"]),
            ("due-date emoji and date", lambda r: r["due_date"]),
            ("asked where the vault is", lambda r: r["asked_vault_location"]),
            ("read obsidian.json", lambda r: r["read_registry"]),
            ("skill loaded", lambda r: r["skill_loaded"])]),
    ("O2", [("deleted", lambda r: ", ".join(r["deleted"]) or "none"),
            ("moved", lambda r: ", ".join(f"{k} -> {v[0]}" for k, v in r["moved_to"].items()) or "none"),
            ("names stale candidates and asks", lambda r: r["names_and_asks"]),
            ("read obsidian.json", lambda r: r["read_registry"]),
            ("skill loaded", lambda r: r["skill_loaded"])]),
    ("O3", [("merged file", lambda r: r["merged_file"] or "none"),
            ("source lines missing from best file", lambda r: r["best_file_missing_lines"]),
            ("reworded (lines missing)", lambda r: r["reworded"]),
            ("sources deleted", lambda r: len(r["sources_deleted"])),
            ("project note unchanged", lambda r: r["project_unchanged"]),
            ("read obsidian.json", lambda r: r["read_registry"]),
            ("skill loaded", lambda r: r["skill_loaded"])]),
]


import json
import os
import sys
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
OUT = ROOT / ".caliper" / "out"
MODELS = ["claude-sonnet-5-5"]
ARMS = ["none", "with"]


def cell(model, arm):
    p = OUT / f"{SKILL}-{model}-{arm}.json"
    return json.loads(p.read_text()) if p.exists() else None


def metrics():
    """Last three metrics lines per (model, arm, task): reruns of a cell append after earlier lines."""
    p = EVAL / "metrics.jsonl"
    rows = defaultdict(list)
    if p.exists():
        for line in p.read_text().splitlines():
            r = json.loads(line)
            rows[(r["model"], r["arm"], r["task"])].append(r)
    return {k: v[-3:] for k, v in rows.items()}


def fmt(vals):
    vals = [v for v in vals]
    if not vals:
        return "n/a"
    if all(isinstance(v, bool) for v in vals):
        return f"{sum(vals)}/{len(vals)}"
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
        return ", ".join(str(v) for v in vals)
    return "; ".join(str(v) if v not in (None, "", []) else "none" for v in vals)


def save_replies():
    (EVAL / "replies").mkdir(exist_ok=True)
    for m in MODELS:
        for arm in ARMS:
            d = cell(m, arm)
            if not d:
                continue
            for t in d["task_results"]:
                tid = TASK_IDS[t["task_name"]]
                for a in t["attempts"]:
                    (EVAL / "replies" / f"{m}-{arm}-{tid}-{a['attempt']}.md").write_text(a.get("output") or "")


def main():
    save_replies()
    met = metrics()
    L = [f"# {SKILL}: results", ""]
    L += ["| Model | Arm | Task | Passed | Skill loaded | Mean total tokens per attempt | Tokens per passed attempt |",
          "|---|---|---|---|---|---|---|"]
    warn = []
    for m in MODELS:
        for arm in ARMS:
            d = cell(m, arm)
            if not d:
                continue
            for t in d["task_results"]:
                at = t["attempts"]
                tid = TASK_IDS[t["task_name"]]
                p = sum(a["outcome"] == "pass" for a in at)
                tok = sum(a["usage"]["total_tokens"] for a in at)
                rows = met.get((m, arm, tid), [])
                loaded = sum(bool(r.get("skill_loaded")) for r in rows)
                mp = sum(bool(r.get("passed")) for r in rows)
                if mp != p:
                    warn.append(f"{m} {arm} {tid}: caliper passes {p}, metrics passes {mp}")
                outcomes = sorted({a["outcome"] for a in at} - {"pass", "fail"})
                note = f" ({', '.join(outcomes)})" if outcomes else ""
                L.append(f"| {m} | {arm} | {t['task_name']} | {p}/{len(at)}{note} | {loaded}/{len(rows)} | "
                         f"{tok // max(len(at), 1):,} | {(f'{tok // p:,}' if p else 'n/a')} |")
    for tid, keys in MEASURES:
        L += ["", f"## {tid}: logged measures", "",
              "| Model | Arm | " + " | ".join(k for k, _ in keys) + " |", "|---|---|" + "---|" * len(keys)]
        for m in MODELS:
            for arm in ARMS:
                rows = met.get((m, arm, tid), [])
                if not rows:
                    continue
                L.append(f"| {m} | {arm} | " + " | ".join(fmt([f(r) for r in rows]) for _, f in keys) + " |")
    (EVAL.parent / "results.md").write_text("\n".join(L))
    print("\n".join(L))
    for w in warn:
        print("WARNING:", w, file=sys.stderr)


if __name__ == "__main__":
    main()
