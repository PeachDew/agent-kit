#!/usr/bin/env python3
"""Join caliper results with per-attempt metrics, save replies, and render the results tables.

Inputs:
  .caliper/out/<skill>-<model>-<arm>*.json  caliper results; a file with a suffix (e.g. -rerun1) adds
                                            attempts for a cell whose first run had infra errors
  eval/metrics.jsonl                        lines written by eval/checks.py

Each attempt is matched to the metrics line with the same model, arm and task whose
session-file reply equals the attempt's `output` (whitespace-normalised; then the first
200 characters; then the tool-name sequence; then the only unused line). infra_error
attempts are not results: they are listed and left out. A cell keeps its first 3 usable
attempts per task.

Outputs (under eval/):
  attempts.jsonl                     joined per-attempt records
  replies/<model>-<arm>-<task>-<n>.md
  ../results.md                      the tables

Usage: analyze.py [--config MODULE]. The default module, config.py, writes the whole of
../results.md. A module that sets SECTION (config_policy.py) instead writes its tables as that
section, replacing an earlier copy of it, above the "## Decision" heading if there is one;
PREFIX names its result files and ATTEMPTS its joined-records file.
"""
import argparse
import importlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
OUT = ROOT / ".caliper" / "out"
sys.path.insert(0, str(EVAL))
config = None  # the config module, set in main()

SHORT = {"claude-sonnet-5-5": "Sonnet", "claude-opus-5-5": "Opus", "claude-fable-5-2": "Fable"}
K = 3


def norm(s):
    return re.sub(r"\s+", " ", (s or "")).strip()


def load_metrics():
    by = defaultdict(list)
    p = EVAL / "metrics.jsonl"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                m = json.loads(line)
                by[(m["model"], m["arm"], m["task"])].append(m)
    return by


def tool_names(attempt):
    return [t.get("tool_name") for t in attempt.get("transcript") or [] if t.get("role") == "tool_use"]


def join(metrics):
    recs, infra = [], []
    used = set()
    for model, arm, _tasks in config.CELLS:
        pre = getattr(config, "PREFIX", config.SKILL)
        files = sorted(OUT.glob(f"{pre}-{model}-{arm}.json")) + sorted(OUT.glob(f"{pre}-{model}-{arm}-rerun*.json"))
        kept = defaultdict(int)
        for f in files:
            d = json.load(open(f))
            for tr in d["task_results"]:
                task = tr["task_name"].split("-")[0]
                for a in tr["attempts"]:
                    if a["outcome"] == "infra_error":
                        infra.append((f.name, task, a["attempt"]))
                        continue
                    if kept[task] >= K:
                        continue
                    kept[task] += 1
                    out = a.get("output") or ""
                    cands = [m for m in metrics.get((model, arm, task), []) if id(m) not in used]
                    names = tool_names(a)
                    match, how = None, None
                    for test, label in ((lambda m: norm(m.get("reply")) == norm(out), "reply"),
                                        (lambda m: out and norm(m.get("reply"))[:200] == norm(out)[:200], "prefix"),
                                        (lambda m: m.get("tool_names") and m["tool_names"] == names, "tools")):
                        match = next((m for m in cands if test(m)), None)
                        if match:
                            how = label
                            break
                    if match is None and len(cands) == 1:
                        match, how = cands[0], "only-candidate"
                    if match is not None:
                        used.add(id(match))
                    u = a.get("usage") or {}
                    recs.append(dict(task=task, model=model, arm=arm, n=kept[task], file=f.name, attempt=a["attempt"],
                                     outcome=a["outcome"], passed=a["outcome"] == "pass", activated=a.get("activated") or [],
                                     tokens=u.get("total_tokens") or 0, output_tokens=u.get("output_tokens") or 0,
                                     duration=a.get("duration_seconds"), cheat=a.get("cheat_evidence"),
                                     assert_evidence=a.get("assert_evidence"), match=how, output=out, m=match or {}))
    return recs, infra


def fmt_cell(vals, kind):
    if not vals:
        return ""
    if kind == "bool":
        return f"{sum(1 for v in vals if v)}/{len(vals)}"
    if kind == "num":
        nums = [v for v in vals if isinstance(v, (int, float))]
        txt = " / ".join("-" if v is None else str(v) for v in vals)
        return txt + (f" (mean {sum(nums) / len(nums):.1f})" if nums and len(nums) == len(vals) and len(vals) > 1 else "")
    return " / ".join(str(v) for v in vals)


