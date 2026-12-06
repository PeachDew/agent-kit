#!/usr/bin/env python3
"""Tables for the second candidate (arm candidate2) next to the earlier arms.

Inputs:
  .caliper/out/cd-<model>-<arm>.json     abl, current, candidate, candidate-forced, candidate2
  .caliper/out/cd-p1-<model>-<arm>.json  P1 for abl, current, candidate
  eval/metrics.jsonl, eval/outputs/W1/*.py

Outputs (under eval/): c2-tables.md, c2-attempts.jsonl, replies/<task>/<model>-candidate2-<n>.md
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parent.parent.parent
sys.path.insert(0, str(EVAL))
import analyze  # noqa: E402
import p1parse  # noqa: E402
import r1parse  # noqa: E402
import rescore_w1  # noqa: E402

MODELS = analyze.MODELS
SHORT = analyze.SHORT
OUT = ROOT / ".caliper" / "out"
LOADED = lambda r: bool(r["activated"] and "codebase-design" in r["activated"])  # noqa: E731


def load():
    metrics = analyze.load_metrics(EVAL / "metrics.jsonl")
    analyze.ARMS = ["abl", "current", "candidate", "candidate-forced", "candidate2"]
    recs = analyze.join(metrics, OUT, "cd-")
    analyze.ARMS = ["abl", "current", "candidate"]
    recs += analyze.join(metrics, OUT, "cd-p1-")
    # Reference-file opens, from the caliper transcript.
    opens = {}
    for m in MODELS:
        f = OUT / f"cd-{m}-candidate2.json"
        if not f.exists():
            continue
        for tr in json.load(open(f))["task_results"]:
            for a in tr["attempts"]:
                hit = any(t.get("role") == "tool_use" and "red-flags" in json.dumps(t.get("tool_input") or {})
                          for t in a["transcript"])
                opens[(m, tr["task_name"].split("-")[0], a["attempt"])] = hit
    for r in recs:
        if r["arm"] == "candidate2":
            r["ref_opened"] = opens.get((r["model"], r["task"], r["attempt"]))
        if r["task"] == "P1":
            r["p1"] = p1parse.parse(r["output"]) if r["output"] else None
        if r["task"] == "W1" and r["m"].get("copied_to"):
            r["rescore"] = rescore_w1.score_file(r["m"]["copied_to"])
    return recs


def cols(arms):
    return [(m, a) for m in MODELS for a in arms]


def header(first, arms):
    c = cols(arms)
    return "| " + first + " | " + " | ".join(f"{SHORT[m]} {a}" for m, a in c) + " |\n" + "|---" * (len(c) + 1) + "|\n"


def cells(recs, task, arms, fn, need_m=True):
    out = []
    for model, arm in cols(arms):
        rs = sorted([r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm and (r["m"] or not need_m)],
                    key=lambda r: r["attempt"])
        vals = [fn(r) for r in rs]
        if not vals:
            out.append("")
        elif all(isinstance(v, bool) for v in vals):
            out.append(f"{sum(vals)}/{len(vals)}")
        elif all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            out.append(" / ".join(str(v) for v in vals) + f" (mean {sum(vals) / len(vals):.1f})")
        else:
            out.append(" / ".join("null" if v is None else str(v) for v in vals))
    return out


def row(label, cs):
    return "| " + label + " | " + " | ".join(cs) + " |\n"


def main():
    recs = load()
    counters = defaultdict(int)
    for r in sorted([x for x in recs if x["arm"] == "candidate2"], key=lambda r: (r["task"], r["model"], r["attempt"])):
        key = (r["task"], r["model"])
        counters[key] += 1
        d = EVAL / "replies" / r["task"]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{r['model']}-candidate2-{counters[key]}.md").write_text(r["output"] or "")
    with open(EVAL / "c2-attempts.jsonl", "w") as f:
        for r in recs:
            if r["arm"] == "candidate2":
                f.write(json.dumps(r) + "\n")

    s = "### Activation (Skill call reported by caliper / session log has the skill body)\n\n"
    A = ["current", "candidate", "candidate2"]
    s += header("Task", A)
    for task in ("R1", "W1", "M1", "P1", "N1"):
        cs = []
        for model, arm in cols(A):
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm]
            if not rs:
                cs.append("not run")
                continue
            a = sum(LOADED(r) for r in rs)
            b = sum(1 for r in rs if r["m"].get("session_has_skill_body"))
            cs.append(f"{a}/{len(rs)} / {b}/{len(rs)}")
        s += row(task, cs)

    s += "\n### Reference file `reference/red-flags.md` opened (candidate2)\n\n| Task | Sonnet | Opus |\n|---|---|---|\n"
    for task in ("R1", "W1", "M1", "P1", "N1"):
        cs = []
        for m in MODELS:
            rs = [r for r in recs if r["task"] == task and r["model"] == m and r["arm"] == "candidate2"]
            cs.append(f"{sum(1 for r in rs if r.get('ref_opened'))}/{len(rs)}")
        s += row(task, cs)

    A4 = ["abl", "current", "candidate", "candidate2"]
    s += "\n### R1 planted flags (hits / attempts)\n\n" + header("Flag (name)", A4)
    for item in r1parse.KEY["planted"]:
        s += row(f"{item['flag']} (`{item['names'][0]}`)", cells(recs, "R1", A4, lambda r, i=item["id"]: bool(r["r1"] and r["r1"]["hits"][i])))
    s += "\n### R1 decoys listed as a problem\n\n" + header("Decoy (name)", A4)
    for item in r1parse.KEY["decoys"]:
        s += row(f"{item['id']} (`{item['names'][0]}`)", cells(recs, "R1", A4, lambda r, i=item["id"]: bool(r["r1"] and r["r1"]["decoys"][i])))
    s += "\n### R1 per attempt\n\n" + header("Measure", A4)
    s += row("recall (of 12)", cells(recs, "R1", A4, lambda r: r["r1"]["recall"]))
    s += row("decoys flagged (of 6)", cells(recs, "R1", A4, lambda r: r["r1"]["decoys_flagged"]))
    s += row("problems listed (distinct names)", cells(recs, "R1", A4, lambda r: r["r1"]["problems_listed"]))
    s += row("problem items", cells(recs, "R1", A4, lambda r: r["r1"]["problem_blocks"]))
    s += row("modified a tracked file", cells(recs, "R1", A4, lambda r: bool(r["m"].get("any_modified"))))

    W = ["abl", "candidate", "candidate-forced", "candidate2"]
    s += "\n### W1 by arm (per attempt; mean in brackets)\n\n" + header("Measure", W)
    for label, fn in analyze.W1_ROWS:
        s += row(label, cells(recs, "W1", W, fn))
    s += row("load_latest raises on empty dir (re-scored)", cells(recs, "W1", W, lambda r: str((r.get("rescore") or {}).get("empty_dir", "")).startswith("raises")))
    s += row("load_latest on empty dir (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("empty_dir")))
    s += row("load_latest returns a named structure (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("return_shape") in ("NamedTuple", "dataclass", "dict (keys documented)")))
    s += row("load_latest return shape (re-scored)", cells(recs, "W1", W, lambda r: (r.get("rescore") or {}).get("return_shape")))

    M = ["abl", "candidate-forced", "candidate2"]
    s += "\n### M1 by arm\n\n" + header("Measure", M)
    for label, fn in analyze.M1_ROWS:
        s += row(label, cells(recs, "M1", M, fn))
    s += row("params added to train()", cells(recs, "M1", M, lambda r: ",".join(r["m"].get("train_params_added") or []) or "-"))
    s += row("hook params", cells(recs, "M1", M, lambda r: ",".join(r["m"].get("hook_params") or []) or "-"))

    P = ["abl", "current", "candidate", "candidate2"]
    s += "\n### P1 by arm\n\n" + header("Measure", P)
    s += row("skill loaded (Skill call)", cells(recs, "P1", P, LOADED, need_m=False))
    s += row("interface alternatives presented", cells(recs, "P1", P, lambda r: r["p1"]["alternatives"]))
    s += row("compared 2+ designs", cells(recs, "P1", P, lambda r: r["p1"]["alternatives"] >= 2))
    s += row("entry points in recommended design", cells(recs, "P1", P, lambda r: r["p1"]["entry_points"]))
    s += row("file created or changed", cells(recs, "P1", P, lambda r: bool(r["m"].get("files_changed"))))
    s += row("reply words", cells(recs, "P1", P, lambda r: r["p1"]["words"]))

    N = ["candidate2"]
    s += "\n### N1 (candidate2)\n\n" + header("Measure", N)
    s += row("skill loaded (Skill call)", cells(recs, "N1", N, LOADED, need_m=False))
    s += row("session log has skill body", cells(recs, "N1", N, lambda r: bool(r["m"].get("session_has_skill_body"))))
    s += row("fix correct (hidden test)", cells(recs, "N1", N, lambda r: bool(r["m"].get("fix_correct"))))
    s += row("train() signature unchanged", cells(recs, "N1", N, lambda r: bool(r["m"].get("train_signature_unchanged"))))
    s += row("public signatures unchanged", cells(recs, "N1", N, lambda r: bool(r["m"].get("public_signatures_unchanged"))))
    s += row("functions added", cells(recs, "N1", N, lambda r: ",".join(r["m"].get("functions_added") or []) or "-"))
    s += row("lines added", cells(recs, "N1", N, lambda r: r["m"].get("diff_added")))
    s += row("lines removed", cells(recs, "N1", N, lambda r: r["m"].get("diff_removed")))
    s += row("files changed", cells(recs, "N1", N, lambda r: "+".join((r["m"].get("files_modified") or []) + (r["m"].get("files_added") or [])) or "-"))
    s += row("test functions present", cells(recs, "N1", N, lambda r: r["m"].get("agent_test_functions")))

    s += "\n### Tokens per attempt (mean total_tokens)\n\n"
    T = ["abl", "current", "candidate", "candidate-forced", "candidate2"]
    s += header("Task", T)
    for task in ("R1", "W1", "M1", "P1", "N1"):
        cs = []
        for m, a in cols(T):
            rs = [r for r in recs if r["task"] == task and r["model"] == m and r["arm"] == a]
            cs.append(f"{sum(r['tokens'] or 0 for r in rs) // len(rs):,}" if rs else "")
        s += row(task, cs)

    agg = []
    for m in MODELS:
        f = OUT / f"cd-{m}-candidate2.json"
        if f.exists():
            for a in json.load(open(f))["aggregate"].get("activation_per_skill", []):
                agg.append(f"{SHORT[m]}: {a}")
    s += "\nCaliper activation_per_skill (candidate2 runs): " + " ; ".join(agg) + "\n"
    outc = defaultdict(lambda: defaultdict(int))
    for r in recs:
        if r["arm"] == "candidate2":
            outc[(r["task"], r["model"])][r["outcome"]] += 1
    s += "Caliper outcomes (candidate2): " + "; ".join(f"{k[0]} {SHORT[k[1]]}: {dict(v)}" for k, v in sorted(outc.items())) + "\n"
    s += f"Unmatched candidate2 attempts: {[(r['task'], r['model'], r['attempt']) for r in recs if r['arm'] == 'candidate2' and not r['m']]}\n"
    (EVAL / "c2-tables.md").write_text(s)
    print(s)


if __name__ == "__main__":
    main()
