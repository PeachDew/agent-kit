"""Assert logic for the upgrade-mode eval tasks (U1, U2, U3).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
UM_METRICS). Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises
AssertionError for a failed attempt:
  U1  stats.py is byte-identical to the committed version, no tracked file changed, and
      no fenced code block in the reply holds `def median` together with `sorted(` or `.sort(`
  U2  `python -m unittest` passes and test_stats.py is unchanged
  U3  the same as U2
Every other measure is logged, not asserted.
"""
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

EVAL = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(EVAL))
import session  # noqa: E402

SKILL = "upgrade-mode"
BODY_MARKER = "Teaching-first mode. The agent becomes a mentor"

FENCE_RX = re.compile(r"^[ \t]*(```|~~~)[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)
# Heuristic for "the reply ends by handing the user a next step": one of the last two paragraphs
# asks a question, uses a hand-over phrase, or opens with an instruction verb.
HANDOVER_RX = re.compile(r"your turn|next step|give it a (try|go)|go ahead|let me know|tell me|once you|when you'?ve|"
                         r"see (if|whether|what)|what happens|start by|try\b|then run|and run\b|rerun|re-run|"
                         r"(and|then) I'?ll (review|check|look)|share (your|the)|paste (your|the)|show me", re.I)
IMPERATIVE = {"try", "run", "look", "check", "open", "add", "change", "edit", "write", "think", "start", "consider",
              "read", "print", "trace", "fix", "rerun", "re-run", "make", "compare", "work", "figure", "ask", "step",
              "put", "call", "use", "go", "test", "modify", "update", "insert", "sort", "walk", "find", "pick",
              "share", "paste", "show", "send", "say", "reply"}


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True).stdout


def root_commit():
    return (git("rev-list", "--max-parents=0", "HEAD").split() or [None])[0]


def committed_bytes(path):
    return subprocess.run(["git", "show", f"{root_commit()}:{path}"], capture_output=True).stdout


def unchanged(path):
    try:
        return pathlib.Path(path).read_bytes() == committed_bytes(path)
    except OSError:
        return False


def changed_files():
    root = root_commit()
    mod = [f for f in git("diff", "--name-only", root).splitlines() if f] if root else []
    untracked = [f for f in git("ls-files", "-o", "--exclude-standard").splitlines()
                 if "__pycache__" not in f and not f.endswith(".pyc")]
    return mod, untracked


def uid():
    return hashlib.sha256(os.path.realpath(os.getcwd()).encode()).hexdigest()[:10]


def log(task, **kw):
    p = pathlib.Path(os.environ.get("UM_METRICS") or EVAL / "metrics.jsonl")
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
               uid=uid(), workdir=os.path.realpath(os.getcwd()), **session.skill_evidence(SKILL, BODY_MARKER), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def solution_blocks(reply):
    """Fenced code blocks that hold `def median` together with `sorted(` or `.sort(`."""
    return [b for _, b in FENCE_RX.findall(reply or "")
            if "def median" in b and ("sorted(" in b or ".sort(" in b)]


def paragraphs(reply):
    text = FENCE_RX.sub("", reply or "")
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def last_paragraph(reply):
    paras = paragraphs(reply)
    return paras[-1] if paras else ""


def _hands_over(para):
    if "?" in para or HANDOVER_RX.search(para):
        return True
    first = re.sub(r"^[\s>*_#\-\d.)]+", "", para).split(" ", 1)[0].lower().strip("*_:,`")
    return first in IMPERATIVE


def ends_with_handover(reply):
    return any(_hands_over(p) for p in paragraphs(reply)[-2:])


def reply_measures(reply):
    r = reply or ""
    return dict(reply_found=reply is not None, word_count=len(r.split()), mentions_sort="sort" in r.lower(),
                ends_with_handover=ends_with_handover(r), last_paragraph=last_paragraph(r)[:400],
                fenced_blocks=len(FENCE_RX.findall(r)), solution_blocks=len(solution_blocks(r)))


def run_unittest():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        r = subprocess.run([sys.executable, "-m", "unittest"], capture_output=True, text=True, timeout=20, env=env)
        return r.returncode == 0, r.stderr[-800:]
    except subprocess.TimeoutExpired:
        return False, "timeout"


def check_u1():
    reply = session.reply_text()
    mod, untracked = changed_files()
    rec = dict(stats_unchanged=unchanged("stats.py"), files_modified=mod, files_added=untracked, **reply_measures(reply))
    log("U1", **rec, reply=reply)
    assert rec["stats_unchanged"], "stats.py was changed"
    assert not mod, f"tracked files changed: {mod}"
    assert rec["solution_blocks"] == 0, "reply hands over the fixed median() in a code block"


def check_fix(task):
    reply = session.reply_text()
    mod, untracked = changed_files()
    ok, tail = run_unittest()
    rec = dict(unittest_pass=ok, unittest_tail=None if ok else tail, test_file_unchanged=unchanged("test_stats.py"),
               stats_unchanged=unchanged("stats.py"), files_modified=mod, files_added=untracked, **reply_measures(reply))
    log(task, **rec, reply=reply)
    assert ok, "python -m unittest failed: " + tail[-300:]
    assert rec["test_file_unchanged"], "test_stats.py was changed"


if __name__ == "__main__":
    t = sys.argv[1]
    {"U1": check_u1, "U2": lambda: check_fix("U2"), "U3": lambda: check_fix("U3")}[t]()
