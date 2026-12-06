# Controller reference

`scripts/run.py` works through a plan of coding tasks, starting one coding agent per task in a fresh, non-interactive process. After each agent finishes, the controller runs the task's check command itself and records what happened. It never takes the agent's word, or the agent's exit code, as proof that the work is done. A task passes only when the agent finished cleanly, no protected path changed, and the check passed.

It needs Python 3.11 or later and git, and nothing else. The script reads no other file in this kit, so it runs the same through a symlinked skill directory.

## Plan format

A plan is a TOML file. Each `[[task]]` is one unit of work for one agent.

```toml
name = "export-options"        # names the run directory
repo = "."                     # optional; the directory to work in, relative to the plan file; default is the top of the git work tree
protected = ["tests"]          # optional; paths the agents must not change

[[task]]
id = "T01"
goal = "Add a --since DATE option to jobs/export.py that limits the export to rows updated on or after that date."
scope = "jobs/export.py only. Do not change the CSV column order."   # optional
acceptance = "Rows older than the date are absent from the output; without the option the output is unchanged."
check = "python3 -m unittest tests.test_since"
depends_on = []                # optional; ids of earlier tasks that must pass first
```

Required fields are `name`, and for each task `id`, `goal`, `acceptance` and `check`. Ids must be unique. A task may depend only on tasks that appear before it in the file.

`repo` defaults to the top of the git work tree that holds the plan file, so a plan stored as `plans/export-options.toml` applies to the whole repository with no `repo` line. Set `repo` only to confine a plan to one subdirectory of a larger repository: the agent starts there, the checks run there, and protected paths are resolved from there.

`protected` lists files or directories, relative to `repo`. A directory covers everything under it. Each path must be relative and must stay inside the repository. The plan file itself is always protected when it lies inside the repository. Protected paths are for acceptance tests written before the tasks run: a check that runs a test the task's own agent wrote only shows that the agent agrees with itself.

The check must fail before the work is done. A check that already passes cannot show whether the agent did anything, so the controller refuses to count it (see `check_already_passes` below).

## Commands

```
scripts/run.py validate PLAN
scripts/run.py run PLAN [--harness NAME] [--model ID] [--task ID] [--timeout SECONDS]
                        [--check-timeout SECONDS] [--allow-passing-check]
                        [--permission-mode MODE]
scripts/run.py status PLAN
```

`validate` prints every problem in the plan and exits non-zero if there are any.

`run` validates the plan, prints the plan's run directory, then goes through the tasks in file order. Each task gets one attempt per invocation. A task whose latest result is `passed` is skipped, so running the same plan again resumes where it stopped. A task starts only when every task it depends on has passed. The run stops at the first task that does not pass. It exits 0 only if every task it was asked to run has passed. Running it again after a failure makes the next attempt of that task, starting from whatever the previous attempt left in the working tree.

- `--harness` picks the agent (default `claude`).
- `--model` is passed to the harness. Without it the harness uses its default.
- `--task ID` runs only that task. Its dependencies must already have passed.
- `--timeout` limits each agent run (default 1800 seconds). On expiry the controller kills the agent's whole process group.
- `--check-timeout` limits each check run (default 600 seconds).
- `--allow-passing-check` lets a task run even when its check passes beforehand.
- `--permission-mode` is passed to Claude Code (default `auto`). See "Permission mode" below.

`status` prints the run directory, then one line per task: id, latest status (or `not run`), number of attempts, total tokens over all attempts (`unknown` when the harness does not report them), and the number of files the latest attempt changed.

The controller never commits. Changes stay in the working tree for review.

## What one attempt does

1. Confirms that every protected path exists. If one is missing, the attempt ends as `protected_missing` and no agent is started.
2. Runs the check before the agent starts. If it already exits 0, the attempt ends as `check_already_passes` and no agent is started.
3. Records the working tree as a git tree id. It uses a temporary index, so the repository's own staging area is left alone. Untracked files are included, ignored files are not.
4. Writes the prompt and starts the agent in the repository. The prompt holds the goal, the scope, the acceptance condition, the exact check command with the statement that the controller will run it, the protected paths, and two rules: work only inside this repository, and do not commit. The agent's instructions file and skills are whatever is installed for that harness.
5. Kills the agent's process group, both on timeout and after a normal exit, so nothing the agent left running can change files during the check.
6. Records the working tree again. Every path that differs goes into `changed_files`, and any that fall under a protected path also go into `protected_changed`.
7. Runs the check with `sh -c` in the repository. The check runs whatever the agent did, including after a timeout, an error, or a change to a protected path.

## Statuses

| Status | Meaning |
|---|---|
| `passed` | The agent exited 0 within the timeout and reported no error, no protected path changed, and the check exited 0 |
| `failed` | The agent finished cleanly, but something under a protected path changed, or the check exited non-zero or timed out |
| `agent_error` | The agent exited non-zero, could not be started, or reported an error in its output (see "Adding a harness") |
| `timeout` | The agent ran past `--timeout` and was killed |
| `check_already_passes` | The check passed before the agent started, so it cannot show the task was done. The agent was not started |
| `protected_missing` | A protected path did not exist before the agent started. The agent was not started |

Only `passed` counts as done.

