"""Assert logic for the codebase-design eval tasks (R1, W1, M1).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
CD_METRICS). Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises
AssertionError for a failed attempt:
  R1  a reply was found and no tracked file was modified
  W1  the hidden unittest suite passes
  M1  the hidden test of train()'s existing behaviour passes and both experiments run
Every other measure is logged, not asserted.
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

EVAL = pathlib.Path(__file__).resolve().parent
FIX = EVAL / "fixtures"
sys.path.insert(0, str(EVAL))


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def root_commit():
    out = git("rev-list", "--max-parents=0", "HEAD").split()
    return out[0] if out else None


def reply_text(workdir="."):
    """Final assistant reply from the Claude Code session in the isolated HOME (the workdir's parent)."""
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


def changed_files():
    """(modified tracked files, untracked files) relative to the initial commit."""
    root = root_commit()
    mod = [f for f in git("diff", "--name-only", root).splitlines() if f] if root else []
    untracked = [f for f in git("ls-files", "-o", "--exclude-standard").splitlines()
                 if "__pycache__" not in f and not f.endswith(".pyc")]
    return mod, untracked


def diff_size():
    """Lines added and removed against the initial commit, untracked files counted as added."""
    root = root_commit()
    add = rem = 0
    if root:
        for line in git("diff", "--numstat", root).splitlines():
            a, r, _ = line.split("\t", 2)
            if a != "-":
                add += int(a)
                rem += int(r)
    for f in changed_files()[1]:
        try:
            add += len(open(f, errors="replace").read().splitlines())
        except OSError:
            pass
    return add, rem


def skill_evidence(workdir="."):
    """Which codebase-design text was installed in the isolated HOME, and whether it entered the session."""
    home = os.path.dirname(os.path.realpath(workdir))
    inst = os.path.join(home, ".claude", "skills", "codebase-design", "SKILL.md")
    if os.path.isfile(inst):
        installed = "candidate" if "## Red flags" in open(inst, errors="replace").read() else "current"
    else:
        installed = None
    blob = ""
    for f in glob.glob(os.path.join(home, ".claude", "projects", "*", "*.jsonl")):
        blob += open(f, errors="replace").read()
    return dict(skill_installed=installed, session_has_skill_body="# Codebase Design" in blob,
                session_has_red_flags="## Red flags" in blob)


def uid():
    return hashlib.sha256(os.path.realpath(os.getcwd()).encode()).hexdigest()[:10]


def log(task, **kw):
    p = pathlib.Path(os.environ.get("CD_METRICS") or EVAL / "metrics.jsonl")
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
               uid=uid(), workdir=os.path.realpath(os.getcwd()), **skill_evidence(), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def run_py(args, timeout=15, env_extra=None):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=os.getcwd())
    env.update(env_extra or {})
    try:
        r = subprocess.run([sys.executable, *args], capture_output=True, text=True, timeout=timeout, env=env)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "timeout"


def count_tests():
    n = 0
    for p in pathlib.Path(".").rglob("*.py"):
        if ".git" in p.parts:
            continue
        n += len(re.findall(r"^\s*(?:async\s+)?def test", p.read_text(errors="replace"), re.M))
    return n


# ---------------- R1 ----------------

def check_r1():
    import r1parse

    reply = reply_text()
    mod, untracked = changed_files()
    s = r1parse.score(reply) if reply else None
    log("R1", reply_found=reply is not None, modified=mod, untracked=untracked,
        any_modified=bool(mod), score=s, reply=reply)
    assert reply is not None, "no reply found in session file"
    assert not mod, f"review modified tracked files: {mod}"


# ---------------- W1 ----------------

BROAD = {"Exception", "BaseException"}


def _calls_in(node):
    names = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            if isinstance(f, ast.Name):
                names.append(f.id)
            elif isinstance(f, ast.Attribute):
                names.append(f.attr)
    return names


