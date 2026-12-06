# Orchestration ideas: running record

The record for the ideation phase described in `docs/orchestration-handoff.md`: what the environment can run, each idea, each probe with its numbers, and each decision with its reason.

## Part 1: what a Claude Code cloud session can run (2026-12-06)

Environment: a Claude Code cloud container on Linux, as root, on a fresh clone. Python 3.13.18 is the default `python3`; 3.11 and 3.12 are also installed. Claude Code 2.1.337 is at `/opt/node22/bin/claude`. Every row below was run in that session.

| Item | Result | Detail |
|---|---|---|
| Python 3.11 or later | Works | `python3` is 3.13.18 |
| `python3 -m unittest discover -s evals/skills/task-plan/tests` | 8 of 9 pass, 1 fails every time (4 of 4 runs, on 3.13 and 3.11) | See "The failing test" below. The controller is not at fault |
| `./install.sh claude --all-skills` | Works, exit 0 | Linked `~/.claude/CLAUDE.md` and 11 skills |
| Skills available in the same session | Yes | `conventional-commits` loaded through the skill tool straight after the install, with no restart, and all 11 then appeared in the session's skill list |
| `claude` command present | Yes | 2.1.337 |
| Nested headless run (`claude -p "say ok" --permission-mode auto < /dev/null`) | Works | Replied `ok` in 3 s, no permission denials. Served by `claude-fable-5-2` by default |
| Nested run on another model | Works | `--model claude-sonnet-5-5`, `claude-haiku-5-5` and `claude-opus-5-5` each replied and were served by the model asked for |
| Controller, `fake` harness, one task | Works | `passed`, exit 0, 1 file changed |
| Controller, `claude` harness, one task | Works | `passed` in 9.1 s, 88,565 tokens, 3 turns, no permission denials, protected `tests/` untouched |
| `evals/skills/task-plan/eval/runner.py` | Fails, as expected | Two separate causes, below |

### The failing test

`test_timeout_kills_the_process_group_and_still_runs_the_check` fails with:

```
AssertionError: ProcessLookupError not raised : pid 473 survived
```

The process was killed. What the test sees is its zombie. The agent script starts `sleep 60 &`, and when the controller kills the process group that background process is orphaned and handed to process 1. Process 1 in this container (`process_api`) collects dead children after a delay: a direct measurement showed the killed process in state `Z` with parent 1 at 0.5 s and gone at 2.5 s. `os.kill(pid, 0)` succeeds on a zombie, so the test's check for "gone" reports a survivor. A zombie runs no code and cannot change files, so the controller's guarantee holds here. The fix belongs in the test: treat a process in state `Z` as dead, or poll for a few seconds. Not changed in this phase.

### What a version of `runner.py` for this environment would need

The runner fails here at two points:

```
FileNotFoundError: [Errno 2] No such file or directory: '/home/user/agent-kit/.caliper/specs/task-plan.v1.eval.yaml'
FileNotFoundError: [Errno 2] No such file or directory: 'security'
```

