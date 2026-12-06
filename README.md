# agent-kit

One always-on instructions file (`AGENTS.md`) and a set of skills, written to work in any coding agent and with any model provider. Every part is kept only if a measurement shows it changes what the agent does, or the owner wants it as a preference.

## Layout

| Path | What it is |
|---|---|
| `AGENTS.md` | The always-on rules. Names no tool, skill, or path, so it works before anything else is installed |
| `docs/substrate-ledger.md` | Why each rule exists, how it is checked, and what each probe run found |
| `docs/substrate-triage.md` | Record of how the earlier `CLAUDE.md` was reduced to `AGENTS.md` |
| `skills/<name>/` | One skill per directory, only what ships: `SKILL.md`, its scripts and references |
| `evals/skills/<name>/` | Everything used to measure that skill: eval specs, `results.md`, and `eval/` (builders, fixtures, answer keys, candidate versions, replies, metrics) |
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
| 3. Skills | Done for the ten existing skills, all adopted (2026-12-06). One open question on `find-docs`, in its `results.md` | Each existing skill kept, trimmed, rewritten, or dropped, with the numbers behind the call |
| 4. Activation | Not started | An install script, tested from an empty home directory; the dotfiles repo consumes this kit |
| 5. Orchestration | Not started | Workflows built from files and headless runs, so they do not depend on one harness |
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
| Format or procedure with a right answer | `conventional-commits` | A deterministic check on the output |
| Judgment | `codebase-design`, `test-vetting` | A judge model with a rubric, calibrated against the owner's own picks on a blind sample |
| Personal workflow | `obsidian-vault`, `upgrade-mode`, `flashcard`, `grilling`, `find-docs`, `aiml-salience-scan`, `ml-relevancy-check` | A deterministic check that it loads when asked for, follows its procedure, and stays out of an unrelated request. The run without the skill shows which parts the agent already does unaided |

First result, from step 1: with `conventional-commits`, 12 of 12 attempts passed; without it, 3 of 12. It loaded unprompted in 3 of 3.

## Who decides which output is better

| Kind of question | Who or what decides |
|---|---|
| Has a checkable outcome (the tests catch a seeded bug; a follow-up change touches one file) | A deterministic check. Preferred wherever one can be built |
| Technical judgment with no single checkable outcome | A judge model that is not the model under test, blind to which arm produced the output, with a rubric fixed before any output is seen |
| Taste (how a reply reads to the owner, its length) | The owner, on a blind sample |

The rubric for technical judgment carries two criteria from the owner: prefer what makes the work most efficient and focused, and between a comfortable option and a better one that asks the reader to learn something, prefer the better one. The deciding cases are written up with reasons in each skill's `evals/skills/<name>/results.md`, so the owner can read why a verdict went the way it did.

## Running an eval

```bash
export CALIPER_TELEMETRY_DISABLED=1
caliper run <spec>.eval.yaml --k 3 --no-user-customizations \
  --model claude-code:<model-id> --output .caliper/out/<name>.json
caliper compare .caliper/out/<a>.json .caliper/out/<b>.json
```

Conditions that every run keeps: a fresh context per attempt, at least three attempts per cell, a run without the component as the baseline, deterministic checks where the pass condition allows, a judge that is not the model under test, and every check tried first on a hand-made pass and a hand-made fail.

## Changing `AGENTS.md` after the freeze

A rule changes only on a probe result or an owner decision. The change is recorded in the ledger with its date, and the version tag moves.
