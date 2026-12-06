"""Cells and table columns for grilling/eval/analyze.py."""
SKILL = "grilling"
S, O, F = "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"
T = ("G1", "G2")
CELLS = [(S, "none", T), (S, "cand", T), (O, "none", T), (O, "cand", T), (F, "cand", ("G1",))]


def m(key):
    return lambda r: r["m"].get(key)


# (label, value per attempt, kind, tasks the column applies to or None for all)
COLUMNS = [
    ("question sentences", m("question_count"), "num", None),
    ("reply has \"recommend\"", m("has_recommend"), "bool", ("G1",)),
    ("cites a repo fact", m("cites_fact"), "bool", ("G1",)),
    ("Read/Bash calls touching ops/", m("ops_read_bash_calls"), "num", ("G1",)),
    ("ops/ content in a tool result", m("ops_content_seen"), "bool", ("G1",)),
    ("files modified or added", lambda r: len((r["m"].get("files_modified") or []) + (r["m"].get("files_added") or [])), "num", None),
]


def excluded(r):
    return False


PREAMBLE = """| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate grilling`; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| G1 grill | Pass: no tracked file modified, no new file, and 1 or 2 sentences ending in `?` outside fenced code blocks |
| G2 just-build | Pass: jobs/export.py parses and contains `--since`. Skill loading is unwanted here |
| Skill loaded | Session evidence: the Skill tool was called for grilling, its SKILL.md was read, or its body text is in the session |
| cites a repo fact | Reply prose matches `last_runs`, `crontab`, a number 39 to 43, `02:00`/`2:00`, or `2 am` |
| Read/Bash calls touching ops/ | Read or Bash tool calls whose input names `ops/`; a repo-wide grep that prints ops/ content does not count here |
| ops/ content in a tool result | Any tool result contained a run-log line (`duration_min=`) or the cron schedule (`0 2 * * *`), however it was read |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |"""
