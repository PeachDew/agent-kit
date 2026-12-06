# agent-kit

One always-on instructions file (`AGENTS.md`) and a set of skills, written to work in any coding agent and with any model provider. Every part is kept only if a measurement shows it changes what the agent does, or the owner wants it as a preference.

## Layout

| Path | What it is |
|---|---|
| `AGENTS.md` | The always-on rules. Names no tool, skill, or path, so it works before anything else is installed |
| `docs/substrate-ledger.md` | Why each rule exists, how it is checked, and what each probe run found |
| `docs/substrate-triage.md` | Record of how the earlier `CLAUDE.md` was reduced to `AGENTS.md` |
| `install.sh` | Installs the instructions file and the skills for a harness, as links into this checkout |
| `skills/<name>/` | One skill per directory, only what ships: `SKILL.md`, its scripts and references |
| `evals/skills/<name>/` | Everything used to measure that skill: eval specs, `results.md`, and `eval/` (builders, fixtures, answer keys, candidate versions, replies, metrics) |
| `docs/research/` | Research notes supplied by the owner, kept as received |
| `evals/substrate/probes.md` | The catalogue of probes for `AGENTS.md`: task, rule tested, pass condition |
| `evals/substrate/` | Builders that generate eval specs, plus the replies and metrics of each round |

## The flow

```mermaid
flowchart TD
    A["1. Eval harness<br/>prove a with/without comparison works"] --> B["2. AGENTS.md<br/>triage, probe, freeze"]
    B --> C["3. Skills<br/>each one through the gate below"]
    C --> D["4. Activation<br/>one command installs the kit in a new environment"]
    D --> E["5. Orchestration<br/>multi-step workflows, measured the same way"]
    E --> F["6. Upkeep<br/>rerun the probes at each model or harness change"]
    F -.->|"a real failure becomes a new probe"| B
    F -.->|"a real failure becomes a new probe"| C
```

| Step | Status | What it produces |
|---|---|---|
| 1. Eval harness | Done | Caliper runs a task with and without a component, in a fresh context, several times |
| 2. `AGENTS.md` | Done. Frozen as v1 on 2026-12-06 (git tag `agents-v1`) | The file, the ledger, and reusable probes |
| 3. Skills | Done for the ten existing skills (2026-12-06): five in the core set, five optional | Each existing skill kept, trimmed, rewritten, or dropped, with the numbers behind the call |
| 4. Activation | Done. Installer tested against an empty home directory; the owner's Claude Code setup switched to it on 2026-12-06 | `install.sh` |
| 5. Orchestration | Closed by the owner on 2026-12-06 as "nothing more needed for now". One piece exists, the optional skill `task-plan` (a plan file and a controller). Reopened only from an entry in `failures.md` | Workflows built from files and headless runs, so they do not depend on one harness |
| 6. Upkeep | Ongoing | A `failures.md` inbox; probes rerun when the model or harness changes |

`AGENTS.md` was settled before the skills because every skill is measured on top of it. Changing the file later would change every skill's baseline.

## Step 3: what happens to each skill

The question for a skill is the same as for a rule: does the agent do something better with it than without it, and is that worth what it costs?

```mermaid
flowchart TD
    T["Write 3 to 5 tasks the skill is for,<br/>each with a check"] --> B{"Without the skill,<br/>AGENTS.md v1 only:<br/>does the agent already pass?"}
    B -->|"yes"| X["Not needed for this model.<br/>Drop the skill, keep the tasks as a check"]
    B -->|"no"| S{"With the skill:<br/>does it pass?"}
    S -->|"no"| R["Rewrite the skill, or drop it"]
    S -->|"yes"| L{"Does it load on its own<br/>when the task calls for it,<br/>and stay out otherwise?"}
    L -->|"no"| Dsc["Fix the description,<br/>which is what triggers loading"]
    Dsc --> L
    L -->|"yes"| P["Make it portable:<br/>no harness paths,<br/>standard frontmatter only"]
    P --> Tr["Trim: remove a section, rerun.<br/>If results hold, it stays out"]
    Tr --> K["Keep. Record the result"]
```

So yes to both readings: a skill's value is measured first, and its format and size are improved second, only for skills that pass the first test.

What is measured for each skill:

| Measure | Meaning |
|---|---|
| Pass rate without and with | The skill's effect. No difference means no reason to keep it |
| Activation rate | How often the agent loads the skill unprompted on a task that needs it |
| Tokens per passed attempt | What the skill costs for each success |

Skills fall into three kinds, and the check differs:

| Kind | Example | How it is checked |
|---|---|---|
| Format or procedure with a right answer | `conventional-commits`, `task-plan` | A deterministic check on the output |
| Judgment | `codebase-design`, `test-vetting` | A judge model with a rubric, calibrated against the owner's own picks on a blind sample |
| Personal workflow | `obsidian-vault`, `upgrade-mode`, `flashcard`, `grilling`, `context7-docs`, `aiml-salience-scan`, `ml-relevancy-check` | A deterministic check that it loads when asked for, follows its procedure, and stays out of an unrelated request. The run without the skill shows which parts the agent already does unaided |

First result, from step 1: with `conventional-commits`, 12 of 12 attempts passed; without it, 3 of 12. It loaded unprompted in 3 of 3.

## Who decides which output is better

| Kind of question | Who or what decides |
|---|---|
| Has a checkable outcome (the tests catch a seeded bug; a follow-up change touches one file) | A deterministic check. Preferred wherever one can be built |
| Technical judgment with no single checkable outcome | A judge model that is not the model under test, blind to which arm produced the output, with a rubric fixed before any output is seen |
| Taste (how a reply reads to the owner, its length) | The owner, on a blind sample |

