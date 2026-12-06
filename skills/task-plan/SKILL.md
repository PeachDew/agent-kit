---
name: task-plan
description: Turns a piece of work into a plan file of small tasks, each with a check that fails before the work and passes after, and runs it with a controller that starts a fresh agent for each task and runs the checks itself. Load when the user asks for a plan that can be run task by task, asks to break work into tasks for agents, or asks to validate, run, resume, or report on a plan file. Not for a change that fits in one session.
---

# Task plans

A plan is a file that lists tasks. A controller runs them one at a time: for each task it starts a new agent process with only that task's text, then runs the task's check itself. A task counts as done when its check passes, not when the agent says so.

The controller is `scripts/run.py` in this skill's directory (Python 3.11 or later, nothing to install). Details of statuses, run files, and harness adapters are in [reference/controller.md](reference/controller.md).

## When a plan is worth it

Use a plan when the work has several parts that depend on each other, or when it should keep going without someone watching each step. For one change, do the change: a plan adds a writing step and one agent start per task, and evidence so far shows it lowers cost on long work, not that it makes results more correct.

## The plan file

Save it in the repository it applies to, as `plans/<name>.toml`.

```toml
name = "export-options"
protected = ["tests/acceptance"]

[[task]]
id = "T01"
goal = "Add a --since DATE option to jobs/export.py that limits the export to rows updated on or after that date."
scope = "jobs/export.py only. Keep the CSV column order and the default output unchanged."
acceptance = "Rows older than the date are absent; without the option the output is byte-identical to before."
check = "python3 -m unittest tests.acceptance.test_since"

[[task]]
id = "T02"
goal = "Add a --limit N option that caps the number of rows written."
scope = "jobs/export.py only. --limit applies after --since."
acceptance = "At most N rows are written, in the existing order."
check = "python3 -m unittest tests.acceptance.test_limit"
depends_on = ["T01"]
```

## Writing the tasks

Each task's agent starts cold. It sees its own goal, scope, acceptance and check, and nothing else from this conversation or from the other tasks. Write every task to be read that way.

- **One outcome per task.** Size a task by a result that can be checked on its own, not by a number of lines or files. Splitting finer than that loses the thread between tasks.
- **Goal:** the behaviour that will exist afterwards, stated so that someone could observe it.
- **Scope:** which files or parts the task may touch, and what it must leave alone. Repeat here any rule every task must keep (a file format, an interface other code depends on), because a later task's agent never saw the earlier ones.
- **Acceptance:** the condition that makes the goal true, in words.
- **Check:** one shell command that exits 0 only when the acceptance condition holds. It must fail now, before the work. The controller refuses to run a task whose check already passes, since such a check cannot show the task was done.
- **Dependencies:** list in `depends_on` every earlier task whose result this one builds on. Tasks run in file order.

## Write the acceptance tests first

A check that runs a test the task's own agent wrote only shows that the agent agrees with itself. So write the acceptance test for each task yourself, while writing the plan:

1. Put them where the checks point, for example `tests/acceptance/`.
2. List that path under `protected`. The controller fails a task whose agent changes anything under a protected path, even if the check then passes.
3. Run each check once and confirm that it fails for the reason the task will fix, not for a typo or an import error in the test.

Two things make a protected path misfire. Files that a test run creates under it, such as `__pycache__/` or a coverage file, count as changes and fail the task, so make sure the repository's `.gitignore` covers them before running. And a path that git ignores cannot be protected at all, because the controller only sees what git tracks or would track.

Where a behaviour cannot be tested automatically, say so in the plan's acceptance text and give the nearest command that can fail. Do not write a check that always passes.

## Before running

1. Validate: `python3 <this skill's directory>/scripts/run.py validate plans/<name>.toml`.
2. Show the user the plan and the acceptance tests, and wait for their go-ahead. Running a plan starts agents that edit the repository, so it is the user's call.

## Running and reading the result

```bash
python3 <this skill's directory>/scripts/run.py run plans/<name>.toml      # runs what has not passed yet
python3 <this skill's directory>/scripts/run.py status plans/<name>.toml   # one line per task
```

The controller stops at the first task that does not pass. Running it again resumes there and skips the tasks that have passed. It never commits: the changes stay in the working tree for the user to review.

When reporting on a run, give each task's status as the controller recorded it. For a task that did not pass, read its `check.log` and the agent's reply in the run directory, and say what failed. Do not rerun a failed task without a change to the task, the tests, or the code: the same input is likely to fail the same way.

A pass means the check passed and the protected files are untouched. It does not mean the change is good. The user still reviews the diff.
