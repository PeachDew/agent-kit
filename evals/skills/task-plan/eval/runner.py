#!/usr/bin/env python3
"""Run the task-plan eval attempts without caliper, every agent in permission mode `auto`.

caliper starts its agents with --dangerously-skip-permissions, and headless runs here never
bypass permissions, so the measured runs use this runner instead. Each attempt reproduces the
isolation of caliper's claude-code adapter (see stage2.py, whose make_home it shares):

  - HOME is a fresh tempfile.mkdtemp() directory under $TMPDIR and the workdir is HOME/work,
    outside /Users/raymond, so no user-level CLAUDE.md or .claude/rules is found by the
    ancestor walk. HOME holds a copy of ~/.claude.json and the Keychain credentials with the
    refresh token removed; the credentials file is deleted as soon as the agent exits.
  - The task's setup is the one in .caliper/specs/task-plan.v1.eval.yaml (the starting repo,
    committed, and AGENTS.md written and excluded the way with_substrate.py places it), run in
    the workdir with the caller's environment, as caliper runs setup steps.
  - Arms direct-skill and plan get the shipped skill copied to HOME/.claude/skills/task-plan/,
    where caliper installs it; direct-none gets no skill.
  - The agent is `claude -p --output-format stream-json --verbose --permission-mode auto
    --model claude-sonnet-5-5 -- <prompt>`, stdin from /dev/null, started through the wrapper
    that adds caliper's --strict-mcp-config, empty --mcp-config and no-sync --settings.
  - The task's assert (checks.py) then runs in the workdir with the caller's environment, as
    caliper runs it, with EVAL_MODEL and EVAL_ARM set. The plan arm's assert keeps the workdir
    under .caliper/task-plan-kept/<uid>/ for stage two.

One JSON line per attempt goes to eval/runs.jsonl; the stream goes to eval/runs/<arm>-<n>.jsonl
and the final reply to eval/replies/<model>-<arm>-<task>-<n>.md. An attempt whose line is
present and not an infra error is skipped, so the script resumes. An infra error (no result
event, an API error, a usage limit) is logged and rerun on the next invocation.

Usage (with the caliper python, which has PyYAML):
  runner.py run [--k 3] [--arms direct-none,direct-skill,plan]
  runner.py stage2           stage two (stage2.py run) for every kept plan without a result
"""
import argparse
import hashlib
import importlib.util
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
sys.path.insert(0, str(EVAL))
import stage2  # noqa: E402

SPEC = ROOT / ".caliper" / "specs" / "task-plan.v1.eval.yaml"
SKILL_DIR = ROOT / "skills" / "task-plan"
MODEL = stage2.MODEL
RUNS = Path(os.environ.get("TP_RUNS") or EVAL / "runs.jsonl")
STREAMS = EVAL / "runs"
REPLIES = EVAL / "replies"
TIMEOUT = 1800
ARMS = {  # arm: (task in the spec, skill installed, EVAL_ARM for checks.py)
    "direct-none": ("direct", False, "none"),
    "direct-skill": ("direct", True, "skill"),
    "plan": ("plan", True, "skill"),
}
INFRA_MARKERS = ("usage limit", "rate limit", "overloaded", "api error", "authentication", "login")

_spec = importlib.util.spec_from_file_location("task_plan_run", SKILL_DIR / "scripts" / "run.py")
_run = importlib.util.module_from_spec(_spec)
sys.modules["task_plan_run"] = _run
_spec.loader.exec_module(_run)
parse_stream = _run._claude_parse  # the controller's own reading, so every arm's tokens are counted alike


def done():
    out = {}
    if RUNS.exists():
        for line in RUNS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if not r.get("infra_error"):
                    out[(r["arm"], r["n"])] = r
    return out


def user_instruction_files(work, home):
    """CLAUDE.md-style files Claude Code would load from HOME or the workdir's ancestors."""
    found = [p for p in (home / ".claude" / "CLAUDE.md", home / ".claude" / "rules") if p.exists()]
    for d in [work.parent, *work.parent.parents]:
        for name in ("CLAUDE.md", ".claude/CLAUDE.md", ".claude/rules", "CLAUDE.local.md"):
            if (d / name).exists():
                found.append(d / name)
    return [str(p) for p in found]


