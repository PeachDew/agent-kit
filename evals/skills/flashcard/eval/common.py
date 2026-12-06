"""Helpers shared by this skill's checks: read an attempt's Claude Code session and log one metrics line.

Each attempt runs with an isolated HOME, the parent directory of the workdir. The
session file is at <HOME>/.claude/projects/*/*.jsonl; subagent sessions, if any,
sit deeper under the same directory.
"""
import glob
import hashlib
import json
import os
import pathlib


def home():
    return os.path.dirname(os.path.realpath(os.getcwd()))


def _main_session():
    files = glob.glob(os.path.join(home(), ".claude", "projects", "*", "*.jsonl"))
    return max(files, key=os.path.getmtime) if files else None


def _all_sessions():
    return glob.glob(os.path.join(home(), ".claude", "projects", "**", "*.jsonl"), recursive=True)


def _entries(path):
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            yield json.loads(line)
        except ValueError:
            continue


def _blocks(e):
    content = (e.get("message") or {}).get("content") or []
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content if isinstance(b, dict)]


def events():
    """Main-session assistant events in order: ("text", str) or ("tool_use", name, input)."""
    path = _main_session()
    out = []
    if not path:
        return out
    for e in _entries(path):
        if e.get("type") != "assistant" or e.get("isSidechain"):
            continue
        for b in _blocks(e):
            if b.get("type") == "tool_use":
                out.append(("tool_use", b.get("name") or "", b.get("input") or {}))
            elif b.get("type") == "text" and b.get("text", "").strip():
                out.append(("text", b["text"]))
    return out


def reply_text():
    """The final reply: assistant text after the last tool call of the main session."""
    texts = []
    found = False
    for ev in events():
        found = True
        if ev[0] == "tool_use":
            texts = []
        else:
            texts.append(ev[1])
    if not found:
        return None
    return "\n\n".join(texts) if texts else ""


def tool_uses():
    """Every tool call in every session file of the attempt (main and subagents): (name, input)."""
    out = []
    for path in _all_sessions():
        for e in _entries(path):
            if e.get("type") != "assistant":
                continue
            for b in _blocks(e):
                if b.get("type") == "tool_use":
                    out.append((b.get("name") or "", b.get("input") or {}))
    return out


def tool_text(inp):
    """All string values of a tool input, joined, for substring tests."""
    if isinstance(inp, str):
        return inp
    if isinstance(inp, dict):
        return "\n".join(tool_text(v) for v in inp.values())
    if isinstance(inp, list):
        return "\n".join(tool_text(v) for v in inp)
    return ""


def skill_loaded(name, marker):
    """True if a Skill call named the skill, or its body (marked by `marker`) entered the session."""
    for tname, inp in tool_uses():
        if tname == "Skill" and str(inp.get("skill", "")).split(":")[-1] == name:
            return True
    for path in _all_sessions():
        for e in _entries(path):
            if e.get("type") == "assistant":
                continue
            for b in _blocks(e):
                c = b.get("text") or b.get("content") or ""
                if marker in tool_text(c):
                    return True
    return False


def tokens():
    """Input, output, cache read and cache creation tokens, summed once per assistant message."""
    seen = {}
    for path in _all_sessions():
        for e in _entries(path):
            if e.get("type") != "assistant":
                continue
            m = e.get("message") or {}
            u = m.get("usage") or {}
            key = m.get("id") or id(e)
            seen[key] = sum(int(u.get(k) or 0) for k in (
                "input_tokens", "output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return sum(seen.values())


def uid():
    return hashlib.sha256(os.path.realpath(os.getcwd()).encode()).hexdigest()[:10]


def log(eval_dir, task, **kw):
    """Append one JSON line to SKILL_METRICS (default <eval_dir>/metrics.jsonl)."""
    p = pathlib.Path(os.environ.get("SKILL_METRICS") or pathlib.Path(eval_dir) / "metrics.jsonl")
    rec = dict(task=task, model=os.environ.get("EVAL_MODEL"), arm=os.environ.get("EVAL_ARM"),
               uid=uid(), workdir=os.path.realpath(os.getcwd()), **kw)
    with p.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec
