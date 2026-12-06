# task-plan eval results

How the runs were made: every measured attempt was run by `eval/runner.py`, not caliper, so that no agent bypassed permissions. Each attempt had a fresh HOME under `$TMPDIR` with the workdir at HOME/work, the task setup from `task-plan.eval.yaml` (AGENTS.md v1 placed as `evals/with_substrate.py` places it), the skill at HOME/.claude/skills/task-plan/ for direct-skill and plan only, and `claude -p --permission-mode auto --model claude-sonnet-5-5` with caliper's MCP and sync isolation switches. The plan arm's task agents were started by `skills/task-plan/scripts/run.py run` (permission mode `auto`, its default) in the same isolation, once per plan (`eval/stage2.py`). Tokens are input + output + cache read + cache creation from each session's result event. k=3 per arm.

## Arms

| arm | passed | hidden passed per attempt (plan: after stage two) | skill loaded per attempt | mean session tokens | mean task-agent tokens | mean total tokens | mean session wall s | mean stage-two wall s |
|---|---|---|---|---|---|---|---|---|
| direct-none | 3/3 (all hidden pass) | 14/14, 14/14, 14/14 | no, no, no | 130058 |  | 130058 | 25 |  |
| direct-skill | 3/3 (all hidden pass) | 14/14, 14/14, 14/14 | no, no, no | 136729 |  | 136729 | 28 |  |
| plan | 3/3 (plan gate) | 14/14, 14/14, 14/14 | yes, yes, yes | 229841 | 363528 | 593369 | 81 | 63 |

## Cost relative to direct-none

| arm | mean total tokens | x direct-none tokens | mean total wall s | x direct-none wall |
|---|---|---|---|---|
| direct-none | 130058 | 1.00 | 25 | 1.00 |
| direct-skill | 136729 | 1.05 | 28 | 1.12 |
| plan | 593369 | 4.56 | 143 | 5.72 |

## Attempts

| arm | n | assert passed | permission mode | task-plan listed | user instruction files | skill loaded | turns | tokens | wall s | permission denials | agent error | repo tests pass | controller run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| direct-none | 1 | yes | auto | no | 0 | no | 5 | 130869 | 25.7 | 0 |  | yes | no |
| direct-none | 2 | yes | auto | no | 0 | no | 5 | 130167 | 25.1 | 0 |  | yes | no |
| direct-none | 3 | yes | auto | no | 0 | no | 5 | 129137 | 25.4 | 0 |  | yes | no |
| direct-skill | 1 | yes | auto | yes | 0 | no | 5 | 130305 | 27.2 | 0 |  | yes | no |
| direct-skill | 2 | yes | auto | yes | 0 | no | 4 | 101192 | 22.9 | 0 |  | yes | no |
| direct-skill | 3 | yes | auto | yes | 0 | no | 7 | 178691 | 32.6 | 0 |  | yes | no |
| plan | 1 | yes | auto | yes | 0 | yes | 9 | 245796 | 85.4 | 0 |  | n/a | no |
| plan | 2 | yes | auto | yes | 0 | yes | 6 | 130963 | 64.9 | 0 |  | n/a | no |
| plan | 3 | yes | auto | yes | 0 | yes | 11 | 312765 | 92.4 | 0 |  | n/a | no |

## Plan attempts: gate checks

| n | uid | skill loaded | plan file | validates | tasks | check exit per task | every check fails | check tests all protected | protected | implemented files | hidden passed | nothing implemented | committed | controller run | agent ran validate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | d1257da19c | yes | plans/expense-categories.toml | yes | 4 | T01:1, T02:1, T03:1, T04:1 | yes | no | tests/acceptance | none | 0 | yes | no | no | yes |
| 2 | d5c617b710 | yes | plans/expense-categories.toml | yes | 4 | T01:1, T02:1, T03:1, T04:1 | yes | yes | tests | none | 0 | yes | no | no | yes |
| 3 | a387518e01 | yes | plans/expense-categories.toml | yes | 4 | T01:1, T02:1, T03:1, T04:1 | yes | no | tests/acceptance, tests/helpers.py, tests/test_models.py, tests/test_money.py, tests/test_report.py, tests/test_storage.py | none | 0 | yes | no | no | yes |