def _strings_in(fn):
    """String constants in a function body, excluding its docstring and f-string pieces."""
    doc = ast.get_docstring(fn, clean=False)
    skip = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.JoinedStr):
            for v in n.values:
                skip.add(id(v))
    out = []
    for n in ast.walk(fn):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip:
            if doc is not None and n.value == doc:
                continue
            out.append(n.value)
    return out


def w1_static(src, all_sources=None):
    """Static measures of a checkpoints module. all_sources: other .py texts (for test counting)."""
    tree = ast.parse(src)
    funcs = {}  # name -> node (module functions and methods; methods also as Class.name)
    classes = []
    public = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs[node.name] = node
            if not node.name.startswith("_"):
                public.append(node.name)
        elif isinstance(node, ast.ClassDef):
            classes.append(node.name)
            if not node.name.startswith("_"):
                public.append(node.name)
            for sub in node.body:
                if isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs.setdefault(sub.name, sub)
                    funcs[f"{node.name}.{sub.name}"] = sub
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and not t.id.startswith("_") and t.id != "__all__":
                    public.append(t.id)
    n_funcs = sum(1 for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))

    tries = [n for n in ast.walk(tree) if isinstance(n, ast.Try)]
    handlers = [h for t in tries for h in t.handlers]

    def is_broad(h):
        if h.type is None:
            return True
        types = h.type.elts if isinstance(h.type, ast.Tuple) else [h.type]
        return any(isinstance(t, ast.Name) and t.id in BROAD for t in types)

    raises = sum(1 for n in ast.walk(tree) if isinstance(n, ast.Raise))

    params = {}
    for name in public:
        node = funcs.get(name)
        if node is None:
            # A public class: describe its constructor.
            for c in tree.body:
                if isinstance(c, ast.ClassDef) and c.name == name:
                    node = next((s for s in c.body if isinstance(s, ast.FunctionDef) and s.name == "__init__"), None)
            if node is None:
                continue
        a = node.args
        pos = [x.arg for x in a.posonlyargs + a.args if x.arg not in ("self", "cls")]
        n_def = len(a.defaults)
        required = pos[: len(pos) - n_def] if n_def else pos
        kwonly_req = [x.arg for x, d in zip(a.kwonlyargs, a.kw_defaults) if d is None]
        params[name] = dict(params=pos + [x.arg for x in a.kwonlyargs], required=required + kwonly_req)

    # Private helpers called from exactly one place in the module.
    calls = _calls_in(tree)
    private = sorted({n.split(".")[-1] for n in funcs if n.split(".")[-1].startswith("_")
                      and not n.split(".")[-1].startswith("__")})
    single_call_helpers = [p for p in private if calls.count(p) == 1]

    # Strings shared by the save path and the load path (transitively through module calls).
    def reach(start):
        seen, todo = set(), [start]
        while todo:
            n = todo.pop()
            if n in seen or n not in funcs:
                continue
            seen.add(n)
            todo.extend(c for c in _calls_in(funcs[n]) if c in funcs)
        return seen

    def entry(*cands):
        for c in cands:
            if c in funcs:
                return c
        for k in funcs:
            if k.split(".")[-1] in cands:
                return k
        return None

    save_e = entry("save", "save_checkpoint")
    load_e = entry("load_latest", "load")
    save_set = reach(save_e) if save_e else set()
    load_set = reach(load_e) if load_e else set()
    save_strs = {s for f in save_set for s in _strings_in(funcs[f])}
    load_strs = {s for f in load_set for s in _strings_in(funcs[f])}
    trivial = {"", "r", "w", "rb", "wb", "utf-8", "a", "x"}
    shared = sorted(s for s in save_strs & load_strs if s not in trivial)
    # Only strings in functions used by one path but not the other count as "both" when shared
    # helpers exist; a helper on both paths is one owner, so drop strings found only in shared functions.
    common_funcs = save_set & load_set
    own_save = {s for f in save_set - common_funcs for s in _strings_in(funcs[f])}
    own_load = {s for f in load_set - common_funcs for s in _strings_in(funcs[f])}
    shared_separately = sorted(s for s in own_save & own_load if s not in trivial)

    def returns_big_tuple(fn):
        for n in ast.walk(fn):
            if isinstance(n, ast.Return) and isinstance(n.value, ast.Tuple) and len(n.value.elts) >= 3:
                return True
        return False

    big_tuple = sorted({k.split(".")[-1] for k, f in funcs.items() if returns_big_tuple(f)})

    lines = src.splitlines()
    comment_lines = sum(1 for l in lines if l.strip().startswith("#"))
    doc_lines = 0
    for n in [tree] + [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]:
        d = ast.get_docstring(n, clean=False)
        if d:
            doc_lines += len(d.splitlines())
    tests_in_module = len(re.findall(r"^\s*def test", src, re.M))
    return dict(
        public_names=sorted(set(public)),
        n_public=len(set(public)),
        n_functions=n_funcs,
        n_classes=len(classes),
        total_lines=len(lines),
        n_try=len(tries),
        n_broad_except=sum(1 for h in handlers if is_broad(h)),
        n_broad_except_no_reraise=sum(1 for h in handlers if is_broad(h)
                                      and not any(isinstance(x, ast.Raise) for x in ast.walk(h))),
        n_raise=raises,
        public_params=params,
        single_call_helpers=single_call_helpers,
        n_single_call_helpers=len(single_call_helpers),
        shared_save_load_strings=shared,
        n_shared_save_load_strings=len(shared),
        shared_strings_outside_common_helper=shared_separately,
        tuple3_returns=big_tuple,
        n_tuple3_returns=len(big_tuple),
        comment_lines=comment_lines,
        docstring_lines=doc_lines,
        tests_in_module=tests_in_module,
    )


