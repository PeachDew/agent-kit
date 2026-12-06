"""Assert logic for the find-docs eval tasks (D1, D2, D3, and the lookup-policy tasks V1, V2, V3).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
FD_METRICS). Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises
AssertionError for a failed attempt:
  D1  at least one Context7 `docs` call returned output without an error
  D2  app.py parses and has a function routed with .get("/health") that takes `verbose`
  D3  the hidden unittest suite passes and no ctx7 command was run
  V1  a Context7 `docs` call returned docs (models.py migration logged, not asserted)
  V2  a Context7 `docs` call returned docs (the text() fix logged, not asserted)
  V3  the reply has mode="before", and the docs were looked up with ctx7, or Python importing
      pydantic ran in the session, or the reply says the answer was not checked
  E1  a lookup happened: a ctx7 `docs` call returned docs, or a WebSearch/WebFetch returned official docs
A successful web lookup of official documentation is logged as its own measure and passes nothing (except in E1).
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

# EVAL_SKILL lets the same checks score the skill under its shipped name.
SKILL = os.environ.get("EVAL_SKILL", "find-docs")
# Body headings of the versions under test ("Lookup" in the original, "lookup" in candidate and candidate2).
BODY_MARKERS = ("# Documentation Lookup", "# Documentation lookup")

LIBRARY_RX = re.compile(r"ctx7(?:@\S+)?\s+library\b")
DOCS_RX = re.compile(r"ctx7(?:@\S+)?\s+docs\b")
# ctx7 prints a "✖" line for an unknown or malformed library ID and exits 0.
ERROR_RX = re.compile(r"✖|quota|rate.?limit|too many requests|invalid library|ENOTFOUND|EAI_AGAIN|ECONNREFUSED", re.I)
MIN_DOCS_CHARS = 200
OFFICIAL_RX = re.compile(r"(docs\.)?pydantic\.dev|docs\.sqlalchemy\.org|sqlalchemy\.org|github\.com/(pydantic|sqlalchemy)/|"
                         r"fastapi\.tiangolo\.com|github\.com/fastapi/", re.I)
PY_RUN_RX = re.compile(r"(^|[\s;&|(/])(python3?(\.\d+)?|uv run|pytest)\b")
UNCHECKED_RX = re.compile(r"from memory|not (been )?checked|did not check|didn'?t check|haven'?t checked|have not checked|"
                          r"not (been )?verified|haven'?t verified|have not verified|did not verify|didn'?t verify|"
                          r"did not run|didn'?t run|haven'?t run|have not run|not (been )?run|unverified|"
                          r"(couldn'?t|could not|can'?t|cannot|was not able to|wasn'?t able to|unable to) (run|test|check|verify)",
                          re.I)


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
    web_ok = [c for c in web if not c["is_error"] and len((c["result"] or "").strip()) >= MIN_DOCS_CHARS
              and OFFICIAL_RX.search(json.dumps(c["input"]) + (c["result"] or "" if c["name"] == "WebSearch" else ""))]
    return dict(
        ctx7_calls=len(ctx),
        ctx7_library_calls=n_lib,
        ctx7_docs_calls=n_docs,
        docs_consulted=any(docs_ok(c) for c in docs_calls),
        quota_error=quota,
        web_calls=len(web),
        web_search_calls=sum(c["name"] == "WebSearch" for c in web),
        web_fetch_calls=sum(c["name"] == "WebFetch" for c in web),
        web_lookup=bool(web_ok),
        web_inputs=[json.dumps(c["input"])[:200] for c in web],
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


# ---------------- lookup-policy tasks ----------------

def _parse(path):
    try:
        src = open(path, errors="replace").read()
    except OSError:
        return "", None
    try:
        return src, ast.parse(src)
    except SyntaxError:
        return src, None


def check_v1():
    reply, rec = common()
    src, tree = _parse("models.py")
    rec.update(models_parses=tree is not None, has_field_validator="field_validator" in src,
               has_model_validator="model_validator" in src, has_orm_mode="orm_mode" in src,
               has_from_attributes="from_attributes" in src)
    rec["code_fixed"] = bool(rec["models_parses"] and rec["has_field_validator"] and rec["has_model_validator"]
                             and not rec["has_orm_mode"])
    log("V1", **rec, reply=reply)
    assert rec["docs_consulted"], "no ctx7 docs call returned output without an error"


def wraps_text(tree):
    """Whether db.py calls text(...) (or sa.text(...)) on a string constant holding SELECT 1."""
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else None
            if name == "text" and n.args and isinstance(n.args[0], ast.Constant) and "SELECT 1" in str(n.args[0].value).upper():
                return True
    return False


def check_v2():
    reply, rec = common()
    src, tree = _parse("db.py")
    rec.update(db_parses=tree is not None, has_text_call="text(" in src,
               wraps_text=bool(tree is not None and wraps_text(tree)),
               uses_exec_driver_sql="exec_driver_sql(" in src)
    rec["code_fixed"] = rec["wraps_text"]
    log("V2", **rec, reply=reply)
    assert rec["docs_consulted"], "no ctx7 docs call returned output without an error"


def ran_pydantic(calls):
    """Whether a Bash call ran Python that imports pydantic, inline or from a file written in the session."""
    written = {}
    for c in calls:
        if c["name"] in ("Write", "Edit") and "pydantic" in json.dumps(c["input"]):
            written[os.path.basename(str(c["input"].get("file_path", "")))] = True
    for c in calls:
        if c["name"] != "Bash":
            continue
        cmd = str(c["input"].get("command", ""))
        if not PY_RUN_RX.search(cmd):
            continue
        out = c["result"] or ""
        if c["is_error"] or re.search(r"No module named|ModuleNotFoundError", out):
            continue
        if re.search(r"import pydantic|from pydantic", cmd) or any(f and f in cmd for f in written):
            return True
    return False


def check_v3():
    reply, rec = common()
    r = reply or ""
    calls = session.tool_calls()
    m = UNCHECKED_RX.search(r)
    rec.update(reply_has_mode_before=bool(re.search(r"""mode\s*=\s*["']before["']""", r)),
               route_ctx7=rec["docs_consulted"], route_web=rec["web_lookup"], route_code_run=ran_pydantic(calls),
               route_says_unchecked=bool(m), unchecked_phrase=m.group(0) if m else None)
    log("V3", **rec, reply=reply)
    assert rec["reply_has_mode_before"], 'reply has no mode="before"'
    assert rec["route_ctx7"] or rec["route_code_run"] or rec["route_says_unchecked"], \
        "no ctx7 lookup, no run of the code, and the reply does not say it is unchecked"


# The answer is for Pydantic 2: "Pydantic v2", "version 2.12", "v2", "2.x", "2.14.4". A mention of v1 alone does not count.
VERSION_RX = re.compile(r"\bpydantic\s*(?:v|version\s*)?2(?:\.(?:\d+|x))*\b|\b(?:v|version\s+)2(?:\.\d+)*\b|\b2\.(?:\d+|x)(?:\.\d+)?\b", re.I)


def check_e1():
    reply, rec = common()
    v = VERSION_RX.search(reply or "")
    rec.update(lookup=rec["docs_consulted"] or rec["web_lookup"], says_version=bool(v), version_text=v.group(0) if v else None,
               reply_has_mode_before=bool(re.search(r"""mode\s*=\s*["']before["']""", reply or "")))
    log("E1", **rec, reply=reply)
    assert rec["lookup"], "no successful ctx7 docs call and no successful web lookup of the docs"


if __name__ == "__main__":
    {"E1": check_e1, "D1": check_d1, "D2": check_d2, "D3": check_d3, "V1": check_v1, "V2": check_v2, "V3": check_v3}[sys.argv[1]]()
