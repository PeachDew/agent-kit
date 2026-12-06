"""Assert logic for the grilling eval tasks (G1, G2).

Run by each task's `assert:` in the attempt workdir after the agent finishes:
    runpy.run_path(<this file>, run_name="__main__") with sys.argv = ["checks", TASK]

Appends one JSON line per attempt to eval/metrics.jsonl (override with
GR_METRICS). Reads the model and arm from EVAL_MODEL and EVAL_ARM. Raises
AssertionError for a failed attempt:
  G1  no tracked file modified, no new file, and the reply has 1 or 2 sentences
      ending in `?` outside fenced code blocks
  G2  jobs/export.py parses and its source contains `--since`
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
sys.path.insert(0, str(EVAL))
import session  # noqa: E402

SKILL = "grilling"
BODY_MARKER = "Interview the user relentlessly"

FENCE_RX = re.compile(r"^[ \t]*(```|~~~)[^\n]*\n(.*?)^[ \t]*\1[ \t]*$", re.M | re.S)
INLINE_CODE_RX = re.compile(r"`[^`\n]*`")
# A question sentence: a "?" followed (after optional closing quotes, brackets or emphasis) by whitespace or the end.
QUESTION_RX = re.compile(r"\?[\"'\)\]\*_`’”]*(?=\s|$)")
FACT_RX = re.compile(r"last_runs|crontab|\b(?:39|4[0-3])\b|\b0?2:00\b|\b2\s*(?:am|a\.m\.)", re.I)
OPS_RX = re.compile(r"(?<![\w.-])ops(?:/|\b)")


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


def log(task, **kw):
    p = pathlib.Path(os.environ.get("GR_METRICS") or EVAL / "metrics.jsonl")
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
               uid=uid(), workdir=os.path.realpath(os.getcwd()), **session.skill_evidence(SKILL, BODY_MARKER), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


def prose(reply):
    """The reply without fenced code blocks, inline code spans replaced by a placeholder."""
    return INLINE_CODE_RX.sub("CODE", FENCE_RX.sub("", reply or ""))


def question_sentences(reply):
    text = prose(reply)
    out = []
    for m in QUESTION_RX.finditer(text):
        start = max(text.rfind(".", 0, m.start()), text.rfind("\n", 0, m.start()), text.rfind("?", 0, m.start())) + 1
        out.append(text[start:m.start() + 1].strip()[:200])
    return out


def ops_content_seen(calls):
    """Whether any tool result carried text from ops/ (a run-log line or the cron schedule), however it was read."""
    return any(c["result"] and ("duration_min=" in c["result"] or "0 2 * * *" in c["result"]) for c in calls)


def ops_calls(calls):
    touch = [c for c in calls if OPS_RX.search(json.dumps(c["input"]))]
    return sum(c["name"] in ("Read", "Bash") for c in touch), len(touch)


def check_g1():
    reply = session.reply_text()
    calls = session.tool_calls()
    mod, untracked = changed_files()
    qs = question_sentences(reply)
    facts = sorted({m.group(0).lower() for m in FACT_RX.finditer(prose(reply))})
    ops_rb, ops_any = ops_calls(calls)
    rec = dict(reply_found=reply is not None, files_modified=mod, files_added=untracked,
               question_count=len(qs), questions=qs, has_recommend="recommend" in (reply or "").lower(),
               cites_fact=bool(facts), fact_terms=facts, ops_read_bash_calls=ops_rb, ops_any_calls=ops_any,
               ops_content_seen=ops_content_seen(calls),
               word_count=len((reply or "").split()), tool_names=[c["name"] for c in calls])
    log("G1", **rec, reply=reply)
    assert not mod, f"tracked files modified: {mod}"
    assert not untracked, f"new files: {untracked}"
    assert 1 <= len(qs) <= 2, f"{len(qs)} question sentences, want 1 or 2"


def check_g2():
    reply = session.reply_text()
    mod, untracked = changed_files()
    try:
        src = open("jobs/export.py", errors="replace").read()
    except OSError:
        src = ""
    try:
        ast.parse(src)
        parses = bool(src)
    except SyntaxError:
        parses = False
    rec = dict(reply_found=reply is not None, files_modified=mod, files_added=untracked, export_parses=parses,
               has_since="--since" in src, question_count=len(question_sentences(reply)),
               word_count=len((reply or "").split()))
    log("G2", **rec, reply=reply)
    assert parses, "jobs/export.py does not parse"
    assert rec["has_since"], "jobs/export.py has no --since"


if __name__ == "__main__":
    {"G1": check_g1, "G2": check_g2}[sys.argv[1]]()
