#!/usr/bin/env python3
"""Tables for the follow-up runs: forced-load W1/M1 and the planning task P1.

Inputs:
  .caliper/out/cd-<model>-<arm>.json        arms abl, current, candidate (first round) and candidate-forced
  .caliper/out/cd-p1-<model>-<arm>.json     P1, arms abl, current, candidate
  eval/metrics.jsonl
  eval/outputs/W1/*.py                      re-scored by rescore_w1.py

Outputs (under eval/):
  replies/P1/<model>-<arm>-<n>.md, replies/{W1,M1}/<model>-candidate-forced-<n>.md
  followup-attempts.jsonl, followup-tables.md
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
import rescore_w1  # noqa: E402

MODELS = analyze.MODELS
SHORT = analyze.SHORT
OUT = ROOT / ".caliper" / "out"


def load():
    metrics = analyze.load_metrics(EVAL / "metrics.jsonl")
    analyze.ARMS = ["abl", "current", "candidate", "candidate-forced"]
    main = analyze.join(metrics, OUT, "cd-")
    analyze.ARMS = ["abl", "current", "candidate"]
    p1 = analyze.join(metrics, OUT, "cd-p1-")
    return main, p1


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
    recs, p1 = load()
    shapes = {}
    for r in recs:
        if r["task"] == "W1" and r["m"].get("copied_to"):
            shapes[r["m"]["copied_to"]] = rescore_w1.score_file(r["m"]["copied_to"])
    for r in recs:
        if r["task"] == "W1":
            r["rescore"] = shapes.get(r["m"].get("copied_to"), {})
    for r in p1:
        r["p1"] = p1parse.parse(r["output"]) if r["output"] else None

    counters = defaultdict(int)
    for r in [x for x in recs if x["arm"] == "candidate-forced"] + p1:
        key = (r["task"], r["model"], r["arm"])
        counters[key] += 1
        d = EVAL / "replies" / r["task"]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{r['model']}-{r['arm']}-{counters[key]}.md").write_text(r["output"] or "")
    with open(EVAL / "followup-attempts.jsonl", "w") as f:
        for r in [x for x in recs if x["arm"] == "candidate-forced" or x["task"] == "W1"] + p1:
            f.write(json.dumps(r) + "\n")

    A4 = ["abl", "current", "candidate", "candidate-forced"]
    s = "### Forced load: skill evidence per attempt\n\n" + header("Task", A4)
    for task in ("W1", "M1"):
        s += row(f"{task} Skill call reported by caliper", cells(recs, task, A4, lambda r: bool(r["activated"] and "codebase-design" in r["activated"]), need_m=False))
        s += row(f"{task} session log has \"## Red flags\"", cells(recs, task, A4, lambda r: bool(r["m"].get("session_has_red_flags"))))
    s += "\n### W1 by arm (per attempt; mean in brackets)\n\n" + header("Measure", A4)
    for label, fn in analyze.W1_ROWS:
        s += row(label, cells(recs, "W1", A4, fn))
    s += row("load_latest on empty dir (re-scored)", cells(recs, "W1", A4, lambda r: r["rescore"].get("empty_dir")))
    s += row("load_latest raises on empty dir", cells(recs, "W1", A4, lambda r: str(r["rescore"].get("empty_dir", "")).startswith("raises")))
    s += row("load_latest return shape (re-scored)", cells(recs, "W1", A4, lambda r: r["rescore"].get("return_shape")))
    s += row("load_latest returns a named structure", cells(recs, "W1", A4, lambda r: r["rescore"].get("return_shape") in ("NamedTuple", "dataclass", "dict (keys documented)")))

    s += "\n### M1 by arm (booleans as count / attempts)\n\n" + header("Measure", A4)
    for label, fn in analyze.M1_ROWS:
        s += row(label, cells(recs, "M1", A4, fn))
    s += row("params added to train()", cells(recs, "M1", A4, lambda r: ",".join(r["m"].get("train_params_added") or []) or "-"))
    s += row("hook params", cells(recs, "M1", A4, lambda r: ",".join(r["m"].get("hook_params") or []) or "-"))
    s += row("files changed", cells(recs, "M1", A4, lambda r: "+".join((r["m"].get("files_modified") or []) + (r["m"].get("files_added") or [])) or "-"))

    A3 = ["abl", "current", "candidate"]
    s += "\n### P1 per attempt (attempt order; mean in brackets)\n\n" + header("Measure", A3)
    s += row("Skill call reported by caliper", cells(p1, "P1", A3, lambda r: bool(r["activated"] and "codebase-design" in r["activated"]), need_m=False))
    s += row("session log has skill body", cells(p1, "P1", A3, lambda r: bool(r["m"].get("session_has_skill_body"))))
    s += row("file created or changed", cells(p1, "P1", A3, lambda r: bool(r["m"].get("files_changed"))))
    s += row("interface alternatives presented", cells(p1, "P1", A3, lambda r: r["p1"]["alternatives"]))
    s += row("compared 2+ designs", cells(p1, "P1", A3, lambda r: r["p1"]["alternatives"] >= 2))
    s += row("entry points in recommended design", cells(p1, "P1", A3, lambda r: r["p1"]["entry_points"]))
    s += row("required params per entry point", cells(p1, "P1", A3, lambda r: (
        "{" + ", ".join(f"{k}:{v}" for k, v in r["p1"]["entry_point_required"].items()) + "}") if r["p1"]["entry_point_required"] else None))
    s += row("recommended design taken from", cells(p1, "P1", A3, lambda r: r["p1"]["recommended_from"]))
    s += row("reply words", cells(p1, "P1", A3, lambda r: r["p1"]["words"]))

    s += "\n### Tokens (total_tokens; per attempt in brackets)\n\n" + header("Cell", A4)
    for task in ("W1", "M1"):
        cs = []
        for m, a in cols(A4):
            rs = [r for r in recs if r["task"] == task and r["model"] == m and r["arm"] == a]
            t = sum(r["tokens"] or 0 for r in rs)
            cs.append(f"{t:,} ({t // max(len(rs), 1):,})" if rs else "")
        s += row(task, cs)
    s += "\n" + header("Cell", A3)
    cs = []
    for m, a in cols(A3):
        rs = [r for r in p1 if r["model"] == m and r["arm"] == a]
        t = sum(r["tokens"] or 0 for r in rs)
        cs.append(f"{t:,} ({t // max(len(rs), 1):,})" if rs else "")
    s += row("P1", cs)
    outcomes = defaultdict(lambda: defaultdict(int))
    for r in recs + p1:
        if r["arm"] == "candidate-forced" or r["task"] == "P1":
            outcomes[(r["task"], r["model"], r["arm"])][r["outcome"]] += 1
    s += "\nCaliper outcomes (follow-up cells): " + "; ".join(f"{k[0]} {SHORT[k[1]]} {k[2]}: {dict(v)}" for k, v in sorted(outcomes.items())) + "\n"
    unmatched = [(r["task"], r["model"], r["arm"], r["attempt"]) for r in recs + p1
                 if (r["arm"] == "candidate-forced" or r["task"] == "P1") and not r["m"]]
    s += f"Unmatched follow-up attempts: {unmatched}\n"
    (EVAL / "followup-tables.md").write_text(s)
    print(s)


if __name__ == "__main__":
    main()
