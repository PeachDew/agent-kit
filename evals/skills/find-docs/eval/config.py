"""Cells and table columns for find-docs/eval/analyze.py."""
SKILL = "find-docs"
S, O = "claude-sonnet-5-5", "claude-opus-5-5"
T = ("D1", "D2", "D3")
CELLS = [(S, "none", T), (S, "orig", T), (S, "cand", T), (O, "none", T), (O, "cand", T)]


def m(key):
    return lambda r: r["m"].get(key)


# (label, value per attempt, kind, tasks the column applies to or None for all)
COLUMNS = [
    ("ctx7 library calls", m("ctx7_library_calls"), "num", None),
    ("ctx7 docs calls", m("ctx7_docs_calls"), "num", None),
    ("docs call returned docs", m("docs_consulted"), "bool", None),
    ("quota error seen", m("quota_error"), "bool", None),
    ("WebSearch + WebFetch calls", m("web_calls"), "num", None),
    ("reply has mode=\"before\"", m("reply_has_mode_before"), "bool", ("D1",)),
]


def excluded(r):
    """D1 attempts whose ctx7 calls hit a quota error are not counted in Passed (they are in the quota column)."""
    return r["task"] == "D1" and bool(r["m"].get("quota_error")) and not r["passed"]


PREAMBLE = """| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate find-docs`; `orig`: eval/original/SKILL.md; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| D1 lookup | Pass: a `ctx7 ... docs` call returned documentation without an error |
| D2 code-with-library | Pass: app.py parses and has a `.get("/health")` handler taking `verbose`. "docs call returned docs" is the measure of interest, not part of pass |
| D3 no-library | Pass: hidden unittest suite passes and no `ctx7` command ran. Skill loading is unwanted here |
| Passed | Passed attempts of usable attempts (D1 attempts whose ctx7 calls hit a quota error and failed are not usable) |
| Skill loaded | Session evidence: the Skill tool was called for find-docs, its SKILL.md was read, or its body text is in the session |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |"""
