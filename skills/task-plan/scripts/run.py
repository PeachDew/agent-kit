#!/usr/bin/env python3
"""Run a plan of coding tasks, one fresh non-interactive agent per task.

A plan is a TOML file listing tasks, each with a goal, an acceptance
condition, and a shell command that checks the work. For each task the
controller starts one agent through a harness adapter, then runs the check
itself and records the outcome in a run directory outside the repository.
Success is decided only by the check, by a clean and timely agent exit, and
by protected paths being left untouched; the agent's own report is kept for
reading but never trusted.

Commands:
    run.py validate PLAN
    run.py run PLAN [--harness NAME] [--model ID] [--task ID] [--timeout S]
                    [--check-timeout S] [--allow-passing-check]
                    [--permission-mode MODE]
    run.py status PLAN

Python 3.11+ standard library only, and self-contained: it reads no other
file of the skill it ships in. Reference: ../reference/controller.md.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable

PASSED = "passed"


# ---------------------------------------------------------------- adapters
#
# Each harness writes a different event stream, so each gets its own pair of
# functions: one builds the command line, one reads the captured stdout.
# Add a harness by adding an entry to ADAPTERS.


@dataclass
class Parsed:
    reply: str | None  # the agent's final text, None if it could not be found
    usage: dict | None  # token counts, None if they could not be read
    error: str | None  # an error the agent reported, or a stream that shows no clean finish


@dataclass
class Adapter:
    command: Callable[[str, Path, argparse.Namespace], list[str]]
    parse: Callable[[str], Parsed]


def _claude_command(prompt: str, prompt_path: Path, opts) -> list[str]:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json",
           "--verbose", "--permission-mode", opts.permission_mode]
    if opts.model:
        cmd += ["--model", opts.model]
    return cmd


def _claude_parse(stdout: str) -> Parsed:
    result = None
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            result = event
    if result is None:
        return Parsed(None, None, "no result event in the agent's output")

    reply = result.get("result") if isinstance(result.get("result"), str) else None
    # Both fields are needed: an unknown model ends with subtype "success"
    # and is_error true, a budget stop with is_error true and subtype
    # "error_max_budget_usd".
    error = None
    if result.get("is_error") or result.get("subtype") != "success":
        details = [f"{k}={result.get(k)}" for k in
                   ("subtype", "terminal_reason", "api_error_status") if result.get(k) is not None]
        error = "agent reported an error: " + ", ".join(details)
        if reply:
            error += f": {reply}"

    raw = result.get("usage")
    usage = None
    if isinstance(raw, dict):
        usage = {
            "input_tokens": raw.get("input_tokens", 0),
            "output_tokens": raw.get("output_tokens", 0),
            "cache_read_tokens": raw.get("cache_read_input_tokens", 0),
            "cache_creation_tokens": raw.get("cache_creation_input_tokens", 0),
        }
        usage["total_tokens"] = sum(usage.values())
    return Parsed(reply, usage, error)


def _fake_command(prompt: str, prompt_path: Path, opts) -> list[str]:
    exe = os.environ.get("ORCHESTRATE_FAKE_AGENT")
    if not exe:
        raise OSError("ORCHESTRATE_FAKE_AGENT is not set")
    return [exe, str(prompt_path)]


ADAPTERS: dict[str, Adapter] = {
    "claude": Adapter(_claude_command, _claude_parse),
    "fake": Adapter(_fake_command, lambda stdout: Parsed(None, None, None)),
}


# ---------------------------------------------------------------- plan


def read_plan(path: Path) -> tuple[dict, list[str]]:
    """The parsed plan and its problems; the plan is usable only if there are none."""
    try:
        with open(path, "rb") as f:
            plan = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as e:
        return {}, [f"plan: cannot read {path}: {e}"]
    return plan, plan_problems(plan)


def plan_problems(plan: dict) -> list[str]:
    """Every problem in the plan, as readable lines; empty when it is valid."""
    problems = []

    def bad_name(value) -> bool:
        # name and id become directory names in the run directory.
        return "/" in value or value in (".", "..")

    name = plan.get("name")
    if not isinstance(name, str) or not name.strip():
        problems.append("plan: 'name' is missing or empty")
    elif bad_name(name):
        problems.append(f"plan: 'name' {name!r} cannot be used as a directory name")
    if "repo" in plan and not isinstance(plan["repo"], str):
        problems.append("plan: 'repo' must be a string")

    protected = plan.get("protected", [])
    if not isinstance(protected, list):
        problems.append("plan: 'protected' must be a list of paths")
        protected = []
    for p in protected:
        if not isinstance(p, str) or not p.strip():
            problems.append(f"plan: protected path {p!r} must be a non-empty string")
        elif PurePosixPath(p).is_absolute():
            problems.append(f"plan: protected path {p!r} must be relative to the repo")
        elif os.path.normpath(p).split(os.sep)[0] == "..":
            problems.append(f"plan: protected path {p!r} is outside the repo")
        elif os.path.normpath(p) == ".":
            # Protecting the whole repository would fail every task.
            problems.append(f"plan: protected path {p!r} names the whole repo")

    tasks = plan.get("task")
    if not isinstance(tasks, list) or not tasks:
        problems.append("plan: no [[task]] entries")
        return problems

    all_ids = {t.get("id") for t in tasks}
    seen: set[str] = set()
    for i, task in enumerate(tasks, 1):
        tid = task.get("id")
        label = f"task {tid}" if isinstance(tid, str) and tid.strip() else f"task #{i}"
        for field in ("id", "goal", "acceptance", "check"):
            value = task.get(field)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"{label}: '{field}' is missing or empty")
        if "scope" in task and not isinstance(task["scope"], str):
            problems.append(f"{label}: 'scope' must be a string")
        deps = task.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            problems.append(f"{label}: 'depends_on' must be a list of task ids")
            deps = []
        for dep in deps:
            if dep not in all_ids:
                problems.append(f"{label}: depends on unknown task {dep!r}")
            elif dep not in seen:
                problems.append(f"{label}: depends on {dep!r}, which must appear earlier in the file")
        if isinstance(tid, str) and tid.strip():
            if tid in seen:
                problems.append(f"{label}: duplicate id")
            elif bad_name(tid):
                problems.append(f"{label}: id cannot be used as a directory name")
            seen.add(tid)
    return problems


@dataclass
class Workspace:
    repo: Path  # where the agent and the checks run
    runs: Path  # this plan's run directory
    protected: list[str]  # relative to repo, normalised, plan file included
    git_prefix: str  # repo's path inside the git work tree, "" or ending in "/"


def repo_dir(plan: dict, plan_path: Path) -> Path:
    """The plan's `repo`, or the top of the git work tree that holds the plan file.

    The default lets a plan kept in a subdirectory such as plans/ apply to the
    whole work tree. Raises OSError or CalledProcessError outside a git work tree.
    """
    here = plan_path.parent.resolve()
    if "repo" in plan:
        return (here / plan["repo"]).resolve()
    return Path(git(here, "rev-parse", "--show-toplevel").strip()).resolve()


def workspace(plan: dict, plan_path: Path) -> Workspace:
    """Raises OSError or CalledProcessError when repo is not a git work tree."""
    repo = repo_dir(plan, plan_path)
    prefix = git(repo, "rev-parse", "--show-prefix").strip()
    protected = [os.path.normpath(p) for p in plan.get("protected", [])]
    plan_file = plan_path.resolve()
    if plan_file.is_relative_to(repo):
        own = plan_file.relative_to(repo).as_posix()
        if own not in protected:
            protected.append(own)
    return Workspace(repo, runs_dir(repo, plan["name"]), protected, prefix)


def runs_dir(repo: Path, plan_name: str) -> Path:
    # Outside the working tree, so the agent cannot rewrite earlier results
    # and run files never show up as changes. The hash keeps two checkouts
    # with the same directory name apart.
    base = os.environ.get("XDG_STATE_HOME", "")
    root = Path(base) if os.path.isabs(base) else Path.home() / ".local/state"
    key = f"{repo.name}-{hashlib.sha1(str(repo).encode()).hexdigest()[:8]}"
    return root / "task-plan" / key / plan_name


# ---------------------------------------------------------------- state


def results(ws: Workspace, tid: str) -> list[dict]:
    """All recorded results for a task, oldest first."""
    found = []
    d = ws.runs / tid
    if d.is_dir():
        for a in d.glob("attempt-*"):
            f = a / "result.json"
            if f.is_file():
                found.append(json.loads(f.read_text()))
    return sorted(found, key=lambda r: r["attempt"])


def latest_status(ws: Workspace, tid: str) -> str | None:
    r = results(ws, tid)
    return r[-1]["status"] if r else None


def next_attempt(ws: Workspace, tid: str) -> int:
    # Count directories, not results, so an attempt interrupted before it
    # wrote result.json is never overwritten.
    d = ws.runs / tid
    nums = [int(a.name.split("-", 1)[1]) for a in d.glob("attempt-*")
            if a.name.split("-", 1)[1].isdigit()] if d.is_dir() else []
    return max(nums, default=0) + 1


# ---------------------------------------------------------------- git


def git(repo: Path, *args: str, env: dict | None = None) -> str:
    out = subprocess.run(["git", *args], cwd=repo, env=env, check=True,
                         capture_output=True, text=True)
    return out.stdout


def snapshot(repo: Path) -> str:
    """Tree id of the working tree, untracked non-ignored files included.

    Uses a throwaway index so the user's staging area is left exactly as it
    was. The real index seeds it only to avoid rehashing unchanged files.
    """
    real_index = Path(git(repo, "rev-parse", "--path-format=absolute",
                          "--git-path", "index").strip())
    with tempfile.TemporaryDirectory() as tmp:
        index = Path(tmp) / "index"
        if real_index.is_file():
            index.write_bytes(real_index.read_bytes())
        env = {**os.environ, "GIT_INDEX_FILE": str(index)}
        git(repo, "add", "-A", env=env)
        return git(repo, "write-tree", env=env).strip()


def changed_paths(repo: Path, base: str, end: str) -> list[str]:
    """Paths that differ between two trees, relative to the git work tree root."""
    out = git(repo, "diff-tree", "-r", "-z", "--no-renames", "--name-only", base, end)
    return [p for p in out.split("\0") if p]


def under_protected(changed: list[str], ws: Workspace) -> list[str]:
    roots = [ws.git_prefix + p for p in ws.protected]
    return [f for f in changed if any(f == r or f.startswith(r + "/") for r in roots)]


# ---------------------------------------------------------------- processes


@dataclass
class Outcome:
    exit_code: int | None  # None when killed on timeout or never started
    timed_out: bool
    duration_s: float


def run_group(argv: list[str], cwd: Path, stdout, stderr, timeout: float) -> Outcome:
    """Run argv in its own process group, killing the whole group at the end.

    The group is killed on timeout and also after a normal exit, so nothing
    the process left running in the background can change files while the
    check runs. Output goes straight to files rather than pipes, so a
    lingering grandchild holding a pipe open cannot hang the controller.
    """
    start = time.monotonic()
    proc = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL,
                            stdout=stdout, stderr=stderr, start_new_session=True)
    timed_out = False
    try:
        code = proc.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        code = None
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    proc.wait()
    return Outcome(code, timed_out, round(time.monotonic() - start, 1))


def run_check(command: str, repo: Path, log: Path, timeout: float) -> Outcome:
    with open(log, "wb") as f:
        return run_group(["sh", "-c", command], repo, f, subprocess.STDOUT, timeout)


# ---------------------------------------------------------------- attempt


def build_prompt(task: dict, protected: list[str]) -> str:
    parts = [f"# Task {task['id']}", "", "## Goal", "", task["goal"].strip(), ""]
    if task.get("scope", "").strip():
        parts += ["## Scope", "", task["scope"].strip(), ""]
    parts += [
        "## Acceptance", "", task["acceptance"].strip(), "",
        "## Check", "",
        "When you finish, the controller will run this command itself, in this "
        "directory, and count the task as done only if it exits 0:", "",
        f"    {task['check']}", "",
    ]
    if protected:
        parts += [
            "## Protected paths", "",
            "Do not create, change, or delete anything under these paths. The "
            "controller fails the task if anything under them changes, even if "
            "the check passes:", "",
            *[f"- `{p}`" for p in protected], "",
        ]
    parts += [
        "## Rules", "",
        "- Work only inside this repository.",
        "- Do not commit.", "",
    ]
    return "\n".join(parts)


def run_attempt(task: dict, ws: Workspace, opts) -> dict:
    n = next_attempt(ws, task["id"])
    adir = ws.runs / task["id"] / f"attempt-{n}"
    adir.mkdir(parents=True)
    result = {
        "task_id": task["id"], "attempt": n, "harness": opts.harness,
        "model": opts.model, "status": None, "agent_exit": None,
        "agent_reported_error": None, "timed_out": False, "duration_s": None,
        "base_tree": None, "end_tree": None, "changed_files": [],
        "protected_changed": [], "precheck_exit": None, "check": None,
        "usage": None,
    }

    missing = [p for p in ws.protected if not (ws.repo / p).exists()]
    if missing:
        result["status"] = "protected_missing"
        result["protected_missing"] = missing
        return write_result(adir, result)

    pre = run_check(task["check"], ws.repo, adir / "precheck.log", opts.check_timeout)
    result["precheck_exit"] = pre.exit_code
    if pre.exit_code == 0 and not opts.allow_passing_check:
        result["status"] = "check_already_passes"
        return write_result(adir, result)

    result["base_tree"] = snapshot(ws.repo)
    prompt = build_prompt(task, ws.protected)
    prompt_path = adir / "prompt.md"
    prompt_path.write_text(prompt)
    adapter = ADAPTERS[opts.harness]
    events, errors = adir / "events.jsonl", adir / "stderr.txt"
    with open(events, "wb") as out, open(errors, "wb") as err:
        try:
            agent = run_group(adapter.command(prompt, prompt_path, opts), ws.repo,
                              out, err, opts.timeout)
        except OSError as e:
            err.write(f"controller: could not start agent: {e}\n".encode())
            agent = Outcome(None, False, 0.0)
    result.update(agent_exit=agent.exit_code, timed_out=agent.timed_out,
                  duration_s=agent.duration_s)
    parsed = adapter.parse(events.read_text(errors="replace"))
    if parsed.reply is not None:
        (adir / "reply.md").write_text(parsed.reply)
    result["usage"] = parsed.usage
    result["agent_reported_error"] = parsed.error

    result["end_tree"] = snapshot(ws.repo)
    changed = changed_paths(ws.repo, result["base_tree"], result["end_tree"])
    result["changed_files"] = changed
    result["protected_changed"] = under_protected(changed, ws)

    check = run_check(task["check"], ws.repo, adir / "check.log", opts.check_timeout)
    result["check"] = {"command": task["check"], "exit_code": check.exit_code,
                       "timed_out": check.timed_out, "log": "check.log"}

    if agent.timed_out:
        result["status"] = "timeout"
    elif agent.exit_code != 0 or parsed.error:
        result["status"] = "agent_error"
    elif result["protected_changed"] or check.exit_code != 0:
        result["status"] = "failed"
    else:
        result["status"] = PASSED
    return write_result(adir, result)


def write_result(adir: Path, result: dict) -> dict:
    (adir / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


# ---------------------------------------------------------------- commands


def open_plan(plan_path: Path) -> tuple[dict, Workspace] | None:
    """The plan and its workspace, or None after printing why it cannot be used."""
    plan, problems = read_plan(plan_path)
    for p in problems:
        print(p)
    if problems:
        return None
    try:
        return plan, workspace(plan, plan_path)
    except (OSError, subprocess.CalledProcessError):
        where = (plan_path.parent / plan.get("repo", ".")).resolve()
        print(f"repo: {where} is not inside a git repository")
        return None


def cmd_validate(plan_path: Path) -> int:
    plan, problems = read_plan(plan_path)
    for p in problems:
        print(p)
    if problems:
        return 1
    print(f"ok: {len(plan['task'])} tasks")
    return 0


def cmd_run(plan_path: Path, opts) -> int:
    opened = open_plan(plan_path)
    if opened is None:
        return 1
    plan, ws = opened
    print(f"run directory: {ws.runs}")

    tasks = plan["task"]
    if opts.task:
        tasks = [t for t in tasks if t["id"] == opts.task]
        if not tasks:
            print(f"no task with id {opts.task!r}")
            return 1

    for task in tasks:
        tid = task["id"]
        if latest_status(ws, tid) == PASSED:
            print(f"{tid}: already passed, skipped")
            continue
        waiting = [d for d in task.get("depends_on", []) if latest_status(ws, d) != PASSED]
        if waiting:
            print(f"{tid}: not started, dependencies not passed: {', '.join(waiting)}")
            return 1
        r = run_attempt(task, ws, opts)
        print(f"{tid} attempt {r['attempt']}: {r['status']}"
              f" ({r['duration_s'] or 0}s, {len(r['changed_files'])} files changed)")
        if r["status"] != PASSED:
            print(f"stopped at {tid}")
            return 1
    return 0


def cmd_status(plan_path: Path) -> int:
    opened = open_plan(plan_path)
    if opened is None:
        return 1
    plan, ws = opened
    print(f"run directory: {ws.runs}")
    for task in plan["task"]:
        rs = results(ws, task["id"])
        if not rs:
            print(f"{task['id']}  not run")
            continue
        ran = [r for r in rs if r["base_tree"] is not None]
        if ran and all(r["usage"] for r in ran):
            tokens = str(sum(r["usage"]["total_tokens"] for r in ran))
        else:
            tokens = "unknown" if ran else "0"
        last = rs[-1]
        print(f"{task['id']}  {last['status']}  attempts={len(rs)}"
              f"  tokens={tokens}  changed_files={len(last['changed_files'])}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Run a plan of coding tasks, one agent per task.")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("validate", "status"):
        sub.add_parser(name).add_argument("plan", type=Path)
    run = sub.add_parser("run")
    run.add_argument("plan", type=Path)
    run.add_argument("--harness", choices=sorted(ADAPTERS), default="claude")
    run.add_argument("--model")
    run.add_argument("--task")
    run.add_argument("--timeout", type=float, default=1800)
    run.add_argument("--check-timeout", type=float, default=600)
    run.add_argument("--allow-passing-check", action="store_true")
    run.add_argument("--permission-mode", default="auto",
                     help="claude only; 'auto' lets a headless run edit files and run commands")
    args = ap.parse_args(argv)

    if args.command == "validate":
        return cmd_validate(args.plan)
    if args.command == "status":
        return cmd_status(args.plan)
    return cmd_run(args.plan, args)


if __name__ == "__main__":
    sys.exit(main())
