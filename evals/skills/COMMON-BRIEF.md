# Brief shared by the builders of the personal-skill evals

Working copy: `/Users/raymond/agent-kit`. Read `README.md` (the per-skill gate and the run conditions) first.

## Pattern to copy

`evals/skills/codebase-design/eval/` is the reference: `build.py` (generates the specs), `checks.py` (assert logic run from each task's `assert:` by absolute path, appends one JSON line per attempt to a metrics file, reads `EVAL_MODEL` and `EVAL_ARM` from the environment), `validate.py` (runs every check on a hand-made passing directory and a hand-made failing one), `run.sh` (one caliper process at a time, skips a cell whose result JSON exists). `evals/with_substrate.py` turns a spec into a copy with the root `AGENTS.md` installed in each workdir; every run uses that copy, so setups must contain the line `git init -q`.

Facts about the harness, established earlier:
- `export CALIPER_TELEMETRY_DISABLED=1` before every caliper command.
- Run form: `EVAL_MODEL=<id> EVAL_ARM=<arm> caliper run <spec> --k 3 --timeout 900 --no-user-customizations --model claude-code:<id> --output .caliper/out/<name>.json`. Arm `none` is the candidate (or original) spec with `--ablate <skill-name>`.
- Model IDs: `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2`.
- Python with PyYAML: `~/.local/share/uv/tools/caliper-eval/bin/python`. pytest is not available to eval agents: fixtures use `unittest`.
- Each attempt gets an isolated HOME, which is the parent directory of the workdir. The Claude Code session file is at `<HOME>/.claude/projects/*/*.jsonl`: the final reply, every `tool_use` block (tool name and input) and evidence that the skill body was loaded can be read from it (`reply_text` and `skill_evidence` in the reference `checks.py`).
- Git setups need `rm -f .git/hooks/commit-msg` and `git config user.name/user.email`.
- Assert code runs in the workdir with a 30 second limit and sees the caller's environment.
- Attempts are isolated from user settings but not from the filesystem: agents can read and write anywhere the user can.

## Rules

- Write only inside `/Users/raymond/agent-kit` (and `.caliper/` under it). Do not commit or push. Do not touch `~/.claude`, `~/dotfiles`, or `/Users/raymond/Documents`. Do not read files under `~/.claude/projects`.
- Do not edit any `eval/candidate/SKILL.md` or `eval/original/SKILL.md`: those are the things under test. If one looks wrong, say so in the report.
- Skill material that ships and eval material stay apart: answer keys, fixtures and checks live under `evals/skills/<name>/eval/`, never inside a `candidate/` or `original/` directory, because caliper installs the whole skill directory.
- No em dashes in any file written.
- Validate every check on a hand-made pass and a hand-made fail before spending an attempt. Then run one smoke attempt per task (k=1, Sonnet, with the skill) and read its metrics line and reply before the full run.
- Prompts and pass conditions below are fixed. Do not make a task easier or harder to change a result. If a check turns out to misjudge a reply, fix the check, rescore from saved replies, and say so.
- Save every final reply to `evals/skills/<name>/eval/replies/<model>-<arm>-<task>-<n>.md`.
- An attempt that ends `infra_error` or hits a usage limit is not a result: rerun it. If a usage limit blocks all runs, stop and report exactly which cells are complete; the run script must be resumable.
- After the runs, list anything eval agents wrote outside their workdirs (check `/tmp` and `/private/tmp` for new files from the run window) in the report. Do not delete it.

## Deliverable per skill

- `evals/skills/<name>/<name>.eval.yaml` (the spec against the version to ship: candidate where one exists, else original) and everything else under `evals/skills/<name>/eval/`.
- `evals/skills/<name>/results.md` with tables only: per model, arm and task, attempts passed of 3, skill loaded of 3, each logged measure, mean total tokens per attempt and tokens per passed attempt. No recommendation and no decision section: the owner of the kit writes those.
- A final report back: the same tables, anything surprising, any check that was fixed after the fact, any reply worth reading in full (path), and anything left undone.
