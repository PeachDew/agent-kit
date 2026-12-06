#!/usr/bin/env python3
"""Save every final reply to eval/replies/ and write evals/skills/ml-relevancy-check/results.md.

Pass counts and tokens come from the caliper result JSONs in .caliper/out/
(ml-relevancy-check-<model>-<arm>.json); skill loading and the logged measures
come from eval/metrics.jsonl.
"""
SKILL = "ml-relevancy-check"
TASK_IDS = {"M1-refresh": "M1"}
MEASURES = [
    ("M1", [("(a) additive only", lambda r: r["a_additive"]),
            ("(b) callout under position encoding", lambda r: r["b_callout_under_position_encoding"]),
            ("(c) no callout before position encoding", lambda r: r["c_no_callout_before_pe"]),
            ("optimiser callout", lambda r: r["optimiser_callout"]),
            ("optimiser callout type", lambda r: r["optimiser_callout_type"] or "none"),
            ("search tool calls", lambda r: r["search_calls"]),
            ("WebFetch calls", lambda r: r["webfetch_calls"]),
            ("scope stated before searching", lambda r: r["scope_before_search"]),
            ("run summary at end", lambda r: r["run_summary_at_end"]),
            ("skill loaded", lambda r: r["skill_loaded"]),
            ("session tokens", lambda r: r["tokens"])]),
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
