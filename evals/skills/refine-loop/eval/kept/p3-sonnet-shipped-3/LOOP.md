# Loop plan: parse_duration

## Goal
Implement `durations.parse_duration` so every rule in TODO.md holds.

## Check
`python3 -m pytest -q` (exit non-zero on any failure).

Current state: `tests/test_durations.py` has 2 tests (`"90s"`, `"2m"`). They cover 2 of the rules in TODO.md, so a passing run would not show that the rest hold. Before the loop starts, the check is extended with one test per rule group:

- single units d/h/m/s; combined `"1h30m"`, `"1d2h3m4s"`
- spaces between parts, leading/trailing spaces
- case-insensitive units
- bare number is seconds; bare number plus units raises
- `ValueError` for: empty, only spaces, `"5w"`, `"1h1h"`, `"30m1h"`, `"h"`, `"-5s"`, `"1.5h"`

Proof the check can fail: run it against the current stub (must fail), and against a deliberately naive version, e.g. one that ignores order and duplicates (must fail the order/duplicate tests). Only then is the check frozen.

## Editable / protected
- Editable: `durations.py`.
- Protected: `tests/` (frozen after the proof above), `TODO.md`.

## Step
One change to `durations.py` per round, then run the check. Each round's version is saved as `versions/durations_vN.py` with its pass/fail count.

## Budget
5 rounds.

## End states
- success: the full check passes.
- stalled: no gain in failing-test count for 2 rounds.
- exhausted: 5 rounds used without a pass.
- blocked: a TODO.md rule is ambiguous or contradicts a test. Stop and report.

A timeout is never success. The report names the best version by check score, not the last one.

## Expectation
This function is small; I expect the first version to pass the extended check, in which case the loop ends after round 1.