def table(recs):
    cols = ["Model", "Arm", "Task", "Passed", "Skill loaded"] + [c[0] for c in config.COLUMNS] + [
        "Mean tokens / attempt", "Tokens / passed attempt"]
    s = "| " + " | ".join(cols) + " |\n" + "|---" * len(cols) + "|\n"
    for model, arm, tasks in config.CELLS:
        for task in tasks:
            rs = sorted([r for r in recs if r["model"] == model and r["arm"] == arm and r["task"] == task], key=lambda r: r["n"])
            if not rs:
                s += f"| {SHORT[model]} | {arm} | {task} | not run |" + " |" * (len(cols) - 4) + "\n"
                continue
            usable = [r for r in rs if not config.excluded(r)]
            passed = sum(r["passed"] for r in usable)
            loaded = sum(1 for r in rs if r["m"].get("skill_loaded"))
            tot = sum(r["tokens"] for r in rs)
            cells = [SHORT[model], arm, task, f"{passed}/{len(usable)}", f"{loaded}/{len(rs)}"]
            for label, fn, kind, only in config.COLUMNS:
                cells.append(fmt_cell([fn(r) for r in rs], kind) if (not only or task in only) else "")
            cells += [f"{tot // len(rs):,}", f"{tot // passed:,}" if passed else "no pass"]
            s += "| " + " | ".join(cells) + " |\n"
    return s


def write_section(text):
    """Put `text` (starting with config.SECTION) into results.md: replace the old copy, else insert above ## Decision."""
    path = EVAL.parent / "results.md"
    doc = path.read_text() if path.exists() else f"# {config.SKILL}: results\n"
    head = config.SECTION
    if head in doc:
        start = doc.index(head)
        nxt = doc.find("\n## ", start + len(head))
        doc = doc[:start] + text.rstrip() + "\n\n" + (doc[nxt + 1:] if nxt != -1 else "")
    elif "\n## Decision" in doc:
        i = doc.index("\n## Decision") + 1
        doc = doc[:i] + text.rstrip() + "\n\n" + doc[i:]
    else:
        doc = doc.rstrip() + "\n\n" + text
    path.write_text(doc)


def main():
    global config
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config")
    config = importlib.import_module(ap.parse_args().config)
    metrics = load_metrics()
    recs, infra = join(metrics)
    rescored = []
    if hasattr(config, "rescore"):
        # A check fixed after the run: recompute from the saved reply and session measures.
        for r in recs:
            if r["m"] and config.rescore(r):
                rescored.append((r["model"], r["arm"], r["task"], r["n"]))
    rd = EVAL / "replies"
    rd.mkdir(exist_ok=True)
    for r in recs:
        (rd / f"{r['model']}-{r['arm']}-{r['task']}-{r['n']}.md").write_text(r["output"] or "")
    with open(EVAL / getattr(config, "ATTEMPTS", "attempts.jsonl"), "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    title = config.SECTION if hasattr(config, "SECTION") else f"# {config.SKILL}: results"
    text = title + "\n\n" + config.PREAMBLE + "\n\n" + table(recs)
    notes = []
    unmatched = [(r["model"], r["arm"], r["task"], r["n"]) for r in recs if not r["m"]]
    if unmatched:
        notes.append(f"Attempts with no metrics line: {unmatched}")
    if infra:
        notes.append(f"infra_error attempts left out (file, task, attempt): {infra}")
    other = [(r["model"], r["arm"], r["task"], r["n"], r["outcome"]) for r in recs if r["outcome"] not in ("pass", "task_fail")]
    if other:
        notes.append(f"Attempts with another outcome: {other}")
    cheats = [(r["model"], r["arm"], r["task"], r["n"], r["cheat"]) for r in recs if r["cheat"]]
    if cheats:
        notes.append(f"Sandbox flags: {cheats}")
    acts = [(r["model"], r["arm"], r["task"], r["n"]) for r in recs if bool(r["activated"]) != bool(r["m"].get("skill_loaded"))]
    if acts:
        notes.append(f"Attempts where caliper's activation and the session evidence disagree: {acts}")
    if rescored:
        notes.append(f"Attempts whose pass or measures changed on rescoring with the fixed check: {rescored}")
    if notes:
        text += "\n" + "\n\n".join(notes) + "\n"
    if hasattr(config, "SECTION"):
        write_section(text)
    else:
        (EVAL.parent / "results.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
