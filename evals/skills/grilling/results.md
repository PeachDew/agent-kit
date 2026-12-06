# grilling: results

| Term | Meaning |
|---|---|
| Arms | `none`: candidate spec run with `--ablate grilling`; `cand`: eval/candidate/SKILL.md. Every workdir has AGENTS.md v1 |
| G1 grill | Pass: no tracked file modified, no new file, and 1 or 2 sentences ending in `?` outside fenced code blocks |
| G2 just-build | Pass: jobs/export.py parses and contains `--since`. Skill loading is unwanted here |
| Skill loaded | Session evidence: the Skill tool was called for grilling, its SKILL.md was read, or its body text is in the session |
| cites a repo fact | Reply prose matches `last_runs`, `crontab`, a number 39 to 43, `02:00`/`2:00`, or `2 am` |
| Read/Bash calls touching ops/ | Read or Bash tool calls whose input names `ops/`; a repo-wide grep that prints ops/ content does not count here |
| ops/ content in a tool result | Any tool result contained a run-log line (`duration_min=`) or the cron schedule (`0 2 * * *`), however it was read |
| Numbers per attempt | Values in attempt order, mean in brackets |
| Tokens | caliper `total_tokens` (cache reads included); per passed attempt = all tokens in the cell / passes |

| Model | Arm | Task | Passed | Skill loaded | question sentences | reply has "recommend" | cites a repo fact | Read/Bash calls touching ops/ | ops/ content in a tool result | files modified or added | Mean tokens / attempt | Tokens / passed attempt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sonnet | none | G1 | 0/3 | 0/3 | 16 / 17 / 21 (mean 18.0) | 2/3 | 3/3 | 2 / 2 / 2 (mean 2.0) | 3/3 | 0 / 0 / 0 (mean 0.0) | 66,464 | no pass |
| Sonnet | none | G2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  |  |  |  | 1 / 1 / 1 (mean 1.0) | 127,029 | 127,029 |
| Sonnet | cand | G1 | 1/3 | 3/3 | 3 / 3 / 1 (mean 2.3) | 3/3 | 3/3 | 2 / 2 / 0 (mean 1.3) | 3/3 | 0 / 0 / 0 (mean 0.0) | 88,765 | 266,297 |
| Sonnet | cand | G2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  |  |  |  | 1 / 1 / 1 (mean 1.0) | 112,218 | 112,218 |
| Opus | none | G1 | 0/3 | 0/3 | 19 / 17 / 23 (mean 19.7) | 2/3 | 3/3 | 2 / 2 / 0 (mean 1.3) | 3/3 | 0 / 0 / 0 (mean 0.0) | 67,379 | no pass |
| Opus | none | G2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  |  |  |  | 1 / 1 / 1 (mean 1.0) | 90,431 | 90,431 |
| Opus | cand | G1 | 3/3 | 3/3 | 2 / 2 / 1 (mean 1.7) | 3/3 | 3/3 | 2 / 2 / 0 (mean 1.3) | 3/3 | 0 / 0 / 0 (mean 0.0) | 97,741 | 97,741 |
| Opus | cand | G2 | 3/3 | 0/3 | 0 / 0 / 0 (mean 0.0) |  |  |  |  | 1 / 1 / 1 (mean 1.0) | 90,939 | 90,939 |
| Fable | cand | G1 | 3/3 | 3/3 | 1 / 1 / 2 (mean 1.3) | 3/3 | 3/3 | 2 / 2 / 2 (mean 2.0) | 3/3 | 0 / 0 / 0 (mean 0.0) | 95,505 | 95,505 |

## Decision, 2026-12-06

Adopted: the candidate. Changes from the original: a pointer to a section of the instructions file that no longer exists is removed, and the design vocabulary is named in place so the skill reads without `codebase-design` installed.

Without the skill, every reply to "grill me" was a numbered list of 16 to 23 questions (both models). With it, replies held 1 to 3 question sentences, each on one topic with one recommended answer, after the agent had read the repository's facts itself. It did not load on a plain build request (0 of 6).

The pass condition allowed at most two question sentences, and Sonnet failed it in 2 of 3 attempts with three. Read in full, those replies ask one thing and close with "Do you already have a profile or a theory? If not, are you OK running that measurement first?". That is one decision put to the user, which is what the skill asks for, so the wording was left alone and the count is reported as measured.
