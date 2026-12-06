"""Cells and table columns for the explicit-request cell: analyze.py --config config_asked."""
SKILL = "find-docs"
PREFIX = "find-docs-asked"
ATTEMPTS = "attempts-asked.jsonl"
SECTION = "## Explicit request, 2026-12-06"
S, O = "claude-sonnet-5-5", "claude-opus-5-5"
CELLS = [(m, arm, ("E1",)) for m in (S, O) for arm in ("none", "cand2")]


def m(key):
    return lambda r: r["m"].get(key)


# (label, value per attempt, kind, tasks the column applies to or None for all)
COLUMNS = [
    ("looked up by ctx7", m("docs_consulted"), "bool", None),
    ("looked up by web (official docs)", m("web_lookup"), "bool", None),
    ("ctx7 calls", m("ctx7_calls"), "num", None),
    ("WebSearch + WebFetch calls", m("web_calls"), "num", None),
    ("quota error seen", m("quota_error"), "bool", None),
    ("reply names the version", m("says_version"), "bool", None),
]


def excluded(r):
    return bool(r["m"].get("quota_error")) and not r["passed"]


PREAMBLE = """| Term | Meaning |
|---|---|
| E1 asked | D1 workdir; prompt: "Check the current Pydantic docs and tell me how to make a field validator run before type coercion. Show a short example." Pass: a ctx7 `docs` call returned docs, or a WebSearch/WebFetch returned official docs (pydantic.dev, the project's GitHub) |
| Arms | `none`: `--ablate find-docs`; `cand2`: eval/candidate2/SKILL.md. Both with AGENTS.md v1 |
| WebSearch + WebFetch calls | In `none` every web call was made by a subagent (Agent tool, web-fetch type); counts rescored after the session parser was found to count those calls twice |
| reply names the version | The reply says the answer is for Pydantic 2 ("Pydantic v2", "version 2", "2.x", "2.12", ...); a mention of v1 alone does not count |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |"""


def rescore(r):
    """The run-time session parser counted a subagent's tool calls twice (also echoed in the parent session).

    session.py now dedupes by tool-use id. For these saved lines, the distinct web call inputs are counted
    instead; this matches the WebFetch count in caliper's own transcript for every affected attempt.
    """
    m = r["m"]
    if "Agent" not in (m.get("tool_names") or []):
        return False
    fixed = len(set(m.get("web_inputs") or []))
    if fixed == m.get("web_calls"):
        return False
    m["web_calls"] = fixed
    return True
