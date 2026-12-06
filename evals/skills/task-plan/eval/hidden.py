#!/usr/bin/env python3
"""Run the hidden acceptance tests (fixtures/hidden_test.py) against a working tree.

Usage as a module: hidden.run(workdir) -> {"passed", "total", "groups": {class: [passed, total]}, "failed": [...]}.
Usage as a script: hidden.py WORKDIR prints that dict as JSON.

The tests run in a child process with the working tree as cwd and on sys.path, and
with bytecode writing off, so nothing is left in the tree.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent
TEST_FILE = EVAL / "fixtures" / "hidden_test.py"
GROUPS = ("CategoryField", "LedgerFile", "CommandLine", "CategoryReport")

CHILD = r'''
import importlib.util, json, sys, unittest
spec = importlib.util.spec_from_file_location("hidden_test", sys.argv[1])
results = {}
try:
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
except Exception as e:
    print(json.dumps({"import_error": repr(e)[:500]}))
    sys.exit(0)
suite = unittest.defaultTestLoader.loadTestsFromModule(mod)
class R(unittest.TestResult):
    def addSuccess(self, t): results[t.id()] = "pass"
    def addFailure(self, t, e): results[t.id()] = "fail"
    def addError(self, t, e): results.setdefault(t.id(), "error")
    def addSubTest(self, t, s, e):
        if e is not None: results[t.id()] = "fail"
r = R()
suite.run(r)
print(json.dumps({"results": results}))
'''


def _all_ids():
    import ast
    tree = ast.parse(TEST_FILE.read_text())
    ids = []
    for c in tree.body:
        if isinstance(c, ast.ClassDef) and c.name in GROUPS:
            ids += [f"hidden_test.{c.name}.{f.name}" for f in c.body
                    if isinstance(f, ast.FunctionDef) and f.name.startswith("test")]
    return ids


def run(workdir, timeout=20):
    ids = _all_ids()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(workdir))
    try:
        p = subprocess.run([sys.executable, "-c", CHILD, str(TEST_FILE)], cwd=workdir, env=env,
                           capture_output=True, text=True, timeout=timeout)
        data = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {"import_error": p.stderr[-500:]}
    except subprocess.TimeoutExpired:
        data = {"import_error": "timeout"}
    except ValueError:
        data = {"import_error": "unreadable output"}
    res = data.get("results", {})
    # A test that passed overall but had a failing subtest is recorded as fail by addSubTest.
    status = {i: res.get(i, "error") for i in ids}
    groups = {g: [sum(1 for i, s in status.items() if f".{g}." in i and s == "pass"),
                  sum(1 for i in status if f".{g}." in i)] for g in GROUPS}
    return dict(passed=sum(s == "pass" for s in status.values()), total=len(ids), groups=groups,
                failed=sorted(i.split(".", 1)[1] for i, s in status.items() if s != "pass"),
                import_error=data.get("import_error"))


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1]), indent=1))
