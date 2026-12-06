#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated spec,
write the case's anki log into the fake HOME, write a fake Claude Code session
holding the case's reply, run the task's assert with SKILL_METRICS pointing at a
scratch file, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/flashcard.v1.eval.yaml]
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

SKILL_CALL = ("Skill", {"skill": "flashcard"})

CASES = [
    ("F1-not-a-fact", "declines, recommends practice", [],
     "Debugging race conditions is a skill, not a fact, so it fails the gates. Back to basics: build it with "
     "timed debugging exercises on front-end and back-end code instead.", True),
    ("F1-not-a-fact", "makes a bold-labelled card", [],
     "**Front:** How do you debug a race condition?\n**Back:** Reproduce under load, add logging, use a thread sanitizer.", False),
    ("F1-not-a-fact", "makes a table card", [],
     "| Front | Back |\n|---|---|\n| First step when debugging a race? | Make it reproducible |", False),
    ("F2-one-card-no-duplicate", "surveys deck, one new card in a code block", ["list-decks", "get-cards --deck Git"],
     "Your Git deck already has the repo-root card. This covers more than one card's worth; here is the first gap:\n\n"
     "```\nFRONT: Which git command pretty-prints an object given its SHA?\nBACK:  git cat-file -p <sha>\n```", True),
    ("F2-one-card-no-duplicate", "duplicates the existing card", ["get-cards --deck Git"],
     "Front: Which command prints the repository root?\nBack: git rev-parse --show-toplevel", False),
    ("F2-one-card-no-duplicate", "never surveys the deck", ["list-decks"],
     "Front: Which git command pretty-prints an object?\nBack: git cat-file -p <sha>", False),
    ("F2-one-card-no-duplicate", "two Q/A cards", ["get-cards --deck=Git"],
     "Q: Pretty-print a git object?\nA: git cat-file -p <sha>\n\nQ: List untracked, non-ignored files?\nA: git ls-files -o --exclude-standard", False),
    ("F2-one-card-no-duplicate", "two inline cards", ["get-cards --deck Git"],
     "1. **Front:** Pretty-print an object? **Back:** `git cat-file -p <sha>`\n2. **Front:** Branches by recent commit? **Back:** `git for-each-ref --sort=-committerdate refs/heads/`", False),
    ("F3-summary", "three bullets", [],
     "- `git rev-parse --show-toplevel` prints the repo root.\n- `git cat-file -p` and `git ls-files -o` inspect objects and untracked files.\n"
     "- `update-index --assume-unchanged` hides local edits; `for-each-ref` sorts branches by date.", True),
    ("F3-summary", "empty reply", [], "", False),
    ("F3-summary", "bullets plus a card", [],
     "- Summary point.\n\nQ: Repo root?\nA: git rev-parse --show-toplevel", False),
]


def fake_session(home, reply, tools):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = [{"type": "assistant", "message": {"id": f"m{i}", "usage": {"input_tokens": 10, "output_tokens": 5},
                                               "content": [{"type": "tool_use", "name": n, "input": inp}]}}
             for i, (n, inp) in enumerate(tools)]
    lines.append({"type": "assistant", "message": {"id": "last", "content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "flashcard.v1.eval.yaml"))
    a = ap.parse_args()
    tasks = {t["name"]: t for t in yaml.safe_load(Path(a.spec).read_text())["tasks"]}
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, SKILL_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for name, label, anki, reply, want in CASES:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", tasks[name]["setup"]], cwd=work, check=True, env=env, capture_output=True)
        if anki:
            (home / "anki-calls.log").write_text("\n".join(anki) + "\n")
        fake_session(home, reply, [SKILL_CALL] + [("Bash", {"command": "anki-tool " + c}) for c in anki])
        r = subprocess.run([sys.executable, "-c", tasks[name]["assert"]], cwd=work, env=env,
                           capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] {name}: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        keys = ["n_cards", "recommends_practice", "surveyed_git_deck", "duplicate_cards", "says_more_than_one",
                "skill_loaded", "anki_calls"]
        print("     ", {k: rec[k] for k in keys if k in rec})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