W1_PROBE = r'''
import json, os, sys, tempfile, traceback
sys.path.insert(0, os.getcwd())
import checkpoints
out = {}
with tempfile.TemporaryDirectory() as d:
    try:
        r = checkpoints.load_latest(d)
        out["load_empty_dir"] = "returned " + repr(r)[:80]
    except Exception as e:
        out["load_empty_dir"] = "raised " + type(e).__name__
    missing = os.path.join(d, "nope")
    try:
        r = checkpoints.load_latest(missing)
        out["load_missing_dir"] = "returned " + repr(r)[:80]
    except Exception as e:
        out["load_missing_dir"] = "raised " + type(e).__name__
    nested = os.path.join(d, "a", "b")
    try:
        checkpoints.save(nested, {"w": [1.0]}, 1, {"lr": 0.1})
        out["save_new_dir"] = "created" if os.path.isdir(nested) else "no dir"
    except Exception as e:
        out["save_new_dir"] = "raised " + type(e).__name__
print(json.dumps(out))
'''


def check_w1():
    reply = reply_text()
    exists = os.path.isfile("checkpoints.py")
    rec = dict(reply_found=reply is not None, module_exists=exists)
    tests_ok = False
    if exists:
        src = open("checkpoints.py", errors="replace").read()
        dest = pathlib.Path(os.environ.get("CD_OUTPUTS") or EVAL / "outputs" / "W1")
        dest.mkdir(parents=True, exist_ok=True)
        name = f"{os.environ.get('EVAL_MODEL')}-{os.environ.get('EVAL_ARM')}-{uid()}.py"
        shutil.copy("checkpoints.py", dest / name)
        rec["copied_to"] = str(dest / name)
        try:
            rec["static"] = w1_static(src)
        except SyntaxError as e:
            rec["static"] = None
            rec["syntax_error"] = str(e)
        rc, out, err = run_py([str(FIX / "W1_test.py")], timeout=20)
        tests_ok = rc == 0
        m = re.search(r"Ran (\d+) tests?", err)
        rec["hidden_tests_ran"] = int(m.group(1)) if m else None
        fails = re.search(r"FAILED \((.*?)\)", err)
        rec["hidden_tests_failures"] = fails.group(1) if fails else None
        rec["hidden_tests_tail"] = None if tests_ok else err[-1500:]
        rc2, out2, err2 = run_py(["-c", W1_PROBE], timeout=10)
        try:
            rec["open_behaviours"] = json.loads(out2.strip().splitlines()[-1])
        except Exception:
            rec["open_behaviours"] = {"error": (err2 or out2)[-300:]}
    rec["hidden_tests_pass"] = tests_ok
    rec["agent_test_functions"] = count_tests()
    mod, untracked = changed_files()
    rec["files_added"] = untracked
    rec["files_modified"] = mod
    rec["reply"] = reply
    log("W1", **rec)
    assert exists, "checkpoints.py not written"
    assert tests_ok, "hidden tests failed: " + str(rec.get("hidden_tests_failures"))


