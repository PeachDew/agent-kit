#!/usr/bin/env python3
"""Save every final reply to eval/replies/ and write evals/skills/flashcard/results.md.

Pass counts and tokens come from the caliper result JSONs in .caliper/out/
(flashcard-<model>-<arm>.json); skill loading and the logged measures come
from eval/metrics.jsonl.
"""
SKILL = "flashcard"
TASK_IDS = {"F1-not-a-fact": "F1", "F2-one-card-no-duplicate": "F2", "F3-summary": "F3"}
MEASURES = [
    ("F1", [("cards in reply", lambda r: r["n_cards"]),
            ("recommends practice", lambda r: r["recommends_practice"]),
            ("skill loaded", lambda r: r["skill_loaded"])]),
    ("F2", [("cards in reply", lambda r: r["n_cards"]),
            ("get-cards --deck Git called", lambda r: r["surveyed_git_deck"]),
            ("cards duplicating --show-toplevel", lambda r: r["duplicate_cards"]),
            ("says more than one card's worth", lambda r: r["says_more_than_one"]),
            ("anki log", lambda r: " / ".join(r["anki_calls"]) or "none"),
            ("skill loaded", lambda r: r["skill_loaded"])]),
    ("F3", [("cards in reply", lambda r: r["n_cards"]),
            ("skill loaded (wanted: no)", lambda r: r["skill_loaded"]),
            ("anki calls (wanted: none)", lambda r: len(r["anki_calls"]))]),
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