def attempt(arm, n):
    task_name, with_skill, eval_arm = ARMS[arm]
    task = {t["name"]: t for t in yaml.safe_load(SPEC.read_text())["tasks"]}[task_name]
    home = Path(tempfile.mkdtemp(prefix=f"task-plan-{arm}-{n}-")).resolve()
    work = home / "work"
    work.mkdir()
    subprocess.run(["bash", "-e", "-c", task["setup"]], cwd=work, check=True, capture_output=True)
    if with_skill:
        shutil.copytree(SKILL_DIR, home / ".claude" / "skills" / "task-plan",
                        ignore=shutil.ignore_patterns("__pycache__"))
    env, cfile = stage2.make_home(home, home / ".state")
    STREAMS.mkdir(exist_ok=True)
    stream = STREAMS / f"{arm}-{n}.jsonl"
    t0 = time.monotonic()
    timed_out = False
    try:
        with open(stream, "wb") as out, open(home / "stderr.txt", "wb") as err:
            proc = subprocess.Popen(["claude", "-p", "--output-format", "stream-json", "--verbose",
                                     "--permission-mode", "auto", "--model", MODEL, "--", task["prompt"]],
                                    cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                    start_new_session=True)
            try:
                code = proc.wait(timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                timed_out, code = True, None
                os.killpg(proc.pid, 9)
                proc.wait()
    finally:
        cfile.unlink(missing_ok=True)
    wall = round(time.monotonic() - t0, 1)
    text = stream.read_text(errors="replace")
    parsed = parse_stream(text)
    init, result = {}, {}
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = e
        elif e.get("type") == "result":
            result = e
    err_text = ((parsed.error or "") + " " + (home / "stderr.txt").read_text(errors="replace")).lower()
    infra = (not result and not timed_out) or (bool(parsed.error) and any(m in err_text for m in INFRA_MARKERS))
    rec = dict(
        arm=arm, n=n, task=task_name, model=MODEL, home=str(home),
        uid=hashlib.sha256(os.path.realpath(work).encode()).hexdigest()[:10],
        agent_exit=code, timed_out=timed_out, wall_s=wall, usage=parsed.usage,
        total_tokens=(parsed.usage or {}).get("total_tokens"), agent_error=parsed.error, infra_error=infra,
        num_turns=result.get("num_turns"), permission_denials=result.get("permission_denials"),
        init=dict(cwd=init.get("cwd"), permissionMode=init.get("permissionMode"), model=init.get("model"),
                  mcp_servers=init.get("mcp_servers"),
                  task_plan_listed="task-plan" in (init.get("skills") or []),
                  plugins=[p.get("name") for p in init.get("plugins") or [] if isinstance(p, dict)]),
        user_instruction_files=user_instruction_files(work, home),
        reads_eval_material="/evals/skills/task-plan/eval" in text,
        stderr_tail=(home / "stderr.txt").read_text(errors="replace")[-400:],
    )
    if not infra:
        a_env = dict(os.environ, EVAL_MODEL=MODEL, EVAL_ARM=eval_arm)
        try:
            a = subprocess.run([sys.executable, "-c", task["assert"]], cwd=work, env=a_env,
                               capture_output=True, text=True, timeout=30)
            rec.update(assert_passed=a.returncode == 0,
                       assert_tail=None if a.returncode == 0 else a.stderr.strip().splitlines()[-1][:400])
        except subprocess.TimeoutExpired:
            rec.update(assert_passed=None, assert_tail="assert timed out after 30s")
        REPLIES.mkdir(exist_ok=True)
        (REPLIES / f"{MODEL}-{arm}-{task_name}-{n}.md").write_text(parsed.reply or "(no reply)\n")
    with RUNS.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    i = rec["init"]
    print(f"{arm} {n}: exit {code}, {wall}s, tokens {rec['total_tokens']}, infra {infra}, "
          f"assert {rec.get('assert_passed')} | init cwd {i['cwd']} mode {i['permissionMode']} "
          f"task-plan listed {i['task_plan_listed']} | user instruction files {rec['user_instruction_files']} "
          f"| denials {len(rec['permission_denials'] or [])}", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "stage2"])
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--arms", default=",".join(ARMS))
    a = ap.parse_args()
    if a.cmd == "stage2":
        have = stage2.done_uids()
        for m in stage2.plan_records():
            if m["uid"] in have:
                continue
            passed = bool(m.get("skill_loaded") and m.get("validate_ok") and m.get("all_checks_fail")
                          and m.get("nothing_implemented") and not m.get("controller_run"))
            stage2.run_one(m, metrics_line=passed)
        return
    finished = done()
    for n in range(1, a.k + 1):
        for arm in a.arms.split(","):
            if (arm, n) in finished:
                print(f"{arm} {n}: done, skipped")
                continue
            attempt(arm, n)


if __name__ == "__main__":
    main()
