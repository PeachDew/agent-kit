# agent-kit

One always-on instructions file (`AGENTS.md`) and a set of skills, written to work in any coding agent with any model provider. A part stays only if a run showed it changes what the agent does, or the owner wants it as a preference.

This page says what is in the kit, why each part is there, and how to keep it good. How it was built is in `docs/history.md`.

## Install

```bash
./install.sh                  # Claude Code, the core skills
./install.sh all --all-skills # Claude Code and pi, every skill
./install.sh all --dry-run    # show what would happen
```

Everything is placed as a link into this checkout, so an edit here is live at once. The installer never deletes or overwrites: an existing destination is skipped and reported, and `--force` moves it aside first.

| Harness | Instructions file | Skills |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` (it has no user-level `AGENTS.md`) | `~/.claude/skills/<name>` |
| pi | `~/.pi/agent/AGENTS.md` | `~/.pi/agent/skills/<name>` |

### Cloud sessions

A Claude Code cloud session (claude.ai/code) does not read `~/.claude`, so the kit installed on a local machine is absent there. A repository that should work with the kit in the cloud carries a `SessionStart` hook that installs it at the start of each session:

1. Copy `cloud/session-start.sh` to `<repo>/.claude/hooks/session-start.sh`.
2. Register it in `<repo>/.claude/settings.json`:

   ```json
   {
     "hooks": {
       "SessionStart": [
         {
           "matcher": "startup|resume|clear|compact",
           "hooks": [
             { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-start.sh" }
           ]
         }
       ]
     }
   }
   ```

The hook does nothing on a local machine. In the cloud it uses a checkout of the kit beside the repository or in `$HOME`, or clones this repository, runs `./install.sh claude --all-skills`, and prints `AGENTS.md`, which the session adds to the agent's context.

Two limits, from the Claude Code documentation on cloud environments (read 2026-12-11):

- A session started with several repositories loads hooks from none of them. Start the session with the one repository; the hook fetches the kit.
- Plain output from a hook is capped at 10,000 characters. `AGENTS.md` and the hook's own lines come to about 4,800.

The hook was tested on a local machine with the cloud variable set (clone, existing checkout, failed clone). It has not yet run in a cloud session.

## What is in it

### `AGENTS.md`

The rules the agent follows on every task. It names no tool, skill, or path, so it works before anything else is installed.

| Section | What it asks for |
|---|---|
| Finish with evidence | Say something works only after checking it in this session, report failures with their real output, and work from the files as they are now |
| Do what was asked, no more | The smallest change, few tests, never get around a failing check, and confirm before anything hard to undo |
| Know what you know | Say how sure you are, give one recommendation, follow the owner on preferences and reality on facts, and disagree when there are grounds |
| Planning | Do not build while the owner is still weighing ideas, state the assumptions a plan rests on, and write down what must outlast the conversation |
| Handing work to another agent | Hand off mechanical work that has a check, to a worker strong enough to get it right the first time and no stronger, and verify what comes back |
| Explaining | Explain so the owner could explain it to someone else: the problem before the concept, how it works, a worked example where one fits |
| Writing to the user | Precise wording and standard terms instead of simplifying, the form the content calls for, no filler |
| Writing for other readers | Comments, commits, and docs make sense to someone who never saw the conversation |

Most lines state a standard that current models already meet without being told. They stay because the standard is the owner's, and models change. Three lines showed a clear effect when tested: writing decisions to a file, writing few tests, and the list of filler words to leave out. The reason and the test for every line are in `docs/substrate-ledger.md`. The file is at version 2 (git tag `agents-v2`): version 1 plus the section on handing work to another agent, which the owner added as a preference and which is not yet tested. A line changes only on a test result or an owner decision, recorded in the ledger.

### Skills

A skill is loaded by the agent only when its description matches the task. The core set is installed by default. The optional set (`--all-skills`) serves personal routines or a narrower need.

| Skill | Set | Loads when | How it earned its place |
|---|---|---|---|
| `conventional-commits` | core | Committing, or titling a pull request | Without it the agent got the commit format wrong most of the time. With it, never |
| `test-vetting` | core | Writing or reviewing Python tests | Tests written with it caught more deliberately planted bugs, mostly because it has the agent test right at the edge of each rule |
| `codebase-design` | core | Designing or reviewing an interface | Asked to propose an interface, the agent with it compares two designs before choosing. Without it, it never did. It often stays out of plain "implement this" requests |
| `grilling` | core | "Grill me" | Without it you get a wall of about twenty questions. With it, one question at a time, each with a recommended answer, after the agent has looked up what it can |
| `upgrade-mode` | core | "Upgrade mode on" | Without it, asking to be taught still got the problem solved for you. With it the agent leaves the code alone and guides you to the fix |
| `obsidian-vault` | optional | Working in the Obsidian vault | Asked to clear out old notes, the agent without it deleted them outright. With it, it names them and asks first |
| `flashcard` | optional | Asking for a flashcard | Without it the agent makes a card out of anything and never checks for duplicates. With it, it first judges whether the material deserves a card, and saves only what you approve |
| `aiml-salience-scan` | optional | Pulling discussion points from ML material | Without it you get a ranked summary. With it, points in the material's own order, plus what was left out and why |
| `ml-relevancy-check` | optional | Checking a note for staleness | Without it the agent judges from memory and changes nothing. With it, it searches, and marks only the outdated claims with a dated note |
| `context7-docs` | optional | Asking to look up documentation | The agent looks documentation up on the web unaided. This routes the lookup through one service and pins the library version. Kept for that, not because answers got more correct |
| `task-plan` | optional | Asking for a plan agents can run task by task | It did not earn a place on results: the same outcome as one session at four to five times the cost. Kept for work to be run unattended, with checks the working agent cannot grade itself |
| `refine-loop` | optional | Setting up a loop to run for several rounds or while you are away, or refining writing in rounds | Asked for a loop to leave running, the agent without it usually wrote tests that could catch a broken version, then built at once. With it, it always proves the tests first, writes down the loop's limits, and waits for approval before building. Asked to refine writing in a loop, it makes one pass and checks the facts instead of rewriting against its own opinion. It stays out of an ordinary "loop until the tests pass". Kept for the approval step, not because the code came out better |

The numbers and the decision behind each row are in `evals/skills/<name>/results.md`.

## Upkeep

The kit improves from what goes wrong in real use, and it is rechecked when the model or the harness changes. Four steps. The owner's side of the work, how to word a request, is in `docs/steering.md`.

**1. Write a failure down when it happens.**

```bash
snag "steer: plan cached prices in Redis, moved it to SQLite because Redis is going away (mine)"
```

`snag` appends one dated line to `failures.md` from any directory. With no text it opens `failures.md` in an editor, as a reminder of what to write. To install it on a machine, copy the function from the top of `failures.md` into the shell profile, open a new shell, and check with `type snag`. Away from a terminal, edit `failures.md` directly. The tags are explained in that file.

**2. Read the inbox when it has a handful of entries.** Give an agent this:

```text
Read failures.md. Group the entries and tell me which ones repeat or cost real
time. For each of those, propose either a probe (a task and a pass condition,
in the form used in evals/substrate/probes.md) or say why none is warranted.
Change nothing.
```

**3. Change the kit only through a test.** A rule or a skill goes in when a task fails without it and passes with it, or when the owner wants it as a preference. The result goes in the ledger (rules) or the skill's `results.md`. The method is in `docs/history.md`.

**4. Recheck when a model or a harness changes.** A rule that only corrected a habit of older models should come out once the model no longer has the habit, and a skill the bare agent no longer needs should go. Give an agent this, with the two blanks filled in:

```text
A model or harness I use has changed: <what changed>. Rerun this kit's checks
and tell me what should change. Do not edit AGENTS.md or anything under skills/.

1. Read README.md (Upkeep), docs/substrate-ledger.md ("How rules enter and
   leave" and the table of rules), evals/substrate/probes.md, and the
   results.md of each skill named at the end.
2. Before running anything, tell me which probes and skill evals you can run
   here as recorded, which need their tooling repaired for this harness, and
   roughly what the run will cost. Wait for my go-ahead.
3. Conditions for every run: a fresh session per attempt with none of my user
   settings; three attempts per arm; one arm without the rule or skill and one
   with it; the recorded prompt and pass condition, unchanged; no flag or mode
   that skips permission prompts. Try each check on a hand-made pass and a
   hand-made fail before trusting it.
4. Report one table: probe or skill, passed without, passed with, and the last
   recorded result. Then say, with reasons: which rules now pass without being
   stated, which skills the bare agent no longer needs, and which skills no
   longer load or work.
5. Fill in the Reviewed column of the ledger and add a dated section to each
   results.md you reran. Propose every other change and wait for my decision.

6. Compare services/core.txt with AGENTS.md and list any rule the two word
   differently.
7. Read docs/steering.md and say which of its patterns the results on the
   new model no longer support.

Skills to recheck: the core set, plus <optional skills I still use>.
If something cannot be run, say so and why. A check that could not run is not
a pass.
```

This step has not been run yet. The earlier evals were built on a tool (caliper) that starts agents with permission prompts skipped, which this kit no longer does. `evals/skills/task-plan/eval/runner.py` is the one runner that keeps them on, and the place to start from. Step 2 of the prompt exists so that the agent finds out what still runs before spending anything.

## Where things are

| Path | What it is |
|---|---|
| `AGENTS.md` | The always-on rules |
| `skills/<name>/` | One skill per directory, only what ships |
| `install.sh` | The installer |
| `failures.md` | The inbox of things that went wrong in use |
| `services/` | The owner's custom instructions for chat and research services (Claude on the web, Perplexity): a shared core and one layer per service |
| `docs/substrate-ledger.md` | Why each rule exists, how it is checked, and what each test found |
| `evals/skills/<name>/` | How each skill was measured: `results.md` with the decision, and the tasks and checks behind it |
| `evals/substrate/probes.md` | The tests for `AGENTS.md`: task, rule tested, pass condition |
| `docs/steering.md` | For the owner: how to word a request to a coding agent, each pattern with its evidence |
| `docs/history.md` | How the kit was built, the method for testing a skill, and what was learned about orchestration |
| `docs/substrate-triage.md` | How the earlier `CLAUDE.md` was reduced to `AGENTS.md` |
| `docs/orchestration-ideas.md` | The record of the orchestration work, closed on 2026-12-06, with its outcome at the end |
| `docs/research/` | Research notes supplied by the owner, kept as received |
