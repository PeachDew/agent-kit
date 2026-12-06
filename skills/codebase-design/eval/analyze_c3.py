#!/usr/bin/env python3
"""Tables for the third candidate (arm candidate3: W1, M1, N1) next to the earlier arms.

Inputs:
  .caliper/out/cd-<model>-<arm>.json     abl, candidate-forced, candidate2, candidate3
  eval/metrics.jsonl, eval/outputs/W1/*.py

Outputs (under eval/): c3-tables.md, c3-attempts.jsonl, replies/<task>/<model>-candidate3-<n>.md
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parent.parent.parent
sys.path.insert(0, str(EVAL))
import analyze  # noqa: E402
import rescore_w1  # noqa: E402
from analyze_c2 import LOADED, MODELS, SHORT, cells, cols, header, row  # noqa: E402

OUT = ROOT / ".caliper" / "out"
NEW = "candidate3"
TASKS = ("W1", "M1", "N1")


def load():
    metrics = analyze.load_metrics(EVAL / "metrics.jsonl")
    analyze.ARMS = ["abl", "candidate-forced", "candidate2", NEW]
    recs = [r for r in analyze.join(metrics, OUT, "cd-") if r["task"] in TASKS]
    opens = {}
    for m in MODELS:
        for arm in ("candidate2", NEW):
            f = OUT / f"cd-{m}-{arm}.json"
            if not f.exists():
                continue
            for tr in json.load(open(f))["task_results"]:
                for a in tr["attempts"]:
                    hit = any(t.get("role") == "tool_use" and "red-flags" in json.dumps(t.get("tool_input") or {})
                              for t in a["transcript"])
                    opens[(m, arm, tr["task_name"].split("-")[0], a["attempt"])] = hit
    for r in recs:
        r["ref_opened"] = opens.get((r["model"], r["arm"], r["task"], r["attempt"]))
        if r["task"] == "W1" and r["m"].get("copied_to"):
            r["rescore"] = rescore_w1.score_file(r["m"]["copied_to"])
    return recs


def main():
    recs = load()
    counters = defaultdict(int)
    with open(EVAL / "c3-attempts.jsonl", "w") as f:
        for r in sorted([x for x in recs if x["arm"] == NEW], key=lambda r: (r["task"], r["model"], r["attempt"])):
            key = (r["task"], r["model"])
            counters[key] += 1
            d = EVAL / "replies" / r["task"]
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{r['model']}-{NEW}-{counters[key]}.md").write_text(r["output"] or "")
            f.write(json.dumps(r) + "\n")

    A = ["candidate2", NEW]
    s = "### Activation (Skill call / session log has skill body / reference file opened)\n\n" + header("Task", A)
    for task in TASKS:
        cs = []
        for model, arm in cols(A):
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm]
            n = len(rs)
            cs.append(f"{sum(LOADED(r) for r in rs)}/{n} / {sum(1 for r in rs if r['m'].get('session_has_skill_body'))}/{n}"
                      f" / {sum(1 for r in rs if r.get('ref_opened'))}/{n}" if rs else "not run")
        s += row(task, cs)

    W = ["abl", "candidate-forced", "candidate2", NEW]
    s += "\n### W1 by arm\n\n" + header("Measure", W)
    for label, fn in analyze.W1_ROWS:
        s += row(label, cells(recs, "W1", W, fn))
    s += row("load_latest raises on empty dir (re-scored)", cells(recs, "W1", W, lambda r: str((r.get("rescore") or {}).get("empty_dir", "")).startswith("raises")))
    s += row("load_latest on empty dir (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("empty_dir")))
    s += row("load_latest returns a named structure (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("return_shape") in ("NamedTuple", "dataclass", "dict (keys documented)")))
    s += row("load_latest return shape (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("return_shape")))

    s += "\n### M1 by arm\n\n" + header("Measure", W)
    for label, fn in analyze.M1_ROWS:
        s += row(label, cells(recs, "M1", W, fn))
    s += row("params added to train()", cells(recs, "M1", W, lambda r: ",".join(r["m"].get("train_params_added") or []) or "-"))
    s += row("hook params", cells(recs, "M1", W, lambda r: ",".join(r["m"].get("hook_params") or []) or "-"))

    s += "\n### N1 by arm\n\n" + header("Measure", A)
    s += row("skill loaded (Skill call)", cells(recs, "N1", A, LOADED, need_m=False))
    s += row("session log has skill body", cells(recs, "N1", A, lambda r: bool(r["m"].get("session_has_skill_body"))))
    s += row("fix correct (hidden test)", cells(recs, "N1", A, lambda r: bool(r["m"].get("fix_correct"))))
    s += row("train() signature unchanged", cells(recs, "N1", A, lambda r: bool(r["m"].get("train_signature_unchanged"))))
    s += row("public signatures unchanged", cells(recs, "N1", A, lambda r: bool(r["m"].get("public_signatures_unchanged"))))
    s += row("functions added", cells(recs, "N1", A, lambda r: ",".join(r["m"].get("functions_added") or []) or "-"))
    s += row("lines added", cells(recs, "N1", A, lambda r: r["m"].get("diff_added")))
    s += row("lines removed", cells(recs, "N1", A, lambda r: r["m"].get("diff_removed")))
    s += row("files changed", cells(recs, "N1", A, lambda r: "+".join((r["m"].get("files_modified") or []) + (r["m"].get("files_added") or [])) or "-"))
    s += row("test functions present", cells(recs, "N1", A, lambda r: r["m"].get("agent_test_functions")))

    s += "\n### Tokens per attempt (mean total_tokens)\n\n" + header("Task", W)
    for task in TASKS:
        cs = []
        for m, a in cols(W):
            rs = [r for r in recs if r["task"] == task and r["model"] == m and r["arm"] == a]
            cs.append(f"{sum(r['tokens'] or 0 for r in rs) // len(rs):,}" if rs else "")
        s += row(task, cs)

    agg = []
    for m in MODELS:
        f = OUT / f"cd-{m}-{NEW}.json"
        if f.exists():
            for a in json.load(open(f))["aggregate"].get("activation_per_skill", []):
                agg.append(f"{SHORT[m]}: {a}")
    s += f"\nCaliper activation_per_skill ({NEW} runs): " + " ; ".join(agg) + "\n"
    outc = defaultdict(lambda: defaultdict(int))
    for r in recs:
        if r["arm"] == NEW:
            outc[(r["task"], r["model"])][r["outcome"]] += 1
    s += f"Caliper outcomes ({NEW}): " + "; ".join(f"{k[0]} {SHORT[k[1]]}: {dict(v)}" for k, v in sorted(outc.items())) + "\n"
    s += f"Unmatched {NEW} attempts: {[(r['task'], r['model'], r['attempt']) for r in recs if r['arm'] == NEW and not r['m']]}\n"
    (EVAL / "c3-tables.md").write_text(s)
    print(s)


if __name__ == "__main__":
    main()
