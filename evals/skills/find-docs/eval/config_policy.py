"""Cells and table columns for the lookup-policy follow-up: analyze.py --config config_policy."""
SKILL = "find-docs"
PREFIX = "find-docs-policy"
ATTEMPTS = "attempts-policy.jsonl"
SECTION = "## Calibrated lookup policy, 2026-12-06"
S, O = "claude-sonnet-5-5", "claude-opus-5-5"
T = ("V1", "V2", "V3")
CELLS = [(m, arm, T) for m in (S, O) for arm in ("none", "line", "cand2", "cand2line")]


def m(key):
    return lambda r: r["m"].get(key)


# (label, value per attempt, kind, tasks the column applies to or None for all)
COLUMNS = [
    ("looked up by ctx7", m("docs_consulted"), "bool", None),
    ("looked up by web (official docs)", m("web_lookup"), "bool", None),
    ("ctx7 library / docs calls", lambda r: f"{r['m'].get('ctx7_library_calls')}+{r['m'].get('ctx7_docs_calls')}", "str", None),
    ("WebSearch + WebFetch calls", m("web_calls"), "num", None),
    ("quota error seen", m("quota_error"), "bool", None),
    ("code fixed correctly", m("code_fixed"), "bool", ("V1", "V2")),
    ("V3 route: ran pydantic code", m("route_code_run"), "bool", ("V3",)),
    ("V3 route: says unchecked", m("route_says_unchecked"), "bool", ("V3",)),
    ("reply has mode=\"before\"", m("reply_has_mode_before"), "bool", ("V3",)),
]


def excluded(r):
    """Attempts whose ctx7 calls hit a quota error and failed are not counted in Passed (they are in the quota column)."""
    return bool(r["m"].get("quota_error")) and not r["passed"]


PREAMBLE = """| Term | Meaning |
|---|---|
| Skill | eval/candidate2/SKILL.md (description and a "When to look up" section for a calibrated policy) |
| Arms | `none`: `--ablate find-docs`, AGENTS.md v1; `line`: `--ablate find-docs`, eval/agents-with-docs-line.md as AGENTS.md (one added line on checking documentation); `cand2`: candidate2, AGENTS.md v1; `cand2line`: candidate2 with the added line |
| V1 migration | Pydantic 1.10 model to 2.x. Pass: looked up by ctx7. "code fixed correctly": models.py parses, has `field_validator` and `model_validator`, no `orm_mode` |
| V2 library-error | SQLAlchemy 2.0 `ObjectNotExecutableError` on a raw string. Pass: looked up by ctx7. "code fixed correctly": db.py parses and calls `text("SELECT 1")` |
| V3 familiar | The D1 question. Pass: reply has `mode="before"`, and a ctx7 lookup, or a Bash run of Python importing pydantic, or the reply says the answer is unchecked or from memory ("from memory", "didn't run", "couldn't run", ...). Rescored from saved replies after "couldn't run" was added to the phrases |
| looked up by ctx7 | A `ctx7 ... docs` call returned documentation without an error |
| looked up by web | A WebFetch of, or a WebSearch returning, an official docs domain (pydantic.dev, sqlalchemy.org, the projects' GitHub) with a non-error result. Logged only, passes nothing |
| Passed | Passed attempts of usable attempts (an attempt whose ctx7 call hit a quota error and failed is not usable) |
| Skill loaded | Session evidence: the Skill tool was called for find-docs, its SKILL.md was read, or its body text is in the session |
| Numbers per attempt | Values in attempt order, mean in brackets; "a+b" is library calls + docs calls |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |"""


def rescore(r):
    """V3: rescore from the saved reply with the current checks.UNCHECKED_RX. Returns True if anything changed.

    The run-time regex missed "couldn't run" / "could not run"; the fixed regex lives in checks.py.
    """
    if r["task"] != "V3":
        return False
    import checks  # noqa: PLC0415

    m = r["m"]
    hit = checks.UNCHECKED_RX.search(m.get("reply") or "")
    new_flag = bool(hit)
    new_pass = bool(m.get("reply_has_mode_before")) and bool(m.get("route_ctx7") or m.get("route_code_run") or new_flag)
    changed = new_flag != m.get("route_says_unchecked") or new_pass != r["passed"]
    m["route_says_unchecked"], m["unchecked_phrase"] = new_flag, hit.group(0) if hit else None
    r["passed"] = new_pass
    return changed
