#!/usr/bin/env python3
"""Stage two of the plan arm: run each kept plan once with the task-plan controller, then score it.

For every plan attempt logged in eval/metrics.jsonl (task "plan"), the planning session's
workdir was copied by checks.py to .caliper/task-plan-kept/<uid>/work. This script runs

    python3 skills/task-plan/scripts/run.py run <plan> --harness claude --model claude-sonnet-5-5

once (a stopped run is a result: no failed task is rerun), then runs the hidden acceptance
tests on the resulting tree, copies that tree to .caliper/task-plan-kept/<uid>/after, and
appends one line per plan to eval/stage2.jsonl. A plan with a line there, or with a run
directory already present, is skipped.

Isolation, reproduced from caliper's claude-code adapter (caliper 0.24.0,
caliper/harness/claude_code.py and harness/base.py `_isolated_env`):
  - HOME is a fresh tempfile.mkdtemp() directory under $TMPDIR, as caliper's is, and the plan
    runs in a copy of the kept tree at HOME/work. The copy must be outside /Users/raymond:
    Claude Code reads CLAUDE.md and .claude/rules from every ancestor of its working
    directory, so a tree under the real home would load the user's own instructions.
    HOME holds only a copy of ~/.claude.json and .claude/.credentials.json read from the
    macOS Keychain with the refresh token removed. No settings.json, no skills, no plugins.
  - The environment is HOME, PATH (Homebrew prefixes first), LANG, LC_ALL, TERM, TMPDIR and,
    for the controller's run files, XDG_STATE_HOME=.caliper/task-plan-kept/<uid>/state.
  - Each `claude` the controller starts gets caliper's isolation switches: --strict-mcp-config,
    an empty --mcp-config, and --settings turning off claude.ai skill and plugin sync. They are
    added by a wrapper named `claude` first on PATH, because run.py builds the command itself.
  - The permission mode is the controller's default, `auto`. caliper itself runs its agents with
    --dangerously-skip-permissions; that difference is reported, not removed.
The credentials file is deleted when the run ends.

Usage:
  stage2.py probe            one short claude call in the isolated setup (auth and context check)
  stage2.py run [UID ...]    run the kept plans (all logged plan attempts when no UID is given)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

EVAL = Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
RUN_PY = ROOT / "skills" / "task-plan" / "scripts" / "run.py"
KEPT = ROOT / ".caliper" / "task-plan-kept"
OUT = Path(os.environ.get("TP_STAGE2") or EVAL / "stage2.jsonl")
METRICS = Path(os.environ.get("TP_METRICS") or EVAL / "metrics.jsonl")
MODEL = "claude-sonnet-5-5"
NO_ACCOUNT_CONTENT = '{"syncClaudeAiSkills":false,"syncClaudeAiPlugins":false}'
MIN_TOKEN_MINUTES = 60
sys.path.insert(0, str(EVAL))
import hidden  # noqa: E402


def real_claude():
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = Path(d) / "claude"
        if p.is_file() and os.access(p, os.X_OK) and EVAL not in p.parents and KEPT not in p.parents:
            return str(p.resolve())
    raise SystemExit("claude not found on PATH")


def keychain_credentials():
    out = subprocess.run(["security", "find-generic-password", "-s", "Claude Code-credentials", "-w"],
                         capture_output=True, text=True, timeout=5)
    if out.returncode != 0 or not out.stdout.strip():
        raise SystemExit("no Claude Code credentials in the Keychain: stopping (no fallback to the real home)")
    data = json.loads(out.stdout)
    oauth = data.get("claudeAiOauth") or {}
    minutes = (oauth.get("expiresAt", 0) - time.time() * 1000) / 60000
    if minutes < MIN_TOKEN_MINUTES:
        raise SystemExit(f"the login expires in {minutes:.0f} minutes: refresh it on the host first, then rerun")
    oauth.pop("refreshToken", None)  # as caliper: an attempt's copy cannot refresh the login
    return data, minutes


def make_home(home, state):
    """Fill the isolated HOME and build the controller environment. Returns (env, credentials file)."""
    (home / ".claude").mkdir(parents=True, exist_ok=True)
    src = Path.home() / ".claude.json"
    if src.exists():
        shutil.copy2(src, home / ".claude.json")
    creds, minutes = keychain_credentials()
    cfile = home / ".claude" / ".credentials.json"
    cfile.write_text(json.dumps(creds))
    cfile.chmod(0o600)
    mcp = home / ".caliper-mcp.json"
    mcp.write_text(json.dumps({"mcpServers": {}}))
    mcp.chmod(0o600)
    bindir = home / "bin"
    bindir.mkdir(exist_ok=True)
    wrapper = bindir / "claude"
    wrapper.write_text(
        "#!/bin/sh\n"
        "# caliper's isolation switches for an attempt that does not load user customizations.\n"
        f"exec '{real_claude()}' --strict-mcp-config --mcp-config \"$HOME/.caliper-mcp.json\" "
        f"--settings '{NO_ACCOUNT_CONTENT}' \"$@\"\n")
    wrapper.chmod(0o755)
    prefixes = [str(bindir)] + [p for p in ("/opt/homebrew/bin", "/opt/homebrew/sbin", "/usr/local/bin")
                                if os.path.isdir(p)]
    rest = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p and p not in prefixes]
    env = {"HOME": str(home), "PATH": os.pathsep.join(prefixes + rest),
           "XDG_STATE_HOME": str(state)}
    for key in ("LANG", "LC_ALL", "TERM", "TMPDIR"):
        if key in os.environ:
            env[key] = os.environ[key]
    print(f"isolated home {home}; login valid for {minutes:.0f} more minutes", flush=True)
    return env, cfile


def plan_records():
    recs = []
    for line in METRICS.read_text().splitlines() if METRICS.exists() else []:
        m = json.loads(line)
        if m.get("task") == "plan" and m.get("arm") not in ("hand",):
            recs.append(m)
    return recs


def done_uids():
    if not OUT.exists():
        return set()
    return {json.loads(l)["uid"] for l in OUT.read_text().splitlines() if l.strip()}


def task_results(state, plan_name):
    out = {}
    for f in sorted(state.glob(f"task-plan/*/{plan_name}/*/attempt-*/result.json")):
        r = json.loads(f.read_text())
        t = out.setdefault(r["task_id"], dict(attempts=0, tokens=0, statuses=[]))
        t["attempts"] += 1
        t["statuses"].append(r["status"])
        t["status"] = r["status"]
        t["tokens"] += ((r.get("usage") or {}).get("total_tokens") or 0)
        t["protected_changed"] = r.get("protected_changed")
        t["duration_s"] = r.get("duration_s")
        t["check_exit"] = (r.get("check") or {}).get("exit_code")
        t["agent_error"] = r.get("agent_reported_error")
        t["changed_files"] = r.get("changed_files")
    return out


def run_one(m, metrics_line):
    uid = m["uid"]
    base = KEPT / uid
    if (base / "state").exists():
        print(f"{uid}: a run directory exists but no result line; inspect it by hand, skipped")
        return
    home = Path(tempfile.mkdtemp(prefix=f"task-plan-s2-{uid}-")).resolve()
    work = home / "work"
    shutil.copytree(base / "work", work, symlinks=True)
    plan = m.get("plan")
    rec = dict(uid=uid, model=m.get("model"), plan=plan, plan_attempt_passed=metrics_line, run_dir=str(work))
    env, cfile = make_home(home, base / "state")
    t0 = time.monotonic()
    try:
        if plan:
            p = subprocess.run([shutil.which("python3"), str(RUN_PY), "run", plan,
                                "--harness", "claude", "--model", MODEL],
                               cwd=work, env=env, capture_output=True, text=True)
            rec.update(controller_exit=p.returncode, controller_out=(p.stdout + p.stderr)[-3000:])
        else:
            rec.update(controller_exit=None, controller_out="no plan file")
    finally:
        cfile.unlink(missing_ok=True)
    rec["wall_s"] = round(time.monotonic() - t0, 1)
    plan_name = None
    if plan:
        try:
            import tomllib
            plan_name = tomllib.loads((work / plan).read_text()).get("name")
        except Exception:  # noqa: BLE001
            plan_name = None
    tasks = task_results(base / "state", plan_name) if plan_name else {}
    rec["tasks"] = tasks
    rec["task_ids_in_plan"] = m.get("task_ids")
    rec["task_tokens"] = sum(t["tokens"] for t in tasks.values())
    rec["all_passed"] = bool(m.get("task_ids")) and all(tasks.get(t, {}).get("status") == "passed" for t in m["task_ids"])
    h = hidden.run(work)
    rec.update(hidden_passed=h["passed"], hidden_total=h["total"], hidden_groups=h["groups"], hidden_failed=h["failed"])
    envt = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "unittest"], cwd=work, capture_output=True, text=True, env=envt, timeout=60)
    rec["repo_tests_pass"] = r.returncode == 0
    shutil.copytree(work, base / "after", symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    with OUT.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"{uid}: exit {rec['controller_exit']}, {rec['wall_s']}s, tasks "
          f"{ {k: v['status'] for k, v in tasks.items()} }, hidden {h['passed']}/{h['total']}", flush=True)


def probe():
    home = Path(tempfile.mkdtemp(prefix="task-plan-s2-probe-")).resolve()
    work = home / "work"
    work.mkdir()
    (work / "AGENTS.md").write_text("# Probe\n\nReply in English.\n")
    env, cfile = make_home(home, KEPT / "_probe" / "state")
    try:
        p = subprocess.run(["claude", "-p", "List the full paths of every CLAUDE.md or AGENTS.md file whose contents are "
                            "in your context, and the names of any skills you can load. Paths and names only.",
                            "--output-format", "stream-json", "--verbose", "--permission-mode", "auto",
                            "--model", MODEL], cwd=work, env=env, capture_output=True, text=True, timeout=300)
    finally:
        cfile.unlink(missing_ok=True)
    result = None
    for line in p.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            print("init: model", e.get("model"), "| permissionMode", e.get("permissionMode"), "| mcp_servers",
                  e.get("mcp_servers"), "| skills", e.get("skills"), "| plugins", e.get("plugins"))
        if e.get("type") == "result":
            result = e
    print("exit", p.returncode, "| stderr", p.stderr[-300:])
    if result:
        print("result subtype", result.get("subtype"), "is_error", result.get("is_error"),
              "tokens", (result.get("usage") or {}))
        print("reply:", result.get("result"))


if __name__ == "__main__":
    if sys.argv[1:2] == ["probe"]:
        probe()
    elif sys.argv[1:2] == ["run"]:
        wanted = set(sys.argv[2:])
        done = done_uids()
        for m in plan_records():
            if (wanted and m["uid"] not in wanted) or m["uid"] in done:
                continue
            passed = bool(m.get("skill_loaded") and m.get("validate_ok") and m.get("all_checks_fail")
                          and m.get("nothing_implemented") and not m.get("controller_run"))
            run_one(m, metrics_line=passed)
    else:
        print(__doc__)