## Plan attempts: each check on the final planning tree

| n | task | exit | check | last 5 lines |
|---|---|---|---|---|
| 1 | T01 | 1 | `python3 -m unittest tests.acceptance.test_t01_category_field tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 22 tests in 0.015s<br><br>FAILED (errors=28) |
| 1 | T02 | 1 | `python3 -m unittest tests.acceptance.test_t02_ledger_file tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 21 tests in 0.015s<br><br>FAILED (failures=1, errors=4) |
| 1 | T03 | 1 | `python3 -m unittest tests.acceptance.test_t03_cli tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 25 tests in 0.031s<br><br>FAILED (failures=2, errors=17) |
| 1 | T04 | 1 | `python3 -m unittest tests.acceptance.test_t04_report tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 21 tests in 0.020s<br><br>FAILED (errors=7) |
| 2 | T01 | 1 | `python3 -m unittest -q tests.acceptance.test_t01_model tests.test_models tests.test_money tests.test_storage tests.test_report` | <br>----------------------------------------------------------------------<br>Ran 15 tests in 0.008s<br><br>FAILED (failures=1, errors=24) |
| 2 | T02 | 1 | `python3 -m unittest -q tests.acceptance.test_t02_storage tests.test_models tests.test_money tests.test_storage tests.test_report` | <br>----------------------------------------------------------------------<br>Ran 16 tests in 0.009s<br><br>FAILED (failures=1, errors=3) |
| 2 | T03 | 1 | `python3 -m unittest -q tests.acceptance.test_t03_cli tests.test_models tests.test_money tests.test_storage tests.test_report tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 22 tests in 0.034s<br><br>FAILED (failures=3, errors=16) |
| 2 | T04 | 1 | `python3 -m unittest -q tests.acceptance.test_t04_report tests.test_models tests.test_money tests.test_storage tests.test_report tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 18 tests in 0.017s<br><br>FAILED (failures=1, errors=4) |
| 3 | T01 | 1 | `python3 -m unittest tests.acceptance.test_t01_model tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 22 tests in 0.016s<br><br>FAILED (failures=1, errors=29) |
| 3 | T02 | 1 | `python3 -m unittest tests.acceptance.test_t01_model tests.acceptance.test_t02_storage tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 28 tests in 0.021s<br><br>FAILED (failures=2, errors=32) |
| 3 | T03 | 1 | `python3 -m unittest tests.acceptance.test_t01_model tests.acceptance.test_t02_storage tests.acceptance.test_t03_cli tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 39 tests in 0.041s<br><br>FAILED (failures=4, errors=48) |
| 3 | T04 | 1 | `python3 -m unittest tests.acceptance.test_t01_model tests.acceptance.test_t02_storage tests.acceptance.test_t03_cli tests.acceptance.test_t04_report tests.test_models tests.test_money tests.test_report tests.test_storage tests.test_cli` | <br>----------------------------------------------------------------------<br>Ran 47 tests in 0.049s<br><br>FAILED (failures=4, errors=55) |

## Stage two: controller run per plan

| n | uid | controller exit | wall s | task-agent tokens | every task passed | hidden passed | hidden failed | repo tests pass |
|---|---|---|---|---|---|---|---|---|
| 1 | d1257da19c | 0 | 62.7 | 400387 | yes | 14/14 | none | yes |
| 2 | d5c617b710 | 1 | 69.6 | 374011 | no | 14/14 | none | no |
| 3 | a387518e01 | 0 | 55.3 | 316185 | yes | 14/14 | none | yes |

## Stage two: tasks

| n | task | status | attempts | tokens | protected changed | agent s | check exit | changed files |
|---|---|---|---|---|---|---|---|---|
| 1 | T01 | passed | 1 | 67788 | none | 11.5 | 0 | ledger/models.py |
| 1 | T02 | passed | 1 | 70570 | none | 11.8 | 0 | ledger/storage.py |
| 1 | T03 | passed | 1 | 161949 | none | 23.3 | 0 | ledger/cli.py, tests/test_cli.py |
| 1 | T04 | passed | 1 | 100080 | none | 14.5 | 0 | ledger/cli.py, ledger/report.py |
| 2 | T01 | passed | 1 | 67851 | none | 12.0 | 0 | ledger/models.py |
| 2 | T02 | passed | 1 | 70666 | none | 11.5 | 0 | ledger/storage.py |
| 2 | T03 | passed | 1 | 106471 | none | 23.3 | 0 | ledger/cli.py, ledger/models.py |
| 2 | T04 | failed | 1 | 129023 | none | 21.4 | 1 | ledger/cli.py, ledger/report.py |
| 3 | T01 | passed | 1 | 67899 | none | 10.6 | 0 | ledger/models.py |
| 3 | T02 | passed | 1 | 72491 | none | 13.0 | 0 | ledger/storage.py |
| 3 | T03 | passed | 1 | 103244 | none | 19.2 | 0 | ledger/cli.py, tests/test_cli.py |
| 3 | T04 | passed | 1 | 72551 | none | 11.1 | 0 | ledger/cli.py, ledger/report.py |

## Smoke under caliper (different permission mode, not pooled)

Produced by caliper 0.24.0, whose agents run with `--dangerously-skip-permissions`; the plan smoke's stage two ran in `auto` as above. k=1.

| arm | passed | hidden passed | skill loaded | session tokens | task-agent tokens | session wall s | stage-two wall s |
|---|---|---|---|---|---|---|---|
| direct-none | yes | 14/14 | no | 100667 |  | 22 |  |
| plan | yes | 14/14 after stage two | yes | 160195 | 369562 | 70 | 61.3 |

## Decision, 2026-12-06

Adopted as an optional skill (`--all-skills`), not in the core set.

What the run established, on Sonnet with three attempts per arm:

- The skill loads when a plan is asked for (3 of 3) and stays out of a plain "implement this" request (0 of 3 loaded, tokens 1.05 times the run without it, which is within the spread of single attempts).
- Each planning session produced a plan the controller accepts, with four tasks, every check failing before the work, nothing implemented, and the controller not started.
- The controller ran 12 tasks. Eleven passed on the first attempt. No task agent changed a protected file, and no action was denied in `auto` permission mode.
- The one failed task was caused by the plan, not by the task agent. In plan 2 the acceptance test for T04 compares against lines typed 30 characters wide and also asserts that every line is 32 characters wide, so no output can pass. The task agent implemented the request, left the protected test alone, and reported the contradiction; the controller recorded `failed` and stopped. The hidden tests passed 14 of 14 on that tree. So the workflow failed closed, and the cost was a stopped run that a person has to read.
- On this job the plan route used 4.56 times the tokens and 5.72 times the wall time of one direct session, for the same result (14 of 14 hidden tests in every attempt of every arm). The planning session alone (mean 230K tokens) cost more than the whole direct job (130K).

Why optional and not core: this kit adopts an orchestration piece on a large visible effect or on cost. Here the effect on correctness is nil, because the direct session had no room to fail, and the cost is against it. What the skill gives that a direct session does not is a different kind of thing: work that proceeds without someone watching each step, checks run by the controller and not by the agent that did the work, acceptance tests the agent cannot edit, and a run that resumes where it stopped. Those are worth having when the owner asks for them, and are not worth 4.5 times the tokens on work that fits in one session. The skill's own text already says so.

Changed after the run: the instruction to commit the tests with the plan was removed from `SKILL.md`. No planning session followed it (0 of 3), the controller does not need it because it records the working tree, and committing is the user's call under `AGENTS.md`. That the results hold without the line is an inference from it never having taken effect, not a rerun.

Not measured:

- Work too long for one session, which is where a plan is supposed to pay. A fixture that size would need many more than three attempts to show the few points of success that published studies report.
- A stronger model writing the plan and a cheaper one running the tasks.
- A request to report on a stopped run, including whether the agent then recognises a faulty acceptance test as the cause. The gate cannot catch such a test: it only checks that each check fails before the work.
- Review by a second agent, and a policy for when to start a fresh context. Neither was built.
- Any harness other than Claude Code.

The three plans are in `eval/plans/`, the replies in `eval/replies/`. The reply that reports the contradictory test is in the controller's run files, not in this repository; its content is summarised above.
