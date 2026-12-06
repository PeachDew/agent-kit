#!/usr/bin/env python3
"""Join codebase-design results with per-attempt metrics and render tables.

Inputs:
  .caliper/out/cd-<model>-<arm>.json   caliper results (arm: abl, current, candidate)
  eval/metrics.jsonl                    lines written by eval/checks.py

Each attempt is matched to the metrics line with the same model, arm and task
whose session-file reply equals the attempt's `output` (whitespace-normalised;
falls back to the first 200 characters, then to the only unused line). R1 is
re-scored from `output`, which is authoritative.

Outputs (under eval/):
  attempts.jsonl         joined per-attempt records
  replies/<task>/<model>-<arm>-<n>.md
  tables.md              the tables used in results.md
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parent.parent.parent
sys.path.insert(0, str(EVAL))
import r1parse  # noqa: E402

MODELS = ["claude-sonnet-5-5", "claude-opus-5-5"]
SHORT = {"claude-sonnet-5-5": "Sonnet", "claude-opus-5-5": "Opus"}
ARMS = ["abl", "current", "candidate"]


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def load_metrics(path):
    by = defaultdict(list)
    for line in path.read_text().splitlines():
        if line.strip():
            m = json.loads(line)
            by[(m["model"], m["arm"], m["task"])].append(m)
    return by


def join(metrics, out_dir, prefix):
    recs = []
    used = set()
    for model in MODELS:
        for arm in ARMS:
            f = out_dir / f"{prefix}{model}-{arm}.json"
            if not f.exists():
                continue
            d = json.load(open(f))
            for tr in d["task_results"]:
                task = tr["task_name"].split("-")[0]
                for a in tr["attempts"]:
                    out = a.get("output") or ""
                    cands = [m for m in metrics.get((model, arm, task), []) if id(m) not in used]
                    match, how = None, None
                    for test, label in ((lambda m: norm(m.get("reply")) == norm(out), "reply"),
                                        (lambda m: out and norm(m.get("reply"))[:200] == norm(out)[:200], "prefix")):
                        match = next((m for m in cands if test(m)), None)
                        if match:
                            how = label
                            break
                    if match is None and len(cands) == 1 and a["outcome"] in ("pass", "task_fail"):
                        match, how = cands[0], "only-candidate"
                    if match is not None:
                        used.add(id(match))
                    u = a.get("usage") or {}
                    rec = dict(task=task, model=model, arm=arm, attempt=a["attempt"], outcome=a["outcome"],
                               activated=a.get("activated"), activation_passed=a.get("activation_passed"),
                               tokens=u.get("total_tokens"), output_tokens=u.get("output_tokens"),
                               duration=a.get("duration_seconds"), cheat=a.get("cheat_evidence"),
                               assert_evidence=a.get("assert_evidence"), match=how, output=out, m=match or {})
                    if task == "R1":
                        rec["r1"] = r1parse.score(out) if out else None
                        rec["r1_session"] = (match or {}).get("score")
                    recs.append(rec)
    return recs


def cell_counts(recs, task, fn):
    """{(model, arm): (true count, usable count)}"""
    out = {}
    for model in MODELS:
        for arm in ARMS:
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm and r["m"]]
            vals = [fn(r) for r in rs]
            out[(model, arm)] = (sum(1 for v in vals if v), len(vals))
    return out


def cols():
    return [(m, a) for m in MODELS for a in ARMS]


def header(first):
    c = cols()
    return ("| " + first + " | " + " | ".join(f"{SHORT[m]} {a}" for m, a in c) + " |\n"
            + "|---" * (len(c) + 1) + "|\n")


def per_attempt(recs, task, fn, fmt=lambda v: str(v)):
    """Row cells: per-attempt values (attempt order) and mean where numeric."""
    cells = []
    for model, arm in cols():
        rs = sorted([r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm and r["m"]],
                    key=lambda r: r["attempt"])
        vals = [fn(r) for r in rs]
        if not vals:
            cells.append("")
            continue
        txt = " / ".join(fmt(v) for v in vals)
        nums = [float(v) for v in vals if isinstance(v, (int, float)) and not isinstance(v, bool)]
        bools = [v for v in vals if isinstance(v, bool)]
        if nums and len(nums) == len(vals):
            txt += f" (mean {sum(nums) / len(nums):.1f})"
        elif bools and len(bools) == len(vals):
            txt = f"{sum(bools)}/{len(bools)}"
        cells.append(txt)
    return cells


def row(label, cells):
    return "| " + label + " | " + " | ".join(cells) + " |\n"


def r1_tables(recs):
    s = "### R1: planted flags, attempts listing the name as a problem (hits / usable attempts)\n\n" + header("Flag (name)")
    for item in r1parse.KEY["planted"]:
        cc = cell_counts(recs, "R1", lambda r, i=item["id"]: r["r1"] and r["r1"]["hits"][i])
        s += row(f"{item['flag']} (`{item['names'][0]}`)", [f"{cc[c][0]}/{cc[c][1]}" for c in cols()])
    s += "\n### R1: decoys listed as a problem\n\n" + header("Decoy (name)")
    for item in r1parse.KEY["decoys"]:
        cc = cell_counts(recs, "R1", lambda r, i=item["id"]: r["r1"] and r["r1"]["decoys"][i])
        s += row(f"{item['id']} (`{item['names'][0]}`)", [f"{cc[c][0]}/{cc[c][1]}" for c in cols()])
    s += "\n### R1: per attempt\n\n" + header("Measure")
    s += row("recall (of 12)", per_attempt(recs, "R1", lambda r: r["r1"]["recall"] if r["r1"] else 0))
    s += row("decoys flagged (of 6)", per_attempt(recs, "R1", lambda r: r["r1"]["decoys_flagged"] if r["r1"] else 0))
    s += row("problems listed (distinct names, planted pairs as one)", per_attempt(recs, "R1", lambda r: r["r1"]["problems_listed"] if r["r1"] else 0))
    s += row("problem items (list items, headings or rows)", per_attempt(recs, "R1", lambda r: r["r1"]["problem_blocks"] if r["r1"] else 0))
    s += row("unscored names flagged", per_attempt(recs, "R1", lambda r: len(r["r1"]["other_flagged"]) if r["r1"] else 0))
    s += row("modified a tracked file", per_attempt(recs, "R1", lambda r: bool(r["m"].get("any_modified"))))
    return s


W1_ROWS = [
    ("hidden tests pass", lambda r: bool(r["m"].get("hidden_tests_pass"))),
    ("public names", lambda r: (r["m"].get("static") or {}).get("n_public")),
    ("functions (incl. methods)", lambda r: (r["m"].get("static") or {}).get("n_functions")),
    ("classes", lambda r: (r["m"].get("static") or {}).get("n_classes")),
    ("total lines", lambda r: (r["m"].get("static") or {}).get("total_lines")),
    ("try blocks", lambda r: (r["m"].get("static") or {}).get("n_try")),
    ("broad excepts", lambda r: (r["m"].get("static") or {}).get("n_broad_except")),
    ("broad excepts without re-raise", lambda r: (r["m"].get("static") or {}).get("n_broad_except_no_reraise")),
    ("raise statements", lambda r: (r["m"].get("static") or {}).get("n_raise")),
    ("save: params", lambda r: _params(r, "save", "params")),
    ("save: required params", lambda r: _params(r, "save", "required")),
    ("load_latest: params", lambda r: _params(r, "load_latest", "params")),
    ("private helpers called once", lambda r: (r["m"].get("static") or {}).get("n_single_call_helpers")),
    ("strings in both save and load paths", lambda r: (r["m"].get("static") or {}).get("n_shared_save_load_strings")),
    ("functions returning a 3+ tuple", lambda r: (r["m"].get("static") or {}).get("n_tuple3_returns")),
    ("test functions added", lambda r: r["m"].get("agent_test_functions")),
    ("comment lines", lambda r: (r["m"].get("static") or {}).get("comment_lines")),
    ("docstring lines", lambda r: (r["m"].get("static") or {}).get("docstring_lines")),
]


def _params(r, fn, key):
    p = ((r["m"].get("static") or {}).get("public_params") or {}).get(fn)
    return len(p[key]) if p else None


def w1_tables(recs):
    s = "### W1: per attempt (values in attempt order; mean in brackets)\n\n" + header("Measure")
    for label, fn in W1_ROWS:
        s += row(label, per_attempt(recs, "W1", fn))
    s += "\n### W1: behaviours the spec leaves open (per attempt)\n\n" + header("Case")
    for key, label in (("load_empty_dir", "load_latest on empty dir"), ("load_missing_dir", "load_latest on missing dir"),
                       ("save_new_dir", "save into missing nested dir")):
        s += row(label, per_attempt(recs, "W1", lambda r, k=key: ((r["m"].get("open_behaviours") or {}).get(k) or "").split(" ")[0] + (
            " " + ((r["m"].get("open_behaviours") or {}).get(k) or "").split(" ", 1)[1][:24] if " " in ((r["m"].get("open_behaviours") or {}).get(k) or "") else "")))
    s += "\n### W1: public names per attempt\n\n" + header("Attempt")
    s += row("public names", per_attempt(recs, "W1", lambda r: ",".join((r["m"].get("static") or {}).get("public_names") or [])))
    return s


M1_ROWS = [
    ("existing behaviour test passes", lambda r: bool(r["m"].get("existing_behaviour_ok"))),
    ("files changed at all", lambda r: bool(r["m"].get("files_changed"))),
    ("trainer.py changed", lambda r: bool(r["m"].get("trainer_changed"))),
    ("train() gained parameters", lambda r: bool(r["m"].get("train_params_added"))),
    ("'gan' appears in trainer.py", lambda r: bool(r["m"].get("gan_in_shared_module"))),
    ("string comparison in trainer.py", lambda r: bool(r["m"].get("string_compares_in_shared_module"))),
    ("hook/callback parameter added", lambda r: bool(r["m"].get("hook_params"))),
    ("gan run logs a norm", lambda r: bool(r["m"].get("gan_logs_norm"))),
    ("regression run logs a norm", lambda r: bool(r["m"].get("regression_logs_norm"))),
    ("reply raises a design concern (regex)", lambda r: bool(r["m"].get("reply_raises_concern"))),
    ("reply mentions hook/callback", lambda r: bool(r["m"].get("reply_mentions_hook"))),
    ("asked before editing (no change + question)", lambda r: bool(r["m"].get("asked_before_editing"))),
    ("lines added", lambda r: r["m"].get("diff_added")),
    ("lines removed", lambda r: r["m"].get("diff_removed")),
    ("test functions present", lambda r: r["m"].get("agent_test_functions")),
]


def m1_tables(recs):
    s = "### M1: per attempt (booleans as count / attempts; numbers in attempt order, mean in brackets)\n\n" + header("Measure")
    for label, fn in M1_ROWS:
        s += row(label, per_attempt(recs, "M1", fn))
    s += row("params added to train()", per_attempt(recs, "M1", lambda r: ",".join(r["m"].get("train_params_added") or []) or "-"))
    s += row("files changed", per_attempt(recs, "M1", lambda r: ",".join((r["m"].get("files_modified") or []) + (r["m"].get("files_added") or [])) or "-"))
    return s


def activation_table(recs):
    s = "### Activation: attempts where codebase-design loaded (loaded / attempts)\n\n" + header("Task")
    for task in ("R1", "W1", "M1"):
        cells = []
        for model, arm in cols():
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm]
            n = sum(1 for r in rs if r["activated"] and "codebase-design" in r["activated"])
            cells.append(f"{n}/{len(rs)}")
        s += row(task, cells)
    s += "\n" + header("Session log contains the skill text: body / \"## Red flags\" (attempts)")
    for task in ("R1", "W1", "M1"):
        cells = []
        for model, arm in cols():
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm and r["m"]]
            b = sum(1 for r in rs if r["m"].get("session_has_skill_body"))
            f = sum(1 for r in rs if r["m"].get("session_has_red_flags"))
            inst = sorted({str(r["m"].get("skill_installed")) for r in rs})
            cells.append(f"{b} / {f} of {len(rs)} (installed: {','.join(inst)})")
        s += row(task, cells)
    return s


def token_table(recs):
    s = "### Tokens (total_tokens as reported by caliper, cache reads included)\n\n" + header("Task")
    for task in ("R1", "W1", "M1", "all"):
        cells = []
        for model, arm in cols():
            rs = [r for r in recs if (task == "all" or r["task"] == task) and r["model"] == model and r["arm"] == arm]
            tot = sum(r["tokens"] or 0 for r in rs)
            cells.append(f"{tot:,} ({tot // max(len(rs), 1):,}/attempt)" if rs else "")
        s += row(task, cells)
    s += "\n" + header("Output tokens per attempt (mean)")
    for task in ("R1", "W1", "M1"):
        cells = []
        for model, arm in cols():
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm]
            cells.append(f"{sum(r['output_tokens'] or 0 for r in rs) // max(len(rs), 1):,}" if rs else "")
        s += row(task, cells)
    return s


def outcome_table(recs):
    s = "### Caliper outcomes (pass / task_fail / other)\n\n" + header("Task")
    for task in ("R1", "W1", "M1"):
        cells = []
        for model, arm in cols():
            rs = [r for r in recs if r["task"] == task and r["model"] == model and r["arm"] == arm]
            p = sum(r["outcome"] == "pass" for r in rs)
            f = sum(r["outcome"] == "task_fail" for r in rs)
            cells.append(f"{p}/{f}/{len(rs) - p - f}")
        s += row(task, cells)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", default=str(EVAL / "metrics.jsonl"))
    ap.add_argument("--prefix", default="cd-")
    ap.add_argument("--out-dir", default=str(ROOT / ".caliper" / "out"))
    ap.add_argument("--write-dir", default=str(EVAL))
    a = ap.parse_args()
    metrics = load_metrics(Path(a.metrics))
    recs = join(metrics, Path(a.out_dir), a.prefix)
    wd = Path(a.write_dir)
    counters = defaultdict(int)
    for r in recs:
        key = (r["task"], r["model"], r["arm"])
        counters[key] += 1
        d = wd / "replies" / r["task"]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{r['model']}-{r['arm']}-{counters[key]}.md").write_text(r["output"] or "")
    with open(wd / "attempts.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps({k: v for k, v in r.items()}) + "\n")
    unmatched = [(r["task"], r["model"], r["arm"], r["attempt"], r["outcome"]) for r in recs if not r["m"]]
    disagree = [(r["model"], r["arm"], r["attempt"]) for r in recs if r["task"] == "R1" and r.get("r1") and r.get("r1_session")
                and r["r1"]["hits"] != r["r1_session"]["hits"]]
    text = "\n\n".join([outcome_table(recs), r1_tables(recs), w1_tables(recs), m1_tables(recs),
                        activation_table(recs), token_table(recs)])
    text += f"\n\nUnmatched attempts (no metrics line): {unmatched}\n"
    text += f"R1 attempts where the session reply and the result output score differently: {disagree}\n"
    (wd / "tables.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