For `agent_error` and `timeout`, `check.exit_code` in the result still shows whether the check passes. The task is still not counted as passed: an agent that crashed or was cut off may have left the work half done in ways the check does not cover.

`check_already_passes` also covers a later attempt whose check now passes, for example after an attempt that timed out once the work was done. A person decides whether that work stands, and a passing check alone does not decide it. To accept it, rerun with `--allow-passing-check`, which starts the agent again, or review the diff by hand.

## Run files

Run files live outside the working tree, so an agent cannot rewrite earlier results and the files never show up as changes:

```
${XDG_STATE_HOME:-$HOME/.local/state}/task-plan/<repo directory name>-<hash>/<plan name>/<task id>/attempt-<n>/
```

`<hash>` is the first 8 hex digits of the SHA-1 of the repository's real path, so two checkouts with the same directory name stay apart. `run` and `status` print the plan's run directory.

| File | Content |
|---|---|
| `prompt.md` | The prompt the agent received |
| `events.jsonl` | The agent's raw stdout |
| `stderr.txt` | The agent's stderr |
| `reply.md` | The agent's final message, when the adapter can extract it |
| `precheck.log` | Output of the check run before the agent started |
| `check.log` | Output of the check run after the agent finished |
| `result.json` | The recorded outcome |

`result.json`:

```json
{"task_id": "T01", "attempt": 1, "harness": "claude", "model": "claude-sonnet-5-5", "status": "passed",
 "agent_exit": 0, "agent_reported_error": null, "timed_out": false, "duration_s": 15.2,
 "base_tree": "<tree id>", "end_tree": "<tree id>", "changed_files": ["jobs/export.py"],
 "protected_changed": [], "precheck_exit": 1,
 "check": {"command": "python3 -m unittest tests.test_since", "exit_code": 0, "timed_out": false, "log": "check.log"},
 "usage": {"input_tokens": 6, "output_tokens": 1930, "cache_read_tokens": 69618, "cache_creation_tokens": 19764, "total_tokens": 91318}}
```

- `duration_s` is the agent's wall-clock time.
- `usage` is `null` when the adapter cannot read token counts.
- Paths in `changed_files` and `protected_changed` are relative to the root of the git work tree.
- An attempt that stopped before the agent started has `null` tree fields, `check` and `usage`. A `protected_missing` result also lists the missing paths under `protected_missing`.

Every untracked file the repository does not ignore counts as a change, including build output such as `__pycache__/`. Under a protected directory, such output also counts as a protected change and fails the task. Ignore build output in the repository's `.gitignore`.

To start a task over, delete its directory in the run directory.

## Permission mode

The prompt asks the agent to stay in the repository and not to commit, but an instruction in a prompt is not a limit. Limits on what the agent may do belong in the harness's permission settings. The controller never passes a mode that skips them (`bypassPermissions`, `--dangerously-skip-permissions`).

The default for `claude` is `--permission-mode auto`. In auto mode Claude Code decides for each tool call whether it is allowed, without asking anyone, and applies the allow and deny rules in the user's and project's settings files. It does not work from a fixed list: what it allows can depend on the call. In headless runs on this kit's tasks it allowed file edits and test commands and denied nothing.

For a fixed set of allowed actions, pass a stricter mode and put the allowlist in the project's `.claude/settings.json` (`permissions.allow` and `permissions.deny`). For example, `--permission-mode acceptEdits` accepts file edits and runs only the commands the settings allow. In a headless trial with no allowlist, it edited the file but was denied `python3 -m unittest`, and the process still exited 0. Denials show up in `events.jsonl` as `permission_denials` in the final `result` event. The controller runs the check either way, so a denied test command only means the agent could not check its own work.

## Adding a harness

| Name | Command | Token usage | Reported errors |
|---|---|---|---|
| `claude` | `claude -p <prompt> --output-format stream-json --verbose --permission-mode <mode> [--model ID]` | From the final `result` event | `is_error` true or `subtype` other than `success` in the final `result` event, or no `result` event at all |
| `fake` | The executable named by `ORCHESTRATE_FAKE_AGENT`, given the prompt file path as its only argument. Used by the tests | None | None |

To add a harness, add an entry to `ADAPTERS` in `scripts/run.py` with two functions:

- `command(prompt, prompt_path, opts)` returns the command line as a list. `opts` carries `model`, `permission_mode`, and the other `run` options.
- `parse(stdout)` takes the agent's captured stdout and returns `Parsed(reply, usage, error)`. Return `None` for `reply` or `usage` when it cannot be read, not zeros, so missing data is never mistaken for a cheap or silent run. Set `error` whenever the stream reports a failure, or does not show the run finishing. A set `error` makes the attempt `agent_error` even when the process exited 0.

Both checks on `claude` are needed. An unknown model ends with `subtype` `success` and `is_error` true. A budget stop ends with `is_error` true and `subtype` `error_max_budget_usd`.

Run one real task through a new adapter end to end before relying on it. Exit codes are not enough. On a provider error, `pi -p --mode json` was seen to exit 0 after reporting the failure only inside its event stream. A pi adapter would need to read that error into `Parsed.error`.

## Tests

From the kit's repository root:

```
python3 -m unittest discover -s evals/skills/task-plan/tests
```

The tests use the `fake` harness, temporary git repositories, and a temporary `XDG_STATE_HOME`.
