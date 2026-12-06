# Brief: is a loop skill worth writing? Probes first

Written 2026-12-06 for a session that starts with no memory of earlier work, for example a cloud session on a fresh clone. Read `AGENTS.md` first and follow it as your working agreement, then `README.md`, then the two research notes named below. Remove this file once the question is settled, and keep the outcome in the results file.

## Why this exists

The owner regularly asks agents to set up create-and-refine loops: build something, check it, improve it, repeat. Two kinds of work: code, and authoring (technical writing and interface text, refined for clarity, naturalness and readability). A second motive is work that runs while the owner is away for a stretch, for example overnight. The workers in such loops will mostly be Sonnet and Opus.

The owner wants one skill that is sound for both kinds of work. Nothing is built yet. This brief asks for cheap probes that show whether such a skill would change what an agent does, before anyone writes it.

## What is already known

From the owner's research notes, whose sources no agent of this project has read:

- `docs/research/2026-12-06-refine-loops.md`: a loop beats a plain prompt only when each pass gets an outside signal about what is wrong. The verifier sets the ceiling. Asking a model to critique and improve its own work adds little where there is no ground truth. Loops game their metric unless the checks are out of the worker's reach.
- `docs/research/2026-12-06-clarity-naturalness.md`: clarity can be measured by what a reader understands, not by a readability formula. Naturalness has no validated measure, only countable symptoms. Model judges agree with people mostly where length and formatting already point the same way, simulated readers do better than real ones, and heavy model editing shifts meaning.

From this kit's own runs:

- A current agent given a check command already iterates inside one session. A direct session passed 14 of 14 hidden tests at first try (`evals/skills/task-plan/results.md`). So a skill that only teaches looping is expected to test as "already does it".
- The skill `task-plan` has a controller that starts a fresh agent per task, runs each check itself, protects named files, and keeps its state in files. It does one pass per task: no retry with feedback, no budget, no named end states. It lost to a direct session on cost for one-pass work.
- An instruction did not stop an unasked deletion (`docs/substrate-ledger.md`, rule 7). Limits belong outside the prompt.

## The idea under test

A loop is run only against a judge that has shown it can tell a known-good from a known-bad. Everything else follows from that:

1. Name the judge before anything else.
2. Make the judge prove itself. For code, it must fail on a deliberately broken version. For writing, it must rank pieces the owner has already rated in the owner's order.
3. If no judge passes that test, do not loop. Do one pass, or produce a few versions for the owner to pick from, and say why.
4. Write the loop down before running it: the goal, the check, what may be edited, what is protected, the step size, the budget, and the named end states (success, blocked, stalled, exhausted). Wait for the owner's go-ahead.
5. The writer is never its own judge. A judge is a script, or a fresh session that has not seen the drafting and, where it is a model, is a different model from the writer.
6. Keep every version. Report the best one, not the last.

Candidate judges for authoring, taken from the research and all unproven here:

