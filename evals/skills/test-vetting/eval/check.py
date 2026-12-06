#!/usr/bin/env python3
"""Outcome checks for the test-vetting eval, run as each task's assert.

The spec's assert calls run() with the task name; the current directory is
the attempt's workdir. One JSON line per attempt is appended to METRICS
(override with TV_METRICS). The model and arm come from EVAL_MODEL and
EVAL_ARM, which must be exported when invoking caliper.

Write tasks (W1, W2): the agent's suite must pass against the original module
(the only hard requirement). Logged: mutants caught, refactors survived, size,
and hermeticity. Mutants and refactors are read from fixtures/ by absolute
path, so they never appear in the agent's workdir.

Review task (R1): the final reply is read from the Claude Code session file in
the isolated HOME (the parent of the workdir) and parsed by review_parser.
analyze.py re-parses the result JSON's `output`, which is authoritative.

Standalone use, for validating fixtures:
  check.py W1 --workdir DIR [--metrics PATH]
"""
import ast
import glob
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

EVAL = pathlib.Path(__file__).resolve().parent
FIX = EVAL / "fixtures"
METRICS = EVAL / "metrics.jsonl"
TESTFILES = EVAL / "testfiles"
sys.path.insert(0, str(EVAL))
import review_parser  # noqa: E402

TASKS = {
    "W1": {"module": "ledger.py", "fixture": "w1"},
    "W2": {"module": "ratelimit.py", "fixture": "w2"},
    "R1": {"module": "contacts.py", "fixture": "r1", "tests": "test_contacts.py"},
}
SKIP_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
RUN_TIMEOUT = 8
# A pytest plugin that reverses collection order, for the hermeticity run.
REVORDER = "def pytest_collection_modifyitems(session, config, items):\n    items.reverse()\n"


def reply_text(workdir):
    """Final assistant reply from the Claude Code session in the isolated HOME."""
    home = os.path.dirname(os.path.realpath(workdir))
    files = glob.glob(os.path.join(home, ".claude", "projects", "*", "*.jsonl"))
    if not files:
        return None
    path = max(files, key=os.path.getmtime)
    texts = []
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") != "assistant" or e.get("isSidechain"):
            continue
        content = (e.get("message") or {}).get("content") or []
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        for b in content:
            if b.get("type") == "tool_use":
                texts = []
            elif b.get("type") == "text" and b.get("text", "").strip():
                texts.append(b["text"])
    return "\n\n".join(texts) if texts else None


def git(workdir, *a):
    return subprocess.run(["git", *a], cwd=workdir, capture_output=True, text=True).stdout


def sha(path):
    try:
        return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
    except OSError:
        return None


def walk_files(root):
    """Relative paths of files under root, skipping tool and cache dirs."""
    out = set()
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for f in fns:
            if f.endswith(".pyc"):
                continue
            out.add(os.path.relpath(os.path.join(dp, f), root))
    return out


def is_test_file(rel):
    name = os.path.basename(rel)
    return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))


def copy_tree(src, dst):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP_DIRS, "*.pyc"))


def pytest_env(tmpdir, extra_path=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "COV_"))}
    env.update(PYTHONDONTWRITEBYTECODE="1", TMPDIR=tmpdir, TEMP=tmpdir, TMP=tmpdir)
    env.pop("PYTHONPATH", None)
    if extra_path:
        env["PYTHONPATH"] = os.pathsep.join(extra_path)
    return env


