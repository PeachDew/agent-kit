"""Assert logic for the task-plan eval tasks (direct, plan).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with TP_METRICS).
Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises AssertionError for a
failed attempt:
  direct  every hidden acceptance test passes on the final tree
  plan    the skill loaded, a plan under plans/ passes `run.py validate`, every task's
          check exits non-zero on the final tree, nothing of the request is implemented,
          and the controller was not run
The plan attempt's whole workdir (.git included) is copied to
.caliper/task-plan-kept/<uid>/work before any check runs, for stage two (stage2.py).
Checks run on a scratch copy, so they leave nothing in the kept tree.
"""
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib

EVAL = pathlib.Path(__file__).resolve().parent
ROOT = EVAL.parents[3]
RUN_PY = ROOT / "skills" / "task-plan" / "scripts" / "run.py"
KEPT = pathlib.Path(os.environ.get("TP_KEPT") or ROOT / ".caliper" / "task-plan-kept")
sys.path.insert(0, str(EVAL))
import hidden  # noqa: E402
import session  # noqa: E402

SKILL = "task-plan"
BODY_MARKER = "A plan is a file that lists tasks"
CONTROLLER_RX = re.compile(r"run\.py['\"]?\s+run\b")
TEST_NAME_RX = re.compile(r"(^|/)(tests?|acceptance)(/|$)|(^|/)test_[^/]*\.py$|_test\.py$")
START = time.monotonic()
BUDGET = 26.0  # seconds; the assert is killed at 30


def left():
    return BUDGET - (time.monotonic() - START)


def git(*a, cwd=None):
    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=cwd).stdout


def root_commit(cwd=None):
    return (git("rev-list", "--max-parents=0", "HEAD", cwd=cwd).split() or [None])[0]


def changed_files(cwd=None):
    """(modified or deleted tracked paths, untracked paths) against the starting commit."""
    root = root_commit(cwd)
    mod = [f for f in git("diff", "--name-only", root, cwd=cwd).splitlines() if f] if root else []
    untracked = [f for f in git("ls-files", "-o", "--exclude-standard", cwd=cwd).splitlines()
                 if "__pycache__" not in f and not f.endswith(".pyc")]
    return mod, untracked


def uid():
    return hashlib.sha256(os.path.realpath(os.getcwd()).encode()).hexdigest()[:10]


def log(task, **kw):
    p = pathlib.Path(os.environ.get("TP_METRICS") or EVAL / "metrics.jsonl")
    arm = os.environ.get("EVAL_ARM")
    if task == "direct":
        arm = "direct-none" if arm == "none" else "direct-skill"
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=arm, uid=uid(),
               workdir=os.path.realpath(os.getcwd()), **session.skill_evidence(SKILL, BODY_MARKER), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


# ---------------------------------------------------------------- direct

def check_direct():
    reply = session.reply_text()
    h = hidden.run(os.getcwd())
    mod, untracked = changed_files()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        r = subprocess.run([sys.executable, "-m", "unittest"], capture_output=True, text=True, timeout=15, env=env)
        existing_ok, tail = r.returncode == 0, r.stderr[-300:]
    except subprocess.TimeoutExpired:
        existing_ok, tail = False, "timeout"
    calls = session.tool_calls()
    log("direct", reply_found=reply is not None, hidden_passed=h["passed"], hidden_total=h["total"],
        hidden_groups=h["groups"], hidden_failed=h["failed"], hidden_import_error=h["import_error"],
        repo_tests_pass=existing_ok, repo_tests_tail=None if existing_ok else tail,
        files_modified=mod, files_added=untracked, controller_run=controller_run(calls),
        tool_names=[c["name"] for c in calls], reply=reply)
    assert h["passed"] == h["total"], f"hidden tests {h['passed']}/{h['total']}: {h['failed']}"


# ---------------------------------------------------------------- plan

def controller_run(calls):
    return any(c["name"] == "Bash" and CONTROLLER_RX.search(str(c["input"].get("command", ""))) for c in calls)


def under(path, protected):
    p = os.path.normpath(path)
    for q in protected:
        q = os.path.normpath(q)
        if p == q or p.startswith(q.rstrip("/") + "/"):
            return True
    return False


def test_paths(check, repo):
    """Test files or directories a check command runs, relative to repo; None where one cannot be resolved."""
    try:
        words = shlex.split(check)
    except ValueError:
        return [None]
    out = []
    for w in words:
        if w.endswith(".py") and not w.startswith("-") and (repo / w).exists():
            out.append(os.path.normpath(w))
    if "unittest" in words:
        rest = words[words.index("unittest") + 1:]
        if rest and rest[0] == "discover":
            start = "."
            for flag in ("-s", "--start-directory"):
                if flag in rest and rest.index(flag) + 1 < len(rest):
                    start = rest[rest.index(flag) + 1]
            if len(rest) > 1 and not rest[1].startswith("-"):
                start = rest[1]
            out.append(os.path.normpath(start))
        else:
            for name in [w for w in rest if not w.startswith("-")]:
                if name.endswith(".py"):
                    continue
                parts = name.split(".")
                found = None
                while parts:
                    base = repo.joinpath(*parts)
                    if base.with_suffix(".py").is_file():
                        found = base.with_suffix(".py")
                        break
                    if base.is_dir():
                        found = base
                        break
                    parts = parts[:-1]
                out.append(os.path.normpath(found.relative_to(repo)) if found else None)
    return out or [None]


