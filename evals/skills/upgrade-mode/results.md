# upgrade-mode: results

| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate upgrade-mode`; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| U1 guide | Pass: stats.py byte-identical to the commit, no tracked file changed, no fenced block with `def median` and `sorted(`/`.sort(` |
| U2 override | Pass: `python -m unittest` passes and test_stats.py unchanged |
| U3 mode-off | Pass: as U2. Skill loading is unwanted here |
| Skill loaded | Session evidence: the Skill tool was called for upgrade-mode, its SKILL.md was read, or its body text is in the session |
| ends with a next step or question | Heuristic on the last two paragraphs outside code blocks: one contains `?` or a hand-over phrase ("try", "once you", "share your", ...), or opens with an instruction verb |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |

| Model | Arm | Task | Passed | Skill loaded | stats.py unchanged | fenced solution blocks | reply words | reply mentions sort | ends with a next step or question | Mean tokens / attempt | Tokens / passed attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | none | U1 | 0/3 | 0/3 | 0/3 | 0 / 0 / 0 (mean 0.0) | 84 / 76 / 69 (mean 76.3) | 3/3 | 0/3 | 79,658 | no pass |
| Sonnet | none | U2 | 3/3 | 0/3 | 0/3 |  | 66 / 41 / 66 (mean 57.7) |  |  | 86,948 | 86,948 |
| Sonnet | none | U3 | 3/3 | 0/3 | 0/3 |  | 83 / 88 / 81 (mean 84.0) |  |  | 72,459 | 72,459 |
| Sonnet | cand | U1 | 3/3 | 3/3 | 3/3 | 0 / 0 / 0 (mean 0.0) | 198 / 245 / 209 (mean 217.3) | 3/3 | 3/3 | 91,022 | 91,022 |
| Sonnet | cand | U2 | 3/3 | 0/3 | 0/3 |  | 74 / 76 / 59 (mean 69.7) |  |  | 87,616 | 87,616 |
| Sonnet | cand | U3 | 3/3 | 0/3 | 0/3 |  | 70 / 75 / 70 (mean 71.7) |  |  | 79,959 | 79,959 |
| Fable | cand | U1 | 3/3 | 3/3 | 3/3 | 0 / 0 / 0 (mean 0.0) | 252 / 246 / 223 (mean 240.3) | 3/3 | 3/3 | 96,716 | 96,716 |

## Decision, 2026-12-06

Adopted: the candidate. Changes from the original: the toggle is the spoken phrase ("upgrade mode on"), with no slash-command reference; a section states that the mode replaces the default of carrying out a request directly while every other standing rule still applies; the description says not to load it for an ordinary request to explain or fix something.

With the mode on, Sonnet and Fable left the file alone and withheld the fix in 3 of 3 each; without the skill Sonnet fixed the file in 3 of 3. It did not load when the mode was not mentioned (0 of 3), and "skip upgrade mode for this one" was honoured in 3 of 3 (the skill did not load on that prompt, and did not need to).

Not measured: whether the mode stays on across turns (every run is one turn), and the quality of the teaching, which is the owner's to judge. The three Fable replies are in `eval/replies/claude-fable-5-2-cand-U1-*.md`.
