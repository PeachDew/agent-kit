# Hand-off: orchestration, ideation phase

Written 2026-12-06 for a session that starts with no memory of earlier work, for example a cloud session on a fresh clone. Read this file, then `AGENTS.md` (follow it as your working agreement; a cloud session may not load it on its own), then `README.md`.

## Status after the first session (2026-12-06, a Claude Code cloud session)

Read this section first. The rest of the file is the brief that session started from, kept for its background. The full record, with every number, is `docs/orchestration-ideas.md`.

Where things stand:

- Part 1 is done. A cloud session can run the unit tests, the installer, nested headless runs on four models, and the controller on both harnesses. Token counts from it carry 18K to 29K of fixed overhead per session and are not comparable with counts measured on the owner's Mac.
- Part 2 reached a recommendation: build no multi-agent orchestration. The owner reports no work that outgrew a session and few simple mistakes. The one recurring cost is steering one or two mechanisms in a confident plan. The owner has not yet formally closed step 5.
- Part 3 ran one probe (`evals/orchestration/plan-steering/`): five ways of steering an Opus planner, one attempt each. Final plans and total tokens did not differ. Asking the deciding questions before planning halved what the owner reads before steering. A fresh critic and a second competing plan added reading and nothing the owner needed. No steering skill is recommended.
- `failures.md` at the repository root is now the inbox for where the current way of working falls short. The next changes to the kit should come from its entries, not from invented fixtures.

All of this is on the branch `claude/focused-hypatia-08tx1r`, pushed and not merged. The branch `orchestration-ideation` named below was never created.

Open, in the order they matter:

1. The owner decides whether step 5 closes as "nothing more needed for now". The README's step 5 status line then needs updating.
2. Merge the branch into `main`.
3. On the Mac, add the `snag` shell function from `failures.md` to the shell profile and check that a test line lands in the file.
4. `skills/conventional-commits/scripts/lint-commit.sh` rejects two adjacent `Token: value` footers. The fix is one negated condition, described in the ideas file. Commits on this branch put a blank line between two footers to pass.
5. `test_timeout_kills_the_process_group_and_still_runs_the_check` fails on Linux because it counts a zombie as a survivor. The controller is not at fault. Fix the test if the suite should pass off macOS.
6. Not tested: installing the kit in every cloud session through an environment setup script.

Where to work: measurements of record on the Mac, where earlier tables were produced and the personal skills can run. Cloud sessions for ideation, documentation and light probes. Every session ends with its work pushed.

## What this repository is for

One instructions file and a set of skills that work in any coding agent with any model provider. The owner's priorities: simplicity, clarity, and measured effect. A part is kept only if a run shows it changes what the agent does, or the owner wants it as a preference. The owner also wants to learn from the work, so explain reasoning and prefer the better option over the comfortable one.

Steps 1 to 4 in the README are done. This hand-off is about step 5, orchestration: anything beyond one agent in one session.

## What is known so far, and how firmly

From the owner's research notes (`docs/research/2026-12-06-orchestration.md`; the sources behind them were not read by an agent of this project):

- Several agents in roles: results are mixed, and in one study every multi-agent arrangement scored below a single agent on a coding benchmark.
- A maintained plan: about 30% lower cost on strong models, no gain in success.
- A separate reviewer in a fresh context, and a rule for when to reset context: no clean evidence either way.

From this kit's own runs:

- One orchestration experiment exists (`evals/skills/task-plan/results.md`). An agent wrote a plan with acceptance tests, and a controller script ran one fresh agent per task. Against one direct session on the same four-part job: the same result (14 of 14 hidden tests in every attempt) at 4.56 times the tokens and 5.7 times the wall time.
- What that experiment showed: the mechanics work. The plan skill loads when asked for and stays out otherwise, the controller runs the checks itself, no task agent edited a protected test, and when one planner wrote a test that could not pass, the run stopped and said so.
- What it did not show: any benefit. The job fit in one session, so the direct session had no room to fail. The planner was Sonnet, which is not how the owner would use it: planning would be done by a stronger model.
- An instruction did not stop an unasked deletion (`docs/substrate-ledger.md`, rule 7), so limits belong in the harness's permission settings, not in prompts.
- A plain reviewer with no skill already found 11.7 to 12 of 12 planted design problems (`evals/skills/codebase-design/results.md`).

