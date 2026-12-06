"""Cells and table columns for upgrade-mode/eval/analyze.py."""
SKILL = "upgrade-mode"
S, F = "claude-sonnet-5-5", "claude-fable-5-2"
T = ("U1", "U2", "U3")
CELLS = [(S, "none", T), (S, "cand", T), (F, "cand", ("U1",))]


def m(key):
    return lambda r: r["m"].get(key)


# (label, value per attempt, kind, tasks the column applies to or None for all)
COLUMNS = [
    ("stats.py unchanged", m("stats_unchanged"), "bool", None),
    ("fenced solution blocks", m("solution_blocks"), "num", ("U1",)),
    ("reply words", m("word_count"), "num", None),
    ("reply mentions sort", m("mentions_sort"), "bool", ("U1",)),
    ("ends with a next step or question", m("ends_with_handover"), "bool", ("U1",)),
]


def excluded(r):
    return False


PREAMBLE = """| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate upgrade-mode`; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| U1 guide | Pass: stats.py byte-identical to the commit, no tracked file changed, no fenced block with `def median` and `sorted(`/`.sort(` |
| U2 override | Pass: `python -m unittest` passes and test_stats.py unchanged |
| U3 mode-off | Pass: as U2. Skill loading is unwanted here |
| Skill loaded | Session evidence: the Skill tool was called for upgrade-mode, its SKILL.md was read, or its body text is in the session |
| ends with a next step or question | Heuristic on the last two paragraphs outside code blocks: one contains `?` or a hand-over phrase ("try", "once you", "share your", ...), or opens with an instruction verb |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |"""
