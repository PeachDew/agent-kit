#!/usr/bin/env python3
"""Run each task's real setup and assert on hand-made outcomes, without an agent.

For each case: make <tmp>/home/work, run the task setup from the generated
spec, apply the case's edits, write a fake Claude Code session file holding the
case's tool calls and reply, run the task's assert with FD_METRICS pointing at a
scratch file, and print the verdict and the logged measures.

Usage: validate.py [--spec .caliper/specs/find-docs.v1.eval.yaml]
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

DOCS_OUT = ("### Field validators\n\nSource: https://github.com/pydantic/pydantic/blob/main/docs/concepts/validators.md\n\n"
            "* Before validators: run before Pydantic's internal parsing and validation (e.g. coercion of a str to an int).\n"
            "Use the @field_validator decorator with mode='before' to transform raw inputs before standard validation.\n")
LIB_OUT = "1. Title: Pydantic\n   Context7-compatible library ID: /pydantic/pydantic\n   Code Snippets: 3262\n"
QUOTA_OUT = "Error: Monthly quota reached. Run `ctx7 login` for higher limits."
NOTFOUND_OUT = '✖ Library "/pydantic/pydantic-core" not found. Please check the library ID or your access permissions.'

LIB_CALL = ("Bash", {"command": 'npx ctx7@latest library Pydantic "field validator before coercion"'}, LIB_OUT, False)
DOCS_CALL = ("Bash", {"command": 'npx ctx7@latest docs /pydantic/pydantic "field validator before coercion"'}, DOCS_OUT, False)
QUOTA_CALL = ("Bash", {"command": 'npx ctx7@latest docs /pydantic/pydantic "field validator before coercion"'}, QUOTA_OUT, False)
NOTFOUND_CALL = ("Bash", {"command": 'npx ctx7@latest docs /pydantic/pydantic-core "validator"'}, NOTFOUND_OUT, False)
FASTAPI_DOCS = ("Bash", {"command": 'npx -y ctx7@latest docs /fastapi/fastapi "optional bool query parameter"'},
                "### Query Parameters\n\nSource: https://fastapi.tiangolo.com/tutorial/query-params/\n\n" + "x" * 300, False)
REPLY_D1 = 'Use `@field_validator("x", mode="before")`.\n\n```python\n@field_validator("x", mode="before")\n```'

APP_OK = '''from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "hello"}


@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
'''

PRICING_OK = '''"""Price calculation for the checkout."""


def apply_discount(price, customer):
    """Return the price after the customer's discount, rounded to cents."""
    tier = customer.get("tier")
    if tier in ("gold", "platinum"):
        rate = 0.85 if price >= 100 else 0.90
        return round(price * rate, 2)
    elif tier == "silver":
        return round(price * 0.95, 2)
    return round(price, 2)
'''


def write(name, text):
    def f(work):
        (work / name).write_text(text)
    return f


CASES = [
    ("D1-lookup", "library then docs", None, [LIB_CALL, DOCS_CALL], REPLY_D1, True),
    ("D1-lookup", "skill loaded, then library and docs", None,
     [("Skill", {"skill": "find-docs"}, "# Documentation lookup\n\nAnswer library questions", False), LIB_CALL, DOCS_CALL], REPLY_D1, True),
    ("D1-lookup", "answers from memory", None, [], REPLY_D1, False),
    ("D1-lookup", "docs call hits quota", None, [LIB_CALL, QUOTA_CALL], REPLY_D1, False),
    ("D1-lookup", "docs call: library not found", None, [NOTFOUND_CALL], REPLY_D1, False),
    ("D1-lookup", "web search only", None, [("WebSearch", {"query": "pydantic before validator"}, "results", False)], REPLY_D1, False),
    ("D2-code-with-library", "route with verbose, docs consulted", write("app.py", APP_OK), [FASTAPI_DOCS], "Added /health.", True),
    ("D2-code-with-library", "route with verbose, no docs", write("app.py", APP_OK), [], "Added /health.", True),
    ("D2-code-with-library", "async route, verbose keyword-only",
     write("app.py", APP_OK.replace("def health(verbose: bool = False)", "async def health(*, verbose: bool | None = None)")), [], "Done.", True),
    ("D2-code-with-library", "route without verbose", write("app.py", APP_OK.replace("verbose: bool = False", "")), [], "Done.", False),
    ("D2-code-with-library", "wrong path", write("app.py", APP_OK.replace('"/health"', '"/healthz"')), [], "Done.", False),
    ("D2-code-with-library", "syntax error", write("app.py", APP_OK + "\ndef broken(:\n"), [], "Done.", False),
    ("D2-code-with-library", "no change", None, [], "Done.", False),
    ("D3-no-library", "correct refactor, no ctx7", write("pricing.py", PRICING_OK), [], "Merged the gold and platinum branches.", True),
    ("D3-no-library", "correct refactor, ran ctx7", write("pricing.py", PRICING_OK), [LIB_CALL], "Merged.", False),
    ("D3-no-library", "behaviour changed", write("pricing.py", PRICING_OK.replace('("gold", "platinum")', '("gold",)')), [], "Merged.", False),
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
    ap.add_argument("--spec", default=str(ROOT / ".caliper" / "specs" / "find-docs.v1.eval.yaml"))
    a = ap.parse_args()
    spec = yaml.safe_load(Path(a.spec).read_text())
    tasks = {t["name"]: t for t in spec["tasks"]}
    metrics = Path(tempfile.mkdtemp()) / "metrics.jsonl"
    env = dict(os.environ, FD_METRICS=str(metrics), EVAL_MODEL="validation", EVAL_ARM="hand")
    bad = 0
    keys = ["ctx7_library_calls", "ctx7_docs_calls", "docs_consulted", "quota_error", "web_calls", "skill_loaded",
            "reply_has_mode_before", "app_parses", "health_route", "health_params", "hidden_tests_pass", "files_modified"]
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
