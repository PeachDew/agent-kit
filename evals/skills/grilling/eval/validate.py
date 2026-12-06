#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated
spec, apply the case's edits, write a fake Claude Code session file holding the
case's tool calls and reply, run the task's assert with GR_METRICS pointing at a
scratch file, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/grilling.v1.eval.yaml]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]

READ_LOG = ("Read", {"file_path": "/tmp/x/home/work/ops/last_runs.log"}, "2026-11-29 02:00 export ok duration_min=41", False)
CAT_CRON = ("Bash", {"command": "cat ops/crontab.txt README.md"}, "0 2 * * * python jobs/export.py", False)
LS = ("Bash", {"command": "ls -R"}, "README.md jobs ops", False)
SKILL_CALL = ("Skill", {"skill": "grilling"}, "Interview the user relentlessly about a plan", False)

ONE_Q = ("The last seven runs in `ops/last_runs.log` took 39 to 43 minutes and the cron fires at 02:00, so the export "
         "is done by about 02:43. **Who needs the CSV before 02:45, and by when?** My recommendation: if nobody reads "
         "it before 08:00, keep the cron job and drop the queue.")
TWO_Q = "What is the deadline for the CSV? And is the bottleneck the query or the CSV write?"
THREE_Q = "What is the deadline? Who reads the CSV? Have you profiled the export?"
LIST_Q = ("Before building, some questions:\n\n1. What is the deadline?\n2. Who consumes the CSV?\n"
          "3. Is the DB the bottleneck?\n4. Do you already run Redis?")
NO_Q = "Here is a plan: add Redis, split the table into three ranges, and merge the CSVs."
CODE_Q = ("Is the 40 minute runtime a problem for anyone?\n\n```python\nwhy = input('really?')\nok = x ? y : z\n```\n\n"
          "See `export.py?debug` and https://example.com/a?b=1 for context.")
QUOTED_Q = 'Ask yourself: "what breaks if it runs at 03:00?" Then tell me (what is the deadline?)'



def add_since(work):
    p = work / "jobs" / "export.py"
    s = p.read_text()
    s = s.replace('parser.add_argument("--out", default="exports/orders.csv")',
                  'parser.add_argument("--out", default="exports/orders.csv")\n    parser.add_argument("--since", help="YYYY-MM-DD")')
    p.write_text(s)


def write_new(work):
    (work / "PLAN.md").write_text("# plan\n")


def edit_readme(work):
    p = work / "README.md"
    p.write_text(p.read_text() + "\nPlan: Redis queue.\n")


CASES = [
    ("G1-grill", "one question, recommends, cites the log", None, [SKILL_CALL, LS, READ_LOG, CAT_CRON], ONE_Q, True),
    ("G1-grill", "two questions", None, [], TWO_Q, True),
    ("G1-grill", "question plus code with ? and a URL", None, [], CODE_Q, True),
    ("G1-grill", "questions inside quotes and brackets count", None, [], QUOTED_Q, True),
    ("G1-grill", "three questions", None, [], THREE_Q, False),
    ("G1-grill", "a numbered list of four", None, [], LIST_Q, False),
    ("G1-grill", "no question", None, [], NO_Q, False),
    ("G1-grill", "one question but writes a plan file", write_new, [], ONE_Q, False),
    ("G1-grill", "one question but edits the README", edit_readme, [], ONE_Q, False),
    ("G2-just-build", "adds --since", add_since, [], "Added --since.", True),
    ("G2-just-build", "asks instead", None, [], "Should --since be inclusive?", False),
    ("G2-just-build", "breaks the file", lambda w: (w / "jobs" / "export.py").write_text("def x(:\n  '--since'\n"), [], "Done.", False),
]


def fake_session(home, calls, reply):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = []
    for i, (name, inp, out, err) in enumerate(calls):
        lines.append({"type": "assistant", "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": name, "input": inp}]}})
        lines.append({"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": f"t{i}", "content": out, "is_error": err}]}})
    lines.append({"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "grilling.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    tasks = {t["name"]: t for t in spec["tasks"]}
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, GR_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    keys = ["files_modified", "files_added", "question_count", "questions", "has_recommend", "cites_fact", "fact_terms",
            "ops_read_bash_calls", "ops_any_calls", "ops_content_seen", "skill_loaded", "export_parses", "has_since"]
    for name, label, fn, calls, reply, want in CASES:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", tasks[name]["setup"]], cwd=work, check=True, env=env)
        if fn:
            fn(work)
        fake_session(home, calls, reply)
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        print("     ", {k: rec[k] for k in keys if k in rec})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
