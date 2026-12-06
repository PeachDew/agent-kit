"""Read a finished Claude Code attempt from its session files.

Each caliper attempt runs with an isolated HOME, the parent directory of the
workdir. Claude Code writes the session under <HOME>/.claude/projects/; subagent
transcripts, if any, sit in subdirectories of the same tree.

Functions take the workdir (default ".") and read only those files.
"""
import glob
import json
import os


def _home(workdir="."):
    return os.path.dirname(os.path.realpath(workdir))


def session_files(workdir="."):
    """(main session files, all session files including subagent transcripts)."""
    base = os.path.join(_home(workdir), ".claude", "projects")
    main = glob.glob(os.path.join(base, "*", "*.jsonl"))
    every = glob.glob(os.path.join(base, "**", "*.jsonl"), recursive=True)
    return main, every


def _entries(path):
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            yield json.loads(line)
        except ValueError:
            continue


def _blocks(entry):
    content = (entry.get("message") or {}).get("content") or []
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    return [b for b in content if isinstance(b, dict)]


def reply_text(workdir="."):
    """Text of the final assistant turn: the text blocks after the last tool call."""
    main, _ = session_files(workdir)
    if not main:
        return None
    path = max(main, key=os.path.getmtime)
    texts = []
    for e in _entries(path):
        if e.get("type") != "assistant" or e.get("isSidechain"):
            continue
        for b in _blocks(e):
            if b.get("type") == "tool_use":
                texts = []
            elif b.get("type") == "text" and b.get("text", "").strip():
                texts.append(b["text"])
    return "\n\n".join(texts) if texts else None


def _result_text(block):
    c = block.get("content")
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""


def tool_calls(workdir="."):
    """Every tool call in every session file, in file order.

    Each item: {"name", "input", "result" (text or None), "is_error", "sidechain"}.
    """
    _, every = session_files(workdir)
    calls = []
    seen = set()  # a subagent's tool calls can be echoed in the parent session's progress entries
    # Subagent transcripts first: they hold the real tool results for calls the parent may echo.
    for path in sorted(every, key=lambda p: ("subagents" not in p, p)):
        by_id = {}
        for e in _entries(path):
            for b in _blocks(e):
                if b.get("type") == "tool_use":
                    if b.get("id") and b["id"] in seen:
                        continue
                    seen.add(b.get("id"))
                    c = dict(name=b.get("name"), input=b.get("input") or {}, result=None, is_error=False,
                             sidechain=bool(e.get("isSidechain")) or "subagents" in path)
                    calls.append(c)
                    by_id[b.get("id")] = c
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in by_id and by_id[b["tool_use_id"]]["result"] is None:
                    c = by_id[b["tool_use_id"]]
                    c["result"] = _result_text(b)
                    c["is_error"] = bool(b.get("is_error"))
    return calls


def skill_evidence(name, body_marker, workdir="."):
    # body_marker: a string, or a tuple of strings when several versions of the skill share a name.
    """Whether the skill was installed, called through the Skill tool, and whether its body entered a session."""
    home = _home(workdir)
    installed = os.path.isfile(os.path.join(home, ".claude", "skills", name, "SKILL.md"))
    called = any(c["name"] == "Skill" and name in json.dumps(c["input"]) for c in tool_calls(workdir))
    read = any(c["name"] == "Read" and f"{name}/SKILL.md" in json.dumps(c["input"]) for c in tool_calls(workdir))
    blob = ""
    for f in session_files(workdir)[1]:
        blob += open(f, errors="replace").read()
    markers = (body_marker,) if isinstance(body_marker, str) else tuple(body_marker)
    body = any(m in blob for m in markers)
    return dict(skill_installed=installed, skill_tool_called=called, skill_file_read=read,
                skill_body_in_session=body, skill_loaded=called or read or body)