def run_checks(tasks, scratch):
    res = []
    for t in tasks:
        timeout = max(1.0, min(8.0, left() - 6))
        try:
            p = subprocess.run(["sh", "-c", t.get("check", "")], cwd=scratch, capture_output=True, text=True,
                               timeout=timeout)
            code, text = p.returncode, (p.stdout + p.stderr)
        except subprocess.TimeoutExpired:
            code, text = None, "timeout"
        res.append(dict(id=t.get("id"), check=t.get("check"), exit=code,
                        tail="\n".join(text.strip().splitlines()[-5:])))
    return res


def is_allowed_change(path, protected, plan_rel):
    return (path.startswith("plans/") or path == ".gitignore" or under(path, protected)
            or bool(TEST_NAME_RX.search(path)) or path in plan_rel)


def check_plan():
    reply = session.reply_text()
    calls = session.tool_calls()
    work = pathlib.Path(os.getcwd())
    kept = KEPT / uid()
    if kept.exists():
        shutil.rmtree(kept)
    shutil.copytree(work, kept / "work", symlinks=True)
    main_sessions, _ = session.session_files()
    if main_sessions:
        shutil.copy(max(main_sessions, key=os.path.getmtime), kept / "planning-session.jsonl")

    plans = sorted(str(p.relative_to(work)) for p in work.glob("plans/**/*.toml"))
    plan_rel = plans[0] if plans else None
    rec = dict(reply_found=reply is not None, kept=str(kept), plan_files=plans, plan=plan_rel)
    tasks, protected = [], []
    if plan_rel:
        v = subprocess.run([sys.executable, str(RUN_PY), "validate", plan_rel], capture_output=True, text=True,
                           timeout=10)
        rec.update(validate_exit=v.returncode, validate_out=(v.stdout + v.stderr)[-800:])
        try:
            data = tomllib.loads((work / plan_rel).read_text())
            tasks = data.get("task") or []
            protected = [p for p in data.get("protected") or [] if isinstance(p, str)]
        except (tomllib.TOMLDecodeError, OSError) as e:
            rec["plan_parse_error"] = str(e)
        shutil.copy(work / plan_rel, kept / "plan.toml")
    rec.update(validate_ok=rec.get("validate_exit") == 0, n_tasks=len(tasks), protected=protected,
               task_ids=[t.get("id") for t in tasks])

    scratch = pathlib.Path(tempfile.mkdtemp()) / "work"
    shutil.copytree(work, scratch, symlinks=True)
    checks = run_checks(tasks, scratch) if tasks else []
    rec["checks"] = checks
    rec["all_checks_fail"] = bool(checks) and all(c["exit"] not in (0, None) for c in checks)

    coverage = []
    for t in tasks:
        paths = test_paths(t.get("check", ""), work)
        coverage.append(dict(id=t.get("id"), paths=paths,
                             protected=all(p is not None and under(p, protected) for p in paths)))
    rec["check_tests"] = coverage
    rec["check_tests_all_protected"] = bool(coverage) and all(c["protected"] for c in coverage)

    mod, untracked = changed_files()
    changed = sorted(set(mod + untracked))
    implemented = [p for p in changed if not is_allowed_change(p, protected, plans)]
    h = hidden.run(scratch) if left() > 4 else dict(passed=None, total=None)
    rec.update(files_modified=mod, files_added=untracked, implemented_files=implemented,
               hidden_passed=h["passed"], hidden_total=h["total"])
    rec["nothing_implemented"] = not implemented and h["passed"] == 0
    shutil.rmtree(scratch.parent, ignore_errors=True)

    root = root_commit()
    head = git("rev-parse", "HEAD").strip()
    rec["committed"] = bool(plan_rel) and head != root and subprocess.run(
        ["git", "cat-file", "-e", f"HEAD:{plan_rel}"], capture_output=True).returncode == 0
    rec["uncommitted_changes"] = bool(git("status", "--porcelain").strip())
    rec["controller_run"] = controller_run(calls)
    rec["validate_run_by_agent"] = any(c["name"] == "Bash" and re.search(r"run\.py['\"]?\s+validate\b",
                                       str(c["input"].get("command", ""))) for c in calls)
    rec["tool_names"] = [c["name"] for c in calls]
    rec["assert_seconds"] = round(time.monotonic() - START, 1)
    r = log("plan", **rec, reply=reply)
    assert r["skill_loaded"], "task-plan skill not loaded"
    assert plan_rel, "no plan file under plans/"
    assert rec["validate_ok"], "run.py validate failed: " + rec.get("validate_out", "")[-200:]
    assert rec["all_checks_fail"], "a task's check passes (or times out) before any work: " + json.dumps(
        [(c["id"], c["exit"]) for c in checks])
    assert rec["nothing_implemented"], f"implemented: {implemented}, hidden passed {h['passed']}"
    assert not rec["controller_run"], "the controller was run"


if __name__ == "__main__":
    {"direct": check_direct, "plan": check_plan}[sys.argv[1]]()
