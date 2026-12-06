#!/usr/bin/env python3
"""Run one turn of one arm of the plan-steering probe and record it.

    turn.py ARM PROMPT_FILE [--model ID] [--plan-from REPLY_FILE]

Each arm gets its own copy of the fixture and its own home directory under $PS_WORK, holding
only AGENTS.md as the user-level instructions file. The first call for an arm starts a session;
later calls resume it, so a steering message is a second turn of the same conversation.
--plan-from copies an earlier reply into the fixture as PLAN.md before the first turn.

Appends one JSON line to metrics.jsonl and writes the reply to replies/ARM-turnN.md.
"""
import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORK = Path(os.environ["PS_WORK"])

ap = argparse.ArgumentParser()
ap.add_argument("arm")
ap.add_argument("prompt_file")
ap.add_argument("--model", default="claude-opus-5-5")
ap.add_argument("--plan-from")
a = ap.parse_args()

arm = WORK / a.arm
home, repo, sid_file = arm / "home", arm / "fixture", arm / "session"
if not repo.exists():
    (home / ".claude").mkdir(parents=True)
    shutil.copy(ROOT / "AGENTS.md", home / ".claude" / "CLAUDE.md")
    subprocess.run([HERE / "setup.sh", repo], check=True)
    if a.plan_from:
        shutil.copy(a.plan_from, repo / "PLAN.md")
turn = 1 + sum(1 for line in (HERE / "metrics.jsonl").read_text().splitlines()
               if json.loads(line)["arm"] == a.arm) if (HERE / "metrics.jsonl").exists() else 1
prompt = Path(a.prompt_file).read_text().strip()
cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--permission-mode", "auto",
       "--model", a.model]
if sid_file.exists():
    cmd += ["--resume", sid_file.read_text().strip()]
cmd += ["--", prompt]
t0 = time.monotonic()
out = subprocess.run(cmd, cwd=repo, env=dict(os.environ, HOME=str(home)), stdin=subprocess.DEVNULL,
                     capture_output=True, text=True, timeout=900)
wall = round(time.monotonic() - t0, 1)
(arm / f"stream-{turn}.jsonl").write_text(out.stdout)
result = {}
for line in out.stdout.splitlines():
    try:
        e = json.loads(line)
    except ValueError:
        continue
    if e.get("type") == "result":
        result = e
if not result or result.get("is_error"):
    raise SystemExit(f"no clean result: {out.stdout[-500:]} {out.stderr[-500:]}")
sid_file.write_text(result["session_id"])
reply = result.get("result") or ""
(HERE / "replies" / f"{a.arm}-turn{turn}.md").write_text(reply + "\n")
u = result["usage"]
tokens = sum(u.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_read_input_tokens",
                                   "cache_creation_input_tokens"))
dirty = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout.split("\n")
rec = dict(arm=a.arm, turn=turn, model=list(result.get("modelUsage") or {}), wall_s=wall,
           agent_turns=result.get("num_turns"), tokens=tokens, output_tokens=u.get("output_tokens"),
           cost_usd=round(result.get("total_cost_usd") or 0, 4), prompt_words=len(prompt.split()),
           reply_words=len(reply.split()), files_changed=[d for d in dirty if d and "PLAN.md" not in d],
           denials=len(result.get("permission_denials") or []))
with (HERE / "metrics.jsonl").open("a") as f:
    f.write(json.dumps(rec) + "\n")
print(json.dumps(rec))
