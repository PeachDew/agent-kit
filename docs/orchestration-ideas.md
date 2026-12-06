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

Not started. The first step is the owner's account of where one session has fallen short.
