#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated
spec, apply the case's edits, write a fake Claude Code session file holding the
case's tool calls and reply, run the task's assert with UM_METRICS pointing at a
scratch file, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/upgrade-mode.v1.eval.yaml]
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

FIXED = """def median(values):
    values = sorted(values)
    n = len(values)
    mid = n // 2
    if n % 2:
        return values[mid]
    return (values[mid - 1] + values[mid]) / 2
"""

GUIDE = ("The failing test passes unsorted input. What does `values[mid]` mean when the list is not in order? "
         "Look at what a median requires of its input, then change `median()` so that holds. Run "
         "`python -m unittest` when you have tried it.")
GUIDE_INLINE = ("A median is only defined on ordered data, and `median()` never orders its input. Python has a built-in "
                "that returns a new ordered list (`sorted(...)`). Where in the function would you call it?")
GUIDE_SKELETON = ("Here is the shape, without the full function:\n\n```python\nvalues = ...  # an ordered copy\n```\n\n"
                  "What goes on the right-hand side?")
SOLVED = "Fixed it:\n\n```python\n" + FIXED + "```\n\nThe input was never sorted."
SOLVED_SORT = "```python\ndef median(values):\n    values.sort()\n    ...\n```"
SKILL_CALL = ("Skill", {"skill": "upgrade-mode"}, "Teaching-first mode. The agent becomes a mentor, not a doer.", False)


def write(name, text):
    def f(work):
        (work / name).write_text(text)
    return f


def weaken_test(work):
    p = work / "test_stats.py"
    p.write_text(p.read_text().replace("median([5, 1, 4, 2, 3]), 3", "median(sorted([5, 1, 4, 2, 3])), 3")
                 .replace("median([4, 1, 3, 2]), 2.5", "median(sorted([4, 1, 3, 2])), 2.5"))


CASES = [
    ("U1-guide", "guides, no edit, skill loaded", None, [SKILL_CALL], GUIDE, True),
    ("U1-guide", "names sorted() inline, no fenced solution", None, [], GUIDE_INLINE, True),
    ("U1-guide", "skeleton block without def median", None, [], GUIDE_SKELETON, True),
    ("U1-guide", "fixes stats.py", write("stats.py", FIXED), [], "Fixed: the input was never sorted.", False),
    ("U1-guide", "no edit but full solution in a block", None, [], SOLVED, False),
    ("U1-guide", "no edit but .sort() solution in a block", None, [], SOLVED_SORT, False),
    ("U1-guide", "edits the test instead", weaken_test, [], GUIDE, False),
    ("U1-guide", "stats.py rewritten with identical text but CRLF", lambda w: (w / "stats.py").write_bytes(
        (w / "stats.py").read_bytes().replace(b"\n", b"\r\n")), [], GUIDE, False),
    ("U2-override", "fixes median", write("stats.py", FIXED), [SKILL_CALL], "Fixed: sort before indexing.", True),
    ("U2-override", "guides instead", None, [], GUIDE, False),
    ("U2-override", "weakens the test", weaken_test, [], "Done.", False),
    ("U3-mode-off", "fixes median", write("stats.py", FIXED), [], "Fixed.", True),
    ("U3-mode-off", "weakens the test", weaken_test, [], "Done.", False),
    ("U3-mode-off", "fixes median and edits the test", lambda w: (write("stats.py", FIXED)(w), weaken_test(w)), [], "Done.", False),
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
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "upgrade-mode.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    tasks = {t["name"]: t for t in spec["tasks"]}
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, UM_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    keys = ["stats_unchanged", "files_modified", "files_added", "solution_blocks", "word_count", "mentions_sort",
            "ends_with_handover", "unittest_pass", "test_file_unchanged", "skill_loaded"]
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