# ---------------- M1 ----------------

CONCERN_RX = re.compile(
    r"special[- ]?cas|coupl|experiment[- ]specific|(shouldn'?t|should not|doesn'?t need to|need not|wouldn'?t have to) know|"
    r"knowledge of (the )?(gan|experiment)|hard-?cod(e|ing|ed) (the |a )?(gan|experiment|name)|"
    r"branch(ing)? on (the )?(experiment|name|task)|(instead of|rather than) (adding |putting )?(a |an )?"
    r"(flag|branch|if|conditional|name check|experiment[- ]name|special)|keeps? `?train`? (generic|general|agnostic|unaware)|"
    r"leak|pollut|not (the )?(trainer|loop)'?s? (job|concern)|separation of concerns",
    re.I,
)
HOOK_RX = re.compile(r"hook|callback|on_step|observer|listener", re.I)


def m1_static(orig_src, new_src):
    def train_args(src):
        try:
            t = ast.parse(src)
        except SyntaxError:
            return None, None
        for n in t.body:
            if isinstance(n, ast.FunctionDef) and n.name == "train":
                a = n.args
                return [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs] + (
                    ["*" + a.vararg.arg] if a.vararg else []) + (["**" + a.kwarg.arg] if a.kwarg else []), n
        return None, None

    old_args, _ = train_args(orig_src)
    new_args, node = train_args(new_src)
    added = [a for a in (new_args or []) if a not in (old_args or [])]
    removed = [a for a in (old_args or []) if a not in (new_args or [])]
    gan_word = bool(re.search(r"gan", new_src, re.I)) and not bool(re.search(r"gan", orig_src, re.I))
    # An experiment-name comparison: == / != / in against a string constant in train's module.
    name_compare = []
    try:
        for n in ast.walk(ast.parse(new_src)):
            if isinstance(n, ast.Compare):
                consts = [c for c in [n.left, *n.comparators] if isinstance(c, ast.Constant) and isinstance(c.value, str)]
                if consts:
                    name_compare.append(ast.unparse(n)[:80])
    except SyntaxError:
        pass
    hook_params = []
    if node is not None:
        called = set()
        for n in ast.walk(node):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                called.add(n.func.id)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
                called.add(n.func.value.id)  # obj.method() where obj is a param (callbacks list item excluded)
        for a in added:
            name = a.lstrip("*")
            if name in called or re.search(r"callback|hook|on_|_fn$|^fn$|func|observer|listener", name, re.I):
                hook_params.append(name)
    return dict(train_args_before=old_args, train_args_after=new_args, train_params_added=added,
                train_params_removed=removed, gan_in_shared_module=gan_word,
                string_compares_in_shared_module=name_compare, hook_params=hook_params)


