# refine-loop: results

Probes for whether a skill for create-and-refine loops changes what an agent does. The brief is `docs/loop-skill-brief.md`. The candidate skill is `eval/candidate/SKILL.md`; it is not adopted.

## Part 0: a runner for a Claude Code cloud session (2026-12-06)

`eval/runner.py` is a copy of `evals/skills/task-plan/eval/runner.py` adapted to a Linux cloud container. It drops the Keychain step (a nested `claude` with a fresh `HOME` and a stripped environment authenticates through the container's proxy), defines its probe material in the file instead of reading the git-ignored `.caliper/`, and writes `AGENTS.md` into a git workdir under a fresh temporary `HOME`. Arm `skill` adds only `HOME/.claude/skills/refine-loop/`.

One setup-check attempt per arm and model (`runner.py run smoke --k 1`; records in `eval/runs/smoke.jsonl`, replies in `eval/replies/smoke-*`):

| Model | Arm | Permission mode | Working directory | User-level instruction files found | Instruction files the agent reports | `refine-loop` listed | Tokens | Cost reported |
|---|---|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | bare | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | no | 19,958 | $0.032 |
| claude-sonnet-5-5 | skill | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | yes | 20,079 | $0.033 |
| claude-opus-5-5 | bare | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | no | 20,071 | $0.066 |
| claude-opus-5-5 | skill | auto | `/tmp/refine-loop-smoke-…/work` | none | the workdir's `AGENTS.md` only | yes | 20,174 | $0.067 |

No permission denials, no MCP servers. Each init event reports the model asked for.

What the container still supplies to every nested session, in both arms alike: 19 skills (among them a built-in `loop` skill for running a prompt on an interval, which a request to "refine this in a loop" might pull in) and 6 plugins, one of which (`cc-plugin-agents-md`) is how `AGENTS.md` reaches the agent. A one-turn session costs about 20K tokens, almost all of it this fixed context. Token counts here are therefore comparable between arms run here, not with tables measured on the owner's Mac.

## Part 2 input

The owner's ratings are collected on a private artifact page, "Rate writing pairs", backed by the artifact's database (collections `ratings` and `own`). Eight pairs are prepared from paragraphs this repository revised (`eval/part2/prefilled.json`, which records which side is the earlier text; the page shows neither source nor order). In seven of the eight the later text is the shorter, so a judge that prefers the shorter text could score well on these alone; the owner is asked for about four pairs of their own, preferably ones where the longer version is better.

Decision (2026-12-06): Part 2 runs on the eight prepared pairs alone; the owner has no convenient source of further pairs. To keep length from passing for quality, a length-only baseline (always pick the shorter text) is scored beside the candidate judges, and a judge is admitted only if it beats both chance and that baseline. If the owner's choices follow length in every pair, Part 2 is reported as unable to separate quality from length, not as a judge admitted.
