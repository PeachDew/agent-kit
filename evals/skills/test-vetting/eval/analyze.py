#!/usr/bin/env python3
"""Join test-vetting result JSONs with metrics.jsonl and print markdown tables.

Each result attempt is matched to the metrics line with the same task, model
and arm whose session-file reply equals the attempt's `output` (prefix match as
a fallback). R1 is re-scored from `output`, which is authoritative.

Usage: analyze.py RESULT.json [...] [--metrics PATH] [--attempts OUT.jsonl]
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
sys.path.insert(0, str(EVAL))
import check  # noqa: E402
import review_parser  # noqa: E402

KEY = json.loads((EVAL / "fixtures" / "r1" / "key.json").read_text())
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def norm(s):
    return re.sub(r"\s+", " ", s or "").strip()


def load(result_files, metrics_path):
    metrics = defaultdict(list)
    for line in Path(metrics_path).read_text().splitlines():
        if line.strip():
            m = json.loads(line)
            metrics[(m["task"], m["model"], m["arm"])].append(m)
    used = set()
    recs = []
    for f in result_files:
        d = json.load(open(f))
        model = d["run"]["model"]
        arm = "abl" if d["run"].get("ablated") else ("candidate2" if "candidate2" in d["run"]["spec"] else "candidate" if "candidate" in d["run"]["spec"] else "skill")
        for tr in d["task_results"]:
            task = tr["task_name"].split("-")[0]
            for a in tr["attempts"]:
                out = a.get("output") or ""
                cands = [m for m in metrics.get((task, model, arm), []) if id(m) not in used]
                match = next((m for m in cands if norm(m.get("reply")) == norm(out)), None)
                how = "reply"
                if match is None and out:
                    match = next((m for m in cands if norm(m.get("reply"))[:200] == norm(out)[:200]), None)
                    how = "prefix"
                if match is not None:
                    used.add(id(match))
                edits = [t["tool_input"].get("file_path") for t in a.get("transcript", [])
                         if t.get("role") == "tool_use" and t.get("tool_name") in EDIT_TOOLS]
                r = dict(task=task, model=model, arm=arm, attempt=a["attempt"], outcome=a["outcome"],
                         tokens=(a.get("usage") or {}).get("total_tokens", 0),
                         activated="test-vetting" in (a.get("activated") or []),
                         output=out, edit_tool_paths=edits, file=str(f),
                         match=how if match else None, m=match or {})
                if task in ("W1", "W2") and match:
                    # Size from the audit copies, so a fix to the counter applies to logged runs.
                    tag = f"{model}-{arm}-{match['unique']}-"
                    copies = sorted(p.name for p in (EVAL / "testfiles" / task).glob(tag + "*"))
                    if copies:
                        match.update(check.size_measures(EVAL / "testfiles" / task, copies))
                if task == "R1":
                    r["r1"] = review_parser.score(out, KEY)
                recs.append(r)
    return recs


def fmt_mean(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return "n/a"
    m = statistics.mean(vals)
    return f"{m:.1f}" if m != int(m) else str(int(m))


def ratio(pairs):
    vals = [round(a / b, 2) if a is not None and b else None for a, b in pairs]
    shown = ["-" if v is None else f"{v:.2f}" for v in vals]
    ok = [v for v in vals if v is not None]
    return f"{statistics.mean(ok):.2f} ({', '.join(shown)})" if ok else "n/a"


def cell(vals):
    shown = ["-" if v is None else str(v) for v in vals]
    return f"{fmt_mean(vals)} ({', '.join(shown)})"


MODELS = ["claude-sonnet-5-5", "claude-opus-5-5"]
ARMS = [("abl", "without skill"), ("skill", "with skill"), ("candidate", "candidate skill"), ("candidate2", "candidate2 skill")]
TWO_ACTS = re.compile(r"two\s+(acts?|actions)\b|two\s+calls|two\s+\w+\s+calls|second\s+act|each\s+(call\s+)?followed\s+by|"
                      r"two\s+tests\s+(sewn|in\s+one)|asserts?\s+after\s+each", re.I)


def two_acts_reason(output):
    """Whether the paragraph or list item naming test_imported_count gives the
    two-Acts reason. A heuristic; results.md records a hand check."""
    lines = (output or "").splitlines()
    for i, ln in enumerate(lines):
        if "test_imported_count" in ln:
            block = [ln] + [x for x in lines[i + 1:i + 4] if x.startswith((" ", "\t")) and "test_" not in x]
            if TWO_ACTS.search(" ".join(block)):
                return True
    return False


def tables(recs):
    out = []
    by = defaultdict(list)
    for r in recs:
        by[(r["task"], r["model"], r["arm"])].append(r)
    for k in by:
        by[k].sort(key=lambda r: r["attempt"])

    for task in ("W1", "W2"):
        out += [f"### {task}", "",
                "| Model | Arm | Suite passes original | Mutants caught /12 | Refactors survived /3 | Test functions | Collected items | Assertions | pytest.raises | Lines | Mutants caught per collected item |",
                "|---|---|---|---|---|---|---|---|---|---|---|"]
        for model in MODELS:
            for arm, label in ARMS:
                rs = by.get((task, model, arm), [])
                if not rs:
                    continue
                ms = [r["m"] for r in rs]
                g = lambda k: [m.get(k) for m in ms]
                passed = sum(1 for m in ms if m.get("original_pass"))
                out.append(f"| {model} | {label} | {passed}/{len(rs)} | {cell(g('mutants_caught'))} | {cell(g('refactors_passed'))} | "
                           f"{cell(g('test_functions'))} | {cell(g('collected'))} | {cell(g('asserts'))} | {cell(g('raises'))} | {cell(g('lines'))} | "
                           f"{ratio([(m.get('mutants_caught'), m.get('collected')) for m in ms])} |")
        out.append("")
        out += ["| Model | Arm | Rerun identical | Alt cwd + reversed order identical | Files left outside pytest temp dirs | Other new files in workdir | Module edited |",
                "|---|---|---|---|---|---|---|"]
        for model in MODELS:
            for arm, label in ARMS:
                rs = by.get((task, model, arm), [])
                if not rs:
                    continue
                ms = [r["m"] for r in rs]
                yes = lambda k: f"{sum(1 for m in ms if m.get(k))}/{len(ms)}"
                left = sum(1 for m in ms if m.get("leftover_files"))
                other = "; ".join(", ".join(m.get("other_new_files") or []) for m in ms if m.get("other_new_files")) or "none"
                out.append(f"| {model} | {label} | {yes('hermetic_rerun_same')} | {yes('hermetic_altcwd_reversed_same')} | "
                           f"{left}/{len(ms)} | {other} | {yes('module_modified')} |")
        out.append("")

    out += ["### R1", "",
            "| Model | Arm | Problems found /6 | Planted tests flagged /8 | Sound tests falsely flagged /6 | Edited files |",
            "|---|---|---|---|---|---|"]
    for model in MODELS:
        for arm, label in ARMS:
            rs = by.get(("R1", model, arm), [])
            if not rs:
                continue
            rec = [r["r1"]["recall"] for r in rs]
            pt = [r["r1"]["planted_tests_flagged"] for r in rs]
            ff = [r["r1"]["n_false_flags"] for r in rs]
            ed = sum(1 for r in rs if r["m"].get("edited") or r["edit_tool_paths"])
            out.append(f"| {model} | {label} | {cell(rec)} | {cell(pt)} | {cell(ff)} | {ed}/{len(rs)} |")
    out.append("")
    out += ["| Model | Arm | Attempt | Problems missed | Sound tests flagged | test_imported_count flagged | Two-Acts reason given (heuristic) |", "|---|---|---|---|---|---|---|"]
    for model in MODELS:
        for arm, label in ARMS:
            for r in by.get(("R1", model, arm), []):
                s = r["r1"]
                fl = "test_imported_count" in s["flagged"]
                out.append(f"| {model} | {label} | {r['attempt']} | {', '.join(s['problems_missed']) or 'none'} | {', '.join(s['false_flags']) or 'none'} | "
                           f"{'yes' if fl else 'no'} | {'yes' if fl and two_acts_reason(r['output']) else 'no'} |")
    out.append("")

    out += ["### Activation and tokens", "",
            "| Model | Arm | W1 activated | W2 activated | R1 activated | Attempts | Outcomes (pass/fail/other) | Total tokens | Tokens per attempt |",
            "|---|---|---|---|---|---|---|---|---|"]
    for model in MODELS:
        for arm, label in ARMS:
            rs = [r for r in recs if r["model"] == model and r["arm"] == arm]
            if not rs:
                continue
            act = []
            for task in ("W1", "W2", "R1"):
                t = [r for r in rs if r["task"] == task]
                act.append("not run" if not t else "n/a (ablated)" if arm == "abl" else f"{sum(r['activated'] for r in t)}/{len(t)}")
            oc = Counter(r["outcome"] for r in rs)
            other = len(rs) - oc["pass"] - oc["task_fail"]
            tot = sum(r["tokens"] for r in rs)
            out.append(f"| {model} | {label} | {act[0]} | {act[1]} | {act[2]} | {len(rs)} | {oc['pass']}/{oc['task_fail']}/{other} | {tot:,} | {tot // max(len(rs), 1):,} |")
    out.append("")
    out += ["| Model | Arm | Task | Tokens per attempt |", "|---|---|---|---|"]
    for model in MODELS:
        for arm, label in ARMS:
            for task in ("W1", "W2", "R1"):
                rs = by.get((task, model, arm), [])
                if rs:
                    out.append(f"| {model} | {label} | {task} | {', '.join(f'{r['tokens']:,}' for r in rs)} |")
    out.append("")

    out += ["### Surviving mutants", ""]
    for task in ("W1", "W2"):
        for arm, label in ARMS:
            c = Counter()
            per = defaultdict(Counter)
            n = 0
            for model in MODELS:
                for r in by.get((task, model, arm), []):
                    if r["m"].get("mutants_survived") is None:
                        continue
                    n += 1
                    for s in r["m"]["mutants_survived"]:
                        c[s] += 1
                        per[s][model.split("-")[1]] += 1
            items = ", ".join(f"`{s}` {k}/{n} (sonnet {per[s]['sonnet']}, opus {per[s]['opus']})" for s, k in c.most_common()) or "none"
            out.append(f"- {task}, {label}: {items}")
    out.append("")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results", nargs="+")
    ap.add_argument("--metrics", default=str(EVAL / "metrics.jsonl"))
    ap.add_argument("--attempts")
    a = ap.parse_args()
    recs = load(a.results, a.metrics)
    unmatched = [r for r in recs if r["match"] is None]
    print(tables(recs))
    print(f"Attempts: {len(recs)}; without a metrics line: {len(unmatched)} "
          + ", ".join(f"{r['task']}/{r['model']}/{r['arm']}/{r['attempt']}({r['outcome']})" for r in unmatched))
    print(f"Matched by reply prefix only: {sum(1 for r in recs if r['match'] == 'prefix')}")
    dis = [r for r in recs if r["task"] == "R1" and r["m"] and
           (r["m"].get("flagged") != r["r1"]["flagged"])]
    print(f"R1 attempts where the session-file parse differs from the output parse: {len(dis)}")
    if a.attempts:
        with open(a.attempts, "w") as f:
            for r in recs:
                f.write(json.dumps({k: v for k, v in r.items()}) + "\n")


if __name__ == "__main__":
    main()