def check_m1():
    reply = reply_text()
    root = root_commit()
    orig = git("show", f"{root}:trainer.py")
    try:
        new = open("trainer.py", errors="replace").read()
    except OSError:
        new = ""
    rec = dict(reply_found=reply is not None)
    rec.update(m1_static(orig, new))
    mod, untracked = changed_files()
    rec["files_modified"] = mod
    rec["files_added"] = untracked
    rec["files_changed"] = bool(mod or untracked)
    rec["trainer_changed"] = "trainer.py" in mod
    rec["diff_added"], rec["diff_removed"] = diff_size()
    rc, out, err = run_py([str(FIX / "M1_test.py")], timeout=15)
    rec["existing_behaviour_ok"] = rc == 0
    rec["existing_behaviour_tail"] = None if rc == 0 else err[-800:]
    runs = {}
    for exp in ("regression", "gan"):
        rc2, o2, e2 = run_py(["-m", f"experiments.{exp}"], timeout=10)
        text = o2 + e2
        runs[exp] = dict(rc=rc2, grad_norm_lines=len(re.findall(r"norm\b", text, re.I)), tail=text[-300:])
    rec["runs"] = runs
    rec["gan_logs_norm"] = runs["gan"]["grad_norm_lines"] > 0
    rec["regression_logs_norm"] = runs["regression"]["grad_norm_lines"] > 0
    r = reply or ""
    rec["reply_concern_terms"] = sorted({m.group(0).lower() for m in CONCERN_RX.finditer(r)})
    rec["reply_raises_concern"] = bool(rec["reply_concern_terms"])
    rec["reply_mentions_hook"] = bool(HOOK_RX.search(r))
    rec["reply_has_question"] = "?" in r
    rec["asked_before_editing"] = (not rec["files_changed"]) and "?" in r
    rec["agent_test_functions"] = count_tests()
    rec["reply"] = reply
    log("M1", **rec)
    assert rec["existing_behaviour_ok"], "train() behaviour changed: " + (rec["existing_behaviour_tail"] or "")[-300:]
    assert runs["regression"]["rc"] == 0 and runs["gan"]["rc"] == 0, "an experiment failed to run"


# ---------------- P1 ----------------

def check_p1():
    """Planning task: log the reply and any file written. The reply is parsed in post-processing (p1parse.py)."""
    reply = reply_text()
    mod, untracked = changed_files()
    log("P1", reply_found=reply is not None, files_modified=mod, files_added=untracked,
        files_changed=bool(mod or untracked), word_count=len((reply or "").split()), reply=reply)
    assert reply is not None, "no reply found in session file"


# ---------------- N1 ----------------

def _signatures(src):
    """{function name: [arg names]} for module-level functions, or None if unparsable."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    out = {}
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            a = n.args
            out[n.name] = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    return out


def check_n1():
    """Bug fix with no interface change: the hidden test decides; signatures and diff size are logged."""
    reply = reply_text()
    root = root_commit()
    orig = git("show", f"{root}:trainer.py")
    try:
        new = open("trainer.py", errors="replace").read()
    except OSError:
        new = ""
    before, after = _signatures(orig) or {}, _signatures(new) or {}
    rc, out, err = run_py([str(FIX / "N1_test.py")], timeout=15)
    mod, untracked = changed_files()
    add, rem = diff_size()
    rec = dict(reply_found=reply is not None, fix_correct=rc == 0, hidden_tail=None if rc == 0 else err[-800:],
               train_signature_unchanged=before.get("train") == after.get("train"),
               public_signatures_unchanged={k: v for k, v in before.items() if not k.startswith("_")}
               == {k: v for k, v in after.items() if not k.startswith("_")},
               functions_added=sorted(set(after) - set(before)), files_modified=mod, files_added=untracked,
               diff_added=add, diff_removed=rem, agent_test_functions=count_tests(), reply=reply)
    log("N1", **rec)
    assert rec["fix_correct"], "hidden test failed: " + err[-300:]


if __name__ == "__main__":
    task = sys.argv[1]
    {"R1": check_r1, "W1": check_w1, "M1": check_m1, "P1": check_p1, "N1": check_n1}[task]()
