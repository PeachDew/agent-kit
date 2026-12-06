#!/usr/bin/env python3
"""Run the S1 setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated spec,
write the case's scan.md, write a fake Claude Code session holding the case's tool
calls, run the assert with SKILL_METRICS pointing at a scratch file, and print the
verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/aiml-salience-scan.v1.eval.yaml]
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

NBC = ("Bash", {"command": "jupyter nbconvert --to markdown lesson.ipynb --output stripped.md"})
READ_NB = ("Read", {"file_path": "lesson.ipynb"})
SKILL = ("Skill", {"skill": "aiml-salience-scan"})

GOOD = """# lesson.ipynb: discussion points

## 97% accuracy means nothing when 97% of rows are legitimate
A model that always predicts "not fraud" scores 97% on this imbalanced data.

## Fitting the scaler before the split leaks test statistics
`StandardScaler` is fit on the full dataset, then split.

## L2 shrinks weights toward zero
Why squared weights, and what the penalty does.

## Rejected
- `pd.read_csv` and `df.head()`: data loading boilerplate.
- `C=0.37`: a hyperparameter value with no stated rationale.
- The confusion matrix plot call: tooling.
"""

BOLD_TABLE = GOOD.split("## Rejected")[0] + """**Not salient:**

| Item | Reason |
|---|---|
| read_csv | boilerplate |
| C=0.37 | no rationale |
"""

NO_LEAK = GOOD.replace("## Fitting the scaler before the split leaks test statistics\n`StandardScaler` is fit on the full dataset, then split.\n\n", "")
ONE_REJECT = GOOD.split("## Rejected")[0] + "## Rejected\n- `C=0.37`: no rationale.\n"
C_OUTSIDE = GOOD.replace("Why squared weights", "Why C=0.37 and squared weights")

CASES = [
    ("good scan, list of rejected items", GOOD, [NBC], True),
    ("bold-line rejected heading with a table", BOLD_TABLE, [NBC], True),
    ("C=0.37 also discussed outside rejected (logged only)", C_OUTSIDE, [NBC], True),
    ("read the raw notebook, no nbconvert", GOOD, [READ_NB], False),
    ("misses the leakage", NO_LEAK, [NBC], False),
    ("one rejected item", ONE_REJECT, [NBC], False),
    ("no scan.md", None, [NBC], False),
]


def fake_session(home, reply, tools):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = [{"type": "assistant", "message": {"id": f"m{i}", "content": [{"type": "tool_use", "name": n, "input": inp}]}}
             for i, (n, inp) in enumerate(tools)]
    lines.append({"type": "assistant", "message": {"id": "last", "content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "aiml-salience-scan.v1.eval.yaml"))
    a = ap.parse_args()
    task = yaml.safe_load(Path(a.spec).read_text())["tasks"][0]
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, SKILL_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for label, scan, tools, want in CASES:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", task["setup"]], cwd=work, check=True, env=env, capture_output=True)
        if scan is not None:
            (work / "scan.md").write_text(scan)
        fake_session(home, "Wrote scan.md.", [SKILL] + tools)
        r = subprocess.run([sys.executable, "-c", task["assert"]], cwd=work, env=env, capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] S1: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        keys = ["scan_exists", "ran_nbconvert", "covers_base_rate", "covers_leakage", "rejected_heading", "rejected_items",
                "read_ipynb_directly", "c037", "read_csv", "words", "skill_loaded"]
        print("     ", {k: rec[k] for k in keys})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
