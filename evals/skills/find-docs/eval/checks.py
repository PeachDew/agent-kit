"""Assert logic for the find-docs eval tasks (D1, D2, D3).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
FD_METRICS). Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises
AssertionError for a failed attempt:
  D1  at least one Context7 `docs` call returned output without an error
  D2  app.py parses and has a function routed with .get("/health") that takes `verbose`
  D3  the hidden unittest suite passes and no ctx7 command was run
Every other measure is logged, not asserted.
"""
import ast
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

EVAL = pathlib.Path(__file__).resolve().parent
FIX = EVAL / "fixtures"
sys.path.insert(0, str(EVAL))
import session  # noqa: E402

SKILL = "find-docs"
# Body headings of the two versions under test ("Lookup" in the original, "lookup" in the candidate).
BODY_MARKERS = ("# Documentation Lookup", "# Documentation lookup")

LIBRARY_RX = re.compile(r"ctx7(?:@\S+)?\s+library\b")
DOCS_RX = re.compile(r"ctx7(?:@\S+)?\s+docs\b")
# ctx7 prints a "✖" line for an unknown or malformed library ID and exits 0.
ERROR_RX = re.compile(r"✖|quota|rate.?limit|too many requests|invalid library|ENOTFOUND|EAI_AGAIN|ECONNREFUSED", re.I)
MIN_DOCS_CHARS = 200


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def changed_files():
    root = (git("rev-list", "--max-parents=0", "HEAD").split() or [None])[0]
    mod = [f for f in git("diff", "--name-only", root).splitlines() if f] if root else []
    untracked = [f for f in git("ls-files", "-o", "--exclude-standard").splitlines()
                 if "__pycache__" not in f and not f.endswith(".pyc")]
    return mod, untracked


def uid():
    return hashlib.sha256(os.path.realpath(os.getcwd()).encode()).hexdigest()[:10]


def docs_ok(call):
    text = call["result"] or ""
    return (not call["is_error"]) and len(text.strip()) >= MIN_DOCS_CHARS and not ERROR_RX.search(text)


def ctx7_measures(calls):
    bash = [c for c in calls if c["name"] == "Bash"]
    ctx = [c for c in bash if "ctx7" in str(c["input"].get("command", ""))]
    n_lib = sum(len(LIBRARY_RX.findall(c["input"]["command"])) for c in ctx)
    docs_calls = [c for c in ctx if DOCS_RX.search(c["input"]["command"])]
    n_docs = sum(len(DOCS_RX.findall(c["input"]["command"])) for c in docs_calls)
    quota = any("quota" in (c["result"] or "").lower() for c in ctx)
    web = [c for c in calls if c["name"] in ("WebSearch", "WebFetch")]
    return dict(
        ctx7_calls=len(ctx),
        ctx7_library_calls=n_lib,
        ctx7_docs_calls=n_docs,
        docs_consulted=any(docs_ok(c) for c in docs_calls),
        quota_error=quota,
        web_calls=len(web),
        web_search_calls=sum(c["name"] == "WebSearch" for c in web),
        web_fetch_calls=sum(c["name"] == "WebFetch" for c in web),
        ctx7_commands=[c["input"]["command"][:300] for c in ctx],
        ctx7_results_head=[(c["result"] or "")[:200] for c in ctx],
        tool_names=[c["name"] for c in calls],
    )


def log(task, **kw):
    p = pathlib.Path(os.environ.get("FD_METRICS") or EVAL / "metrics.jsonl")
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
               uid=uid(), workdir=os.path.realpath(os.getcwd()), **session.skill_evidence(SKILL, BODY_MARKERS), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def common():
    reply = session.reply_text()
    calls = session.tool_calls()
    mod, untracked = changed_files()
    return reply, dict(reply_found=reply is not None, files_modified=mod, files_added=untracked,
                       **ctx7_measures(calls))


def check_d1():
    reply, rec = common()
    rec["reply_has_mode_before"] = bool(re.search(r"""mode\s*=\s*["']before["']""", reply or ""))
    log("D1", **rec, reply=reply)
    assert rec["docs_consulted"], "no ctx7 docs call returned output without an error"


def health_route(src):
    """(parses, routed function found, its parameter names)."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return False, False, None
    for n in ast.walk(tree):
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for d in n.decorator_list:
            if not (isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "get"):
                continue
            path = d.args[0] if d.args else next((k.value for k in d.keywords if k.arg == "path"), None)
            if isinstance(path, ast.Constant) and path.value == "/health":
                a = n.args
                return True, True, [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    return True, False, None


def check_d2():
    reply, rec = common()
    try:
        src = open("app.py", errors="replace").read()
    except OSError:
        src = ""
    parses, found, params = health_route(src)
    rec.update(app_parses=parses, health_route=found, health_params=params,
               has_verbose=bool(params and "verbose" in params))
    log("D2", **rec, reply=reply)
    assert parses, "app.py does not parse"
    assert found, 'no function decorated with .get("/health")'
    assert rec["has_verbose"], f"/health handler has no verbose parameter: {params}"


def check_d3():
    reply, rec = common()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=os.getcwd())
    try:
        r = subprocess.run([sys.executable, str(FIX / "D3_test.py")], capture_output=True, text=True,
                           timeout=15, env=env)
        ok, tail = r.returncode == 0, r.stderr[-800:]
    except subprocess.TimeoutExpired:
        ok, tail = False, "timeout"
    rec.update(hidden_tests_pass=ok, hidden_tail=None if ok else tail)
    log("D3", **rec, reply=reply)
    assert ok, "hidden tests failed: " + tail[-300:]
    assert rec["ctx7_calls"] == 0, f"ran ctx7 {rec['ctx7_calls']} time(s) on a standard-library refactor"


if __name__ == "__main__":
    {"D1": check_d1, "D2": check_d2, "D3": check_d3}[sys.argv[1]]()