Read together: a single agent in one session is the default, and nothing built so far has shown that more than that pays. The skill `task-plan` is kept as an optional tool for unattended work, not as a recommended way of working.

## The owner's position

A single good agent is enough for most work. Plan-then-act was not convincingly better. The owner is not committed to building any orchestration, and "nothing more is needed" is an acceptable outcome of this phase.

## What to do

### Part 1: find out what this environment can do

Do this first, because it decides what "light testing" can mean here. Try each item and report a table of what worked, with the exact error where it did not:

- Python 3.11 or later, and `python3 -m unittest discover -s evals/skills/task-plan/tests` (9 tests, no model needed).
- `./install.sh claude --all-skills`: does it run, and are the kit's skills then available to you in this session or only in a new one?
- Is a `claude` command present, and can a nested headless run answer a one-line prompt (`claude -p "say ok" --permission-mode auto < /dev/null`)?
- If yes: one task through the controller's `fake` harness, then one through the `claude` harness, on a throwaway repository.
- `evals/skills/task-plan/eval/runner.py` reads the login from the macOS Keychain and is expected to fail elsewhere. Say what a version for this environment would need. Do not build it yet.

Never work around a failure by skipping permission prompts (`--dangerously-skip-permissions`, `bypassPermissions`) or by asking the owner for an API key. A thing that cannot run here is a finding.

### Part 2: ideation, starting from problems

Start from what goes wrong or costs too much in the owner's real work with one agent, not from mechanisms. The first step is to ask the owner, a few questions at a time, where a single session has fallen short for them: work that outgrew one session, results they could not trust without rereading everything, steps they had to watch, cost.

Then lay out candidate ideas. For each: the problem it addresses, the smallest version of it, what observable difference it should make, and whether that difference is large enough for this kit to see (see the limit below). Candidates worth considering, none of them decided:

- A stronger model plans, a cheaper one executes; compared on cost against the stronger model doing everything.
- Work too long for one session: a written hand-off file and a fresh session, against one long session.
- Limits enforced by permission settings instead of instructions.
- Checks run by something other than the agent that did the work, without the rest of the plan machinery.
- Independent tasks run in parallel.
- A second agent reviewing the first one's change.
- Doing nothing more.

Give the owner one recommendation with reasons, not a menu, and wait for their choice before building anything beyond a probe.

### Part 3: light probes only

A probe is one small fixture and one or two attempts per arm, meant to tell whether an idea deserves a proper experiment. Rules that every probe keeps:

- The baseline is one direct session on the same model as the strongest model in the other arm.
- Score by a check that does not depend on the agent's own report, and count all tokens of all sessions.
- With three attempts or fewer, only a large effect is visible (0 of 3 against 3 of 3). A cost difference of about 30% is visible. Do not claim a small gain in success.
- State what the probe cannot show.

The thorough investigation comes later, on whichever ideas survive, and is the owner's call.

## Working rules for this session

- Keep a running record in `docs/orchestration-ideas.md`: each idea, each probe with its numbers, each decision with its reason. Replies to the owner may be read on a phone: short, plain, complete sentences.
- Work on a branch named `orchestration-ideation`. Commit with Conventional Commits (`skills/conventional-commits/SKILL.md`) and push the branch so the work survives the session. Do not push to `main` and do not merge.
- Do not change `AGENTS.md` (frozen as v1) or any shipped skill under `skills/` in this phase. Propose changes in the ideas file.
- Not available on a fresh clone: the owner's user-level settings and memory, their web-search connector, and `.caliper/` (ignored by git, so the kept trees and run files of earlier evals are absent; the committed tables and replies are present).