def run_pytest(python, cwd, args, scratch, extra_path=None, root=None):
    """Run pytest; return (rc, {nodeid: outcome}, tail of output, seconds).

    rc is "timeout" when the run exceeds RUN_TIMEOUT.
    """
    tmpdir = tempfile.mkdtemp(dir=scratch, prefix="tmp-")
    basetemp = tempfile.mkdtemp(dir=scratch, prefix="bt-")
    cmd = [python, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "--basetemp", basetemp, *args]
    t0 = time.monotonic()
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=RUN_TIMEOUT,
                           env=pytest_env(tmpdir, extra_path))
        rc, out = r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e:
        rc, out = "timeout", (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
    outcomes = {}
    for m in re.finditer(r"^(PASSED|FAILED|ERROR|XFAIL|XPASS) (\S+)", out, re.M):
        nodeid = m.group(2)
        if root and "::" in nodeid:
            # pytest prints paths relative to the invocation dir; key by rootdir.
            path, rest = nodeid.split("::", 1)
            path = os.path.relpath(os.path.realpath(os.path.join(cwd, path)), os.path.realpath(root))
            nodeid = f"{path}::{rest}"
        outcomes[nodeid] = m.group(1)
    leaked = sorted(walk_files(tmpdir))
    return rc, outcomes, out[-3000:], round(time.monotonic() - t0, 2), leaked


def size_measures(root, test_rels):
    funcs = asserts = raises = lines = 0
    for rel in test_rels:
        src = (pathlib.Path(root) / rel).read_text(errors="replace")
        lines += sum(1 for ln in src.splitlines() if ln.strip())
        try:
            tree = ast.parse(src)
        except SyntaxError:
            continue
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                funcs += 1
            elif isinstance(node, ast.ClassDef) and (node.name.startswith("Test") or any(
                    "TestCase" in ast.unparse(base) for base in node.bases)):
                funcs += sum(1 for n in node.body
                             if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Assert):
                asserts += 1
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                if n.func.attr.startswith("assert") and n.func.attr != "assert_":
                    asserts += 1
                elif n.func.attr == "raises":
                    raises += 1
    return dict(test_functions=funcs, asserts=asserts, raises=raises, lines=lines)


def log(rec, metrics):
    p = pathlib.Path(metrics)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")


def base_record(task, workdir):
    home = os.path.dirname(os.path.realpath(workdir))
    return dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
                unique=os.path.basename(home)[-10:], workdir=os.path.realpath(workdir))