1. The task spec is under `.caliper/`, which git ignores, so a fresh clone does not have it. `eval/build.py` generates it, but imports from `evals/substrate` and was not run here. A portable runner reads a committed spec, or generates it as its first step.
2. The login step calls the macOS `security` tool. Here it is not needed at all: a nested `claude` started with a fresh `HOME` and an environment of only `HOME`, `PATH` and `LANG` still authenticated and answered (the session's network proxy supplies the login, an inference from that result). So the Keychain step becomes "skip when no Keychain exists", and no credentials file is written.
3. Smaller points: the Homebrew path prefixes are harmless but unused; the phrase "outside /Users/raymond" becomes "outside the real home and the clone", which a temporary directory already satisfies; PyYAML 6.0.3 is installed.

Isolation is weaker here than on the owner's machine, and a runner cannot fully fix that. With a fresh `HOME`, a stripped environment and the runner's own switches (`--strict-mcp-config`, an empty MCP config, and the no-sync settings), a nested run still loaded 19 skills and 6 plugins that the environment supplies, and a one-word reply cost 18,242 input tokens. Without those steps the same prompt cost 28,819 (default home, after the install) and 25,334 (fresh home, full environment). So token counts from this environment carry a fixed overhead per session of roughly 18K to 29K and are not comparable with the counts in `evals/skills/task-plan/results.md`. Comparisons between arms run here remain valid, because both arms carry the same overhead. A stripped environment also changes the default model from `claude-fable-5-2` to `claude-sonnet-5-5`, so a runner must always pass `--model`.

### Other observations

- A check that imports Python code leaves `__pycache__` in the work tree, and the controller lists it in `changed_files` when the repository has no `.gitignore` for it (seen in the throwaway repository: `__pycache__/slug.cpython-313.pyc`).
- `skills/conventional-commits/scripts/lint-commit.sh` rejects two `Token: value` footers on adjacent lines (`Reviewed-by: A` then `Signed-off-by: B` gives "footer line needs a blank line before it"), although the skill and the specification allow one footer per line in a single block. The rule at lines 130 to 134 fires when the previous line is a footer, where it should fire when the previous line is not one. Proposed fix: negate that second condition. Not changed in this phase; commits here put a blank line between two footers so the check passes.
- The hand-off names the branch `orchestration-ideation`. This cloud session may push only to `claude/focused-hypatia-08tx1r`, so the record is on that branch.
- Not checked: the `pi` harness (no `pi` command here), caliper (not installed), and whether a nested run can itself start sub-agents.

## Part 2: ideas

### The owner's account (2026-12-06)

- Work that outgrew one session: has not happened in a way that mattered.
- Trust: frontier models rarely make simple mistakes. The recurring cost is a plan that sounds confident and needs the owner to change one or two key mechanisms.
- Steps to watch: no incident reported. The owner is willing to change their process, wants a "ruthlessly efficient and effective" base for all building and ideation, and prefers material that asks them to level up over material adjusted down.
- Cost: on a subscription plan with usage limits, so fewer tokens per piece of work means more work. The owner proposed "quality work done" as the thing to optimize.

### The objective: cost per accepted result

"Quality work done" under a fixed budget is the budget divided by the cost of one accepted result, where accepted means it passed a check that does not depend on the agent's report, or the owner took it without rework. If attempts are independent, the expected cost of one accepted result is the cost of one attempt divided by the acceptance rate. Invented numbers to show the shape: 60K tokens at 50% acceptance is 120K per accepted result, 100K at 90% is 111K, 300K at 97% is 309K. Both the cheapest and the most thorough setting lose to the middle one. This is the measure the README already uses ("tokens per passed attempt").

Two budgets exist: tokens and the owner's attention. Fewer tokens raise output only while the plan's usage limit is what stops the work. The plan steering reported above is a cost in attention, not in tokens.

### Candidates against that account

| Candidate | Problem it addresses | Reported by the owner? | Verdict |
|---|---|---|---|
| Hand-off file and a fresh session for long work | Work that outgrows a session | No | Set aside: no problem to measure against |
| Checks run by something other than the working agent | False "done" | No, simple mistakes are rare | Set aside. `task-plan` covers it when wanted |
| A second agent reviews the change | Defects in the change | No | Set aside |
| Independent tasks in parallel | Wall time | No, and it spends more tokens | Set aside |
| Limits in permission settings | Unattended runs doing harm | No incident reported | Already the kit's position; it is configuration and needs no experiment |
| A stronger model plans, a cheaper one executes | Token cost | Yes, as a general concern | Second in line. The earlier run puts planning overhead at 230K tokens on a job a direct session did for 130K, so the saving on execution has to be large |
| Help with plan steering (below) | Plans that need one or two mechanisms changed | Yes, the one concrete pain | First in line |
| Doing nothing more | | | The current recommendation for anything with more than one agent |

### Recommendation (awaiting the owner's choice)

Build no multi-agent orchestration now: none of the candidates that need a second agent answers a problem the owner has. Run one probe on plan steering, built from one or two real cases the owner supplies.

The probe depends on a distinction the account does not yet settle. A mechanism the owner changes is either (a) a choice the material already argued against, which a careful reader could have caught, or (b) a choice that is only wrong given something the owner knows and the agent was not told. A second agent can catch (a) and cannot catch (b). For (b) the remedy is to surface the load-bearing choices before the plan is elaborated, so that steering costs one line and not a reread and a rewritten plan.

Probe sketch, three arms on the same model and the same request:

1. One direct session writes the plan (baseline).
2. One session first states the two or three load-bearing mechanism choices, each with the alternative it rejected and what would reverse the choice, then stops for a reply.
3. Arm 1 followed by a fresh session that sees the request, the repository and the plan, and names the mechanisms it would change.

Score: whether the mechanism the owner changed in the real case is named as a choice (arm 2) or as a problem (arm 3), judged against a key written before any run, and all tokens of all sessions. Visible at this size: 0 of 2 against 2 of 2, and a token difference of about 30%. Not visible: a modest improvement, or whether the result holds beyond the cases used. `AGENTS.md` already asks for assumptions to be stated (ledger rule 15); no probe result for that rule was found in the ledger, so the baseline may already do part of arm 2.

Open questions for the owner: one or two real cases (the request, the mechanism proposed, what it was changed to and why), and whether the plan's usage limit is reached in normal use.