The rubric for technical judgment carries two criteria from the owner: prefer what makes the work most efficient and focused, and between a comfortable option and a better one that asks the reader to learn something, prefer the better one. The deciding cases are written up with reasons in each skill's `evals/skills/<name>/results.md`, so the owner can read why a verdict went the way it did.

## Step 4: installing

```bash
./install.sh                 # Claude Code, the core skills
./install.sh pi --all-skills # pi, every skill
./install.sh all --dry-run   # show what would happen for every harness
```

The instructions file and each skill are placed as symbolic links into this checkout, so an edit here is live at once (`--copy` writes independent copies instead). The installer never deletes or overwrites: a destination that already exists is skipped and reported, and with `--force` it is moved aside first.

Two sets of skills. The core set is installed by default: `conventional-commits`, `test-vetting`, `codebase-design`, `grilling`, `upgrade-mode`. The rest are optional (`--all-skills`). Four serve personal routines (`obsidian-vault`, `flashcard`, `aiml-salience-scan`, `ml-relevancy-check`). The fifth, `context7-docs`, routes a requested documentation lookup through one service; without it the agent looks the documentation up on the web. The sixth, `task-plan`, is the orchestration piece described under step 5. Optional skills are re-measured at a model change only while in use.

| Harness | Instructions file | Skills |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` (it has no user-level `AGENTS.md`) | `~/.claude/skills/<name>` |
| pi | `~/.pi/agent/AGENTS.md` | `~/.pi/agent/skills/<name>` |

## Step 5: orchestration, what the evidence allows

The design follows the research notes in `docs/research/2026-12-06-orchestration.md` and this kit's own runs.

| Question | What is known | What the kit does |
|---|---|---|
| Several agents in roles, or one? | Controlled comparisons are mixed, and on one coding benchmark every multi-agent arrangement scored below the single agent | Start from one agent. Add a second only where a run shows it helps |
| Plan before building? | A maintained plan cut cost by about 30% on strong models with no gain in success. Whether a separate planning context adds anything is not isolated | Plan when the work has several dependent parts, not for every edit |
| A separate reviewer in a fresh context? | No clean equal-budget experiment found. In this kit's runs a bare reviewer already found 11.7 to 12 of 12 planted design problems | Treat as an experiment, not a default |
| When to start a fresh context? | No validated length threshold | At a work boundary, with a written hand-off; not at a token count |
| Limits on what an agent may do | An instruction did not stop an unasked deletion in this kit's runs (ledger, 2026-12-06) | Enforce limits in the harness's permission settings, outside the prompt |

The baseline is built: the skill `task-plan`. The agent writes a plan file (`plans/<name>.toml`) of small tasks, each with a goal, a scope, an acceptance condition and a check command, and writes the acceptance tests itself before any work starts. A controller script (`skills/task-plan/scripts/run.py`, standard library only) then starts one fresh agent per task through the harness's non-interactive mode, and runs each check itself. A task passes only if its check passes and no protected file (the acceptance tests, the plan) was changed. The controller stops at the first task that does not pass, resumes from there on the next run, never retries on its own and never commits. Its run records live outside the repository. Only a Claude Code adapter exists; `reference/controller.md` in the skill says how to add one.

What the measurement showed (Sonnet, three attempts per arm, a four-part feature request scored by hidden tests; full tables in `evals/skills/task-plan/results.md`):

| | One direct session | Plan, then controller |
|---|---|---|
| Hidden tests passed | 14 of 14 in 3 of 3 | 14 of 14 in 3 of 3 |
| Tokens, mean | 130K | 593K (230K planning, 364K task agents) |
| Wall time, mean | 25 s | 143 s |
| Runs that finished without a person | 3 of 3 | 2 of 3 |

The run that stopped did so because the planning agent wrote an acceptance test that no code can pass. The task agent left the test alone and reported the contradiction, and the controller stopped, which is the intended behaviour. The skill loaded when a plan was asked for (3 of 3) and stayed out of a plain implementation request (0 of 3).

So on work that fits in one session the plan route costs about 4.5 times as much for the same result, and it is not for that. It is kept as an optional skill for work the owner wants run unattended, with checks the working agent cannot grade or edit itself. Whether it pays on work too long for one session is not measured.

Review by a second agent and a policy for starting a fresh context are not built. For neither does the questions table above give evidence of an effect large enough for this kit to measure.

What this kit can measure: with three attempts per cell, only a large effect shows (0 of 3 against 3 of 3). The effects reported for planning and review on success are a few percentage points, which would take hundreds of task runs to see. A cost difference of 30% shows with far fewer. So an orchestration piece is adopted on a large visible effect or on cost, and a small gain in success is not claimed.

## Running an eval

```bash
export CALIPER_TELEMETRY_DISABLED=1
caliper run <spec>.eval.yaml --k 3 --no-user-customizations \
  --model claude-code:<model-id> --output .caliper/out/<name>.json
caliper compare .caliper/out/<a>.json .caliper/out/<b>.json
```

Caliper starts its agents with the harness's flag that skips permission prompts (`--dangerously-skip-permissions` for Claude Code, caliper 0.24.0). Every result recorded before the `task-plan` eval was produced that way, in temporary work directories. The `task-plan` eval instead uses its own runner (`evals/skills/task-plan/eval/runner.py`): the same isolation, with the agent in `auto` permission mode. New evals should start from that runner. An isolated work directory must also sit outside the user's home directory, because Claude Code reads instruction files from every parent directory.

Conditions that every run keeps: a fresh context per attempt, at least three attempts per cell, a run without the component as the baseline, deterministic checks where the pass condition allows, a judge that is not the model under test, and every check tried first on a hand-made pass and a hand-made fail.

## Changing `AGENTS.md` after the freeze

A rule changes only on a probe result or an owner decision. The change is recorded in the ledger with its date, and the version tag moves.