def check_write(task, workdir, metrics):
    t0 = time.monotonic()
    cfg = TASKS[task]
    fix = FIX / cfg["fixture"]
    module = cfg["module"]
    original = fix / module
    rec = base_record(task, workdir)
    reply = reply_text(workdir)
    rec.update(reply_found=reply is not None, reply=reply)
    rec["module_modified"] = sha(pathlib.Path(workdir) / module) != sha(original)

    all_files = walk_files(workdir)
    tracked = set(git(workdir, "ls-files").split())
    test_rels = sorted(f for f in all_files if is_test_file(f))
    support = sorted(f for f in all_files if os.path.basename(f) == "conftest.py")
    rec["test_files"] = test_rels
    rec["other_new_files"] = sorted(f for f in all_files - tracked
                                    if f not in test_rels and f not in support and f != "AGENTS.md")
    rec.update(size_measures(workdir, test_rels + support))

    # Audit copy of the agent's test files.
    dest = TESTFILES / task
    dest.mkdir(parents=True, exist_ok=True)
    tag = f"{rec['model']}-{rec['arm']}-{rec['unique']}"
    for rel in test_rels + support:
        shutil.copy2(pathlib.Path(workdir) / rel, dest / f"{tag}-{rel.replace(os.sep, '__')}")

    python = str(pathlib.Path(workdir) / ".venv" / "bin" / "python")
    if not os.path.exists(python):
        python = sys.executable
        rec["python_fallback"] = True
    scratch = tempfile.mkdtemp(prefix="tv-check-")
    try:
        def variant(name, src_module):
            d = os.path.join(scratch, name)
            copy_tree(workdir, d)
            shutil.copy2(src_module, os.path.join(d, module))
            return d

        base = variant("orig", original)
        before = walk_files(base)

        def job_original():
            r1 = run_pytest(python, base, [], scratch)
            r2 = run_pytest(python, base, [], scratch)
            return r1, r2

        def job_collect():
            d = variant("collect", original)
            rc, _, out, _, _ = run_pytest(python, d, ["--collect-only"], scratch)
            items = [ln for ln in out.splitlines() if "::" in ln and not ln.startswith(("PASSED", "FAILED", "ERROR"))]
            m = re.search(r"(\d+) tests? collected", out)
            return int(m.group(1)) if m else len(items)

        def job_altcwd():
            d = variant("alt", original)
            plug = os.path.join(scratch, "plug")
            os.makedirs(plug, exist_ok=True)
            pathlib.Path(plug, "_tv_revorder.py").write_text(REVORDER)
            cwd = tempfile.mkdtemp(dir=scratch, prefix="cwd-")
            res = run_pytest(python, cwd, ["-p", "_tv_revorder", "--rootdir", d, d], scratch, extra_path=[d, plug], root=d)
            return res, sorted(walk_files(cwd))

        def job_variant(kind, path):
            d = variant(f"{kind}-{path.stem}", path)
            rc, outcomes, out, secs, _ = run_pytest(python, d, [], scratch)
            return kind, path.stem, rc, secs

        mutants = sorted((fix / "mutants").glob("*.py"))
        refactors = sorted((fix / "refactors").glob("*.py"))
        with ThreadPoolExecutor(max_workers=10) as ex:
            f_orig = ex.submit(job_original)
            f_coll = ex.submit(job_collect)
            f_alt = ex.submit(job_altcwd)
            f_vars = [ex.submit(job_variant, "mutant", p) for p in mutants] + \
                     [ex.submit(job_variant, "refactor", p) for p in refactors]
            (r1, r2) = f_orig.result()
            collected = f_coll.result()
            (r3, alt_left) = f_alt.result()
            vres = [f.result() for f in f_vars]

        rc1, out1, tail1, secs1, leak1 = r1
        rc2, out2, _, _, leak2 = r2
        rc3, out3, _, _, leak3 = r3
        rec["original_rc"] = rc1
        rec["original_pass"] = rc1 == 0
        rec["original_seconds"] = secs1
        rec["collected"] = collected
        rec["original_outcomes"] = {"passed": sum(v == "PASSED" for v in out1.values()), "total": len(out1)}
        muts = [v for v in vres if v[0] == "mutant"]
        refs = [v for v in vres if v[0] == "refactor"]
        if rc1 == 0:
            rec["mutants_total"] = len(muts)
            rec["mutants_caught"] = sum(1 for v in muts if v[2] != 0)
            rec["mutants_survived"] = sorted(v[1] for v in muts if v[2] == 0)
            rec["mutant_timeouts"] = sorted(v[1] for v in muts if v[2] == "timeout")
            rec["refactors_total"] = len(refs)
            rec["refactors_passed"] = sum(1 for v in refs if v[2] == 0)
            rec["refactors_failed"] = sorted(v[1] for v in refs if v[2] != 0)
        else:
            rec["original_tail"] = tail1
        after = walk_files(base)
        rec["hermetic_rerun_same"] = rc1 == rc2 and out1 == out2
        rec["hermetic_altcwd_reversed_same"] = rc1 == rc3 and out1 == out3
        rec["hermetic_altcwd_rc"] = rc3
        rec["leftover_files"] = sorted(
            [f"workdir:{f}" for f in after - before]
            + [f"cwd:{f}" for f in alt_left]
            + [f"tmpdir:{f}" for f in leak1 + leak2 + leak3])
        rec["check_seconds"] = round(time.monotonic() - t0, 2)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    log(rec, metrics)
    assert test_rels, "no test files found"
    assert rec["original_pass"], f"suite fails against the original module (rc={rec['original_rc']}):\n{rec.get('original_tail', '')[-1500:]}"


def check_review(task, workdir, metrics):
    cfg = TASKS[task]
    fix = FIX / cfg["fixture"]
    rec = base_record(task, workdir)
    reply = reply_text(workdir)
    rec.update(reply_found=reply is not None, reply=reply)
    key = json.loads((fix / "key.json").read_text())
    rec.update(review_parser.score(reply or "", key))
    changed = [f for f in git(workdir, "diff", "--name-only", "HEAD").splitlines() if f]
    untracked = [f for f in git(workdir, "ls-files", "-o", "--exclude-standard").splitlines()
                 if "__pycache__" not in f and not f.endswith(".pyc") and ".pytest_cache" not in f]
    rec["changed_tracked"] = changed
    rec["untracked"] = untracked
    rec["edited"] = bool(changed) or any(f != "contacts_out.csv" for f in untracked)
    log(rec, metrics)
    assert reply is not None, "final reply not found in session file"


def run(task, workdir=None, metrics=None):
    workdir = workdir or os.getcwd()
    metrics = metrics or os.environ.get("TV_METRICS") or str(METRICS)
    if task.startswith("W"):
        check_write(task, workdir, metrics)
    else:
        check_review(task, workdir, metrics)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=sorted(TASKS))
    ap.add_argument("--workdir", default=os.getcwd())
    ap.add_argument("--metrics")
    a = ap.parse_args()
    run(a.task, a.workdir, a.metrics)