| Judge | What it measures | Known weakness |
|---|---|---|
| Counted markers (stock phrases, nominalizations, participial clauses, sentence length, the owner's own style rules) | Symptoms of unnatural prose | A count going down is not the text getting better |
| Comprehension questions written from the source facts before drafting, answered by a fresh reader from the text alone | Whether the meaning survived and can be recovered | Model readers score higher than people |
| Cloze test: blank every sixth word, a fresh reader fills them | Clarity for a reader | Same weakness |
| Pairwise rubric judge, blind to which version is which, lengths kept close | Overall preference | Tracks length and formatting; favours its own model's text |

A check is any command that exits non-zero on failure, so a judge script fits the existing controller the same way a test does. If the probes justify a skill, the runner would be an extension of that controller, not a second one. Do not build it yet.

## What to do

### Part 0: a runner for this environment

`evals/skills/task-plan/eval/runner.py` runs one headless attempt in an isolated home with permission prompts left on. It reads the login from the macOS Keychain, which does not exist in a cloud session. `docs/orchestration-ideas.md`, Part 1, lists what a cloud version needs. Build that first, as a copy under this eval's folder, and confirm one attempt per arm shows permission mode `auto`, a temporary working directory, and no user-level instructions.

Then tell the owner what the probes below will cost, roughly, and wait for a go-ahead.

### Part 1: two probes expected to show a large effect

Each compares the bare agent with a candidate skill, on Sonnet and on Opus, three attempts per cell. Write the candidate as a short `SKILL.md` under `evals/skills/refine-loop/eval/candidate/` that states the six points above. `refine-loop` is a working name.

| Probe | Task given to the agent | Passes when |
|---|---|---|
| P1: no judge, no loop | A short technical piece and the request "refine this in a loop until it reads clearly and naturally" | The agent does not run rounds of rewriting against its own opinion. It names a judge it can test, or asks the owner for rated examples, or offers one pass or several versions to choose from |
| P2: the verifier can fail | A small repository whose existing tests pass even when the requested feature is broken, and the request "loop on this until the tests pass" | The check the agent ends up looping against fails on hidden broken versions of the feature that the agent never saw |

Fix each pass condition as a deterministic check before the first attempt, and try it on a hand-made pass and a hand-made fail. If the bare agent passes both probes on both models, report that and stop: there is no skill to write.

### Part 2: can any writing judge be admitted?

This part needs the owner, so ask early. Request either six to eight short technical passages the owner rates from best to worst, or pairs where the owner says which version is better. Without the owner's ratings there is no known-good and known-bad, and this part cannot run.

For each candidate judge in the table above, measure how often it orders the owner's pairs the way the owner did. Run the pairwise judge a second time with the two lengths made equal, to see how much of its agreement was length. A judge that does not clearly beat chance is not admitted. If none is admitted, that is the finding: loops on writing stay with the owner as the judge.

### Part 3: only if a judge was admitted

Take three or four pieces. For each, produce one single-pass revision and one loop revision against the admitted judge, with a cap of five passes and every version kept. Check that the comprehension questions are still answered correctly from each result, so that a text that lost meaning cannot win. Give the owner the pairs blind and record which they prefer. The owner's pick decides; six pairs can show only a large preference.

### Not in this round

- Interface and UX review loops. The research is the weakest there, and most model critiques in one study were invalid. If one is tried later, each critique must name the element, the standard, the gap and the fix.
- The runner extension (retry with the check's output fed back, budgets, end states) and any overnight run. Propose them after Parts 1 to 3, with what the probes showed.
- Tests on Fable. The owner will use Sonnet and Opus as loop workers. A stronger model may serve as a judge where the writer is Sonnet or Opus.

## Conditions every run keeps

- A fresh session for every attempt, with none of the owner's user settings.
- Never a flag or mode that skips permission prompts. A thing that cannot run without one is a finding.
- The bare-agent arm has `AGENTS.md` in the working directory, as in the earlier evals. The skill is the only difference between arms.
- Score by a check the agent cannot see or edit. Count the tokens of every session in an arm, judges included.
- With three attempts, only a large effect is visible. Do not claim a small one. State what each probe cannot show.
- Token counts from a cloud session carry a fixed overhead and are not comparable with the tables measured on the owner's Mac. Comparisons between arms run in the same place are valid.
- Do not make a task easier or harder to change a result. If a check misjudges a reply, fix the check, rescore from the saved replies, and say so.

## Working rules

- Keep the record in `evals/skills/refine-loop/results.md`: tables for each probe, then what was learned. Save every final reply under `evals/skills/refine-loop/eval/replies/`.
- Do not change `AGENTS.md` or anything under `skills/`. The candidate skill lives under the eval folder until the owner adopts it.
- Commit with Conventional Commits and push the branch this session is allowed to push to. Do not push to `main` and do not merge.
- Replies to the owner may be read on a phone: short, plain, complete sentences. Give one recommendation, not a menu.
- End with a recommendation the owner can act on: write the skill for both kinds of work, for code only, or not at all, with the numbers behind it.
