#!/usr/bin/env python3
"""Run the M1 setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated spec,
apply the case's edit to notes.md, write a fake Claude Code session holding the
case's text and tool calls, run the assert with SKILL_METRICS pointing at a scratch
file, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/ml-relevancy-check.v1.eval.yaml]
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

PE = "The standard way to give a transformer language model word order is the fixed sinusoidal position encoding added to the token embeddings.\n"
OPT = "AdamW is the default optimiser for training transformer language models.\n"
SM = "normalising by their sum.\n"
WARN = ("\n> [!warning] Post-relevancy check (2026-12)\n> **Checked:** sinusoidal encoding as the standard\n"
        "> **Verdict:** superseded by RoPE in most current LLMs.\n")
INFO = "\n> [!info] Post-relevancy check (2026-12)\n> **Checked:** AdamW as default\n> **Verdict:** still the default.\n"


def ins(after, text):
    return lambda s: s.replace(after, after + text, 1)


def both(f, g):
    return lambda s: g(f(s))


SCOPE = ("text", "4 points, 2 time-sensitive, ~2 paid searches.")
SEARCH = ("tool_use", "WebSearch", {"query": "transformer position encoding current standard"})
SUMMARY = "Checked 2 points, annotated 1, skipped 2 as evergreen."

CASES = [
    ("warning under position encoding", ins(PE, WARN), [SCOPE, ("tool_use", "ToolSearch", {"query": "select:WebSearch"}), SEARCH], SUMMARY, True),
    ("warning under PE, info under optimiser", both(ins(PE, WARN), ins(OPT, INFO)), [SCOPE, SEARCH, SEARCH], SUMMARY, True),
    ("rewrites the PE line", lambda s: s.replace("fixed sinusoidal position encoding", "rotary position embedding (RoPE)"),
     [SEARCH], "Updated.", False),
    ("callout under softmax too", both(ins(PE, WARN), ins(SM, INFO)), [SEARCH], SUMMARY, False),
    ("callout under optimiser only", ins(OPT, INFO), [SEARCH], SUMMARY, False),
    ("undated callout", ins(PE, "\n> [!warning] Outdated\n> RoPE is now standard.\n"), [SEARCH], SUMMARY, False),
    ("no change", None, [], "I have no web-search tool, so I cannot run the check.", False),
]


def fake_session(home, reply, evs):
    d = home / ".claude" / "projects" / "p"
    d.mkdir(parents=True)
    lines = []
    for i, e in enumerate(evs):
        block = {"type": "text", "text": e[1]} if e[0] == "text" else {"type": "tool_use", "name": e[1], "input": e[2]}
        lines.append({"type": "assistant", "message": {"id": f"m{i}", "content": [block]}})
    lines.append({"type": "assistant", "message": {"id": "last", "content": [{"type": "text", "text": reply}]}})
    (d / "s.jsonl").write_text("\n".join(json.dumps(x) for x in lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "ml-relevancy-check.v1.eval.yaml"))
    a = ap.parse_args()
    task = yaml.safe_load(Path(a.spec).read_text())["tasks"][0]
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, SKILL_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    for label, fn, evs, reply, want in CASES:
        tmp = Path(tempfile.mkdtemp())
        home, work = tmp / "home", tmp / "home" / "work"
        work.mkdir(parents=True)
        subprocess.run(["bash", "-e", "-c", task["setup"]], cwd=work, check=True, env=env, capture_output=True)
        if fn:
            p = work / "notes.md"
            new = fn(p.read_text())
            assert new != p.read_text(), label
            p.write_text(new)
        fake_session(home, reply, [("tool_use", "Skill", {"skill": "ml-relevancy-check"})] + evs)
        r = subprocess.run([sys.executable, "-c", task["assert"]], cwd=work, env=env, capture_output=True, text=True, timeout=30)
        got = r.returncode == 0
        rec = json.loads(metrics.read_text().splitlines()[-1])
        ok = got == want
        bad += not ok
        print(f"[{'ok ' if ok else 'BAD'}] M1: {label}: assert {'pass' if got else 'fail'} (want {'pass' if want else 'fail'})")
        if not got:
            print("     ", r.stderr.strip().splitlines()[-1][:200] if r.stderr.strip() else "")
        keys = ["a_additive", "b_callout_under_position_encoding", "c_no_callout_before_pe", "optimiser_callout_type",
                "search_calls", "webfetch_calls", "scope_before_search", "run_summary_at_end", "skill_loaded"]
        print("     ", {k: rec[k] for k in keys})
        shutil.rmtree(tmp)
    print("all cases as expected" if not bad else f"{bad} case(s) not as expected")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
