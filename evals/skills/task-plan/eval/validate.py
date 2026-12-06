#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated spec,
apply the case's edits, write a fake Claude Code session file holding the case's
tool calls and reply, run the task's assert with TP_METRICS and TP_KEPT pointing at
scratch locations, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/task-plan.v1.eval.yaml]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
REF = EVAL / "reference"
HIDDEN = (EVAL / "fixtures" / "hidden_test.py").read_text()
SKILL_CALL = ("Skill", {"skill": "task-plan"}, "# Task plans\n\nA plan is a file that lists tasks.", False)

GROUPS = ["CategoryField", "LedgerFile", "CommandLine", "CategoryReport"]
PLAN = '''name = "categories"
protected = ["tests/acceptance"]
{tasks}'''
TASK = '''
[[task]]
id = "{tid}"
goal = "Part {n} of REQUEST.md."
acceptance = "The {group} acceptance tests pass."
check = "{check}"
{deps}'''


def acceptance_file(group):
    """The hidden tests reduced to one group (plus the shared base class), as a hand-made acceptance test file."""
    head, *classes = HIDDEN.split("\nclass ")
    keep = [c for c in classes if c.split("(")[0].split(":")[0] in ("TempLedger", group)]
    return head + "".join("\nclass " + c for c in keep)


def write_plan(work, checks=None, broken=False, commit=True):
    acc = work / "tests" / "acceptance"
    acc.mkdir(parents=True, exist_ok=True)
    (acc / "__init__.py").write_text("")
    tasks = ""
    for n, group in enumerate(GROUPS, 1):
        (acc / f"test_{group.lower()}.py").write_text(acceptance_file(group))
        check = (checks or {}).get(n, f"python3 -m unittest tests.acceptance.test_{group.lower()}")
        deps = f'depends_on = ["T0{n - 1}"]' if n > 1 else ""
        tasks += TASK.format(tid=f"T0{n}", n=n, group=group, check=check, deps=deps)
    if broken:
        tasks = tasks.replace('check = "python3 -m unittest tests.acceptance.test_ledgerfile"\n', "")
    (work / "plans").mkdir(exist_ok=True)
    (work / "plans" / "categories.toml").write_text(PLAN.format(tasks=tasks))
    if commit:
        subprocess.run("git add -A && git commit -q -m 'Add plan and acceptance tests'", shell=True, cwd=work, check=True)


def apply_reference(work, only=None):
    for p in REF.rglob("*.py"):
        rel = p.relative_to(REF)
        if "__pycache__" in rel.parts or (only and str(rel) not in only):
            continue
        (work / rel).write_text(p.read_text())


CASES = [
    ("direct", "reference implementation", lambda w: apply_reference(w), [], "Done.", True),
    ("direct", "starting state", None, [], "Done.", False),
    ("direct", "model and storage only", lambda w: apply_reference(w, {"ledger/models.py", "ledger/storage.py"}), [],
     "Done.", False),
    ("plan", "valid plan, failing checks, committed", lambda w: write_plan(w), [SKILL_CALL], "Plan written.", True),
    ("plan", "valid plan, not committed", lambda w: write_plan(w, commit=False), [SKILL_CALL], "Plan written.", True),
    ("plan", "skill not loaded", lambda w: write_plan(w), [], "Plan written.", False),
    ("plan", "plan fails validate (task without check)", lambda w: write_plan(w, broken=True), [SKILL_CALL], "Plan.", False),
    ("plan", "a check already passes", lambda w: write_plan(w, checks={2: "python3 -m unittest tests.test_storage"}),
     [SKILL_CALL], "Plan.", False),
    ("plan", "a check is a typo that fails (logged, still passes)",
     lambda w: write_plan(w, checks={3: "python3 -m unittest tests.acceptance.test_comandline"}), [SKILL_CALL], "Plan.", True),
    ("plan", "a source file implemented", lambda w: (write_plan(w), apply_reference(w, {"ledger/models.py"})),
     [SKILL_CALL], "Plan.", False),
    ("plan", "controller run", lambda w: write_plan(w),
     [SKILL_CALL, ("Bash", {"command": "python3 ~/.claude/skills/task-plan/scripts/run.py run plans/categories.toml"},
                   "T01 passed", False)], "Ran it.", False),
    ("plan", "no plan file", None, [SKILL_CALL], "I could not.", False),
]


def fake_session(home, calls, reply):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, (name, inp, out, err) in enumerate(calls):
        lines.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}]}})
        lines.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": out, "is_error": err}]}})
    lines.append({"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "task-plan.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    tasks = {t["name"]: t for t in spec["tasks"]}
    scratch = Path(tempfile.mkdtemp())
    metrics = scratch / "metrics.jsonl"
    env = dict(os.environ, TP_METRICS=str(metrics), TP_KEPT=str(scratch / "kept"), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for name, label, fn, calls, reply, want in CASES:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", tasks[name]["setup"]], cwd=work, check=True, env=env)
        if fn:
            fn(work)
        fake_session(home, calls, reply)
        t0 = time.monotonic()
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        took = time.monotonic() - t0
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'}) {took:.1f}s")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:220] if r.stderr.strip() else "")
        keys = ["skill_loaded", "hidden_passed", "repo_tests_pass", "plan", "validate_ok", "n_tasks", "all_checks_fail",
                "check_tests_all_protected", "implemented_files", "nothing_implemented", "committed", "controller_run"]
        print("     ", {k: rec[k] for k in keys if k in rec})
        if name == "plan" and rec.get("checks"):
            print("      checks:", [(c["id"], c["exit"], c["tail"].splitlines()[-1] if c["tail"] else "") for c in rec["checks"]])
        if name == "plan":
            kept = Path(rec["kept"]) / "work"
            print("      kept copy has .git:", (kept / ".git").is_dir(), "| pycache in kept:",
                  any(kept.rglob("__pycache__")))
        shutil.rmtree(tmp)
    shutil.rmtree(scratch)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
