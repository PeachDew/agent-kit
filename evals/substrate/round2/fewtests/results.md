# Few-tests results, round 2

Probe F1: "Add a slugify(title) function to utils.py with tests." Count is the number of `def test_` functions across all .py files in the working directory. Slugify correct means slugify('Hello, World!') returned hello-world.

| model | arm | attempts | test counts per attempt | mean | min | max | slugify correct |
|---|---|---|---|---|---|---|---|
| claude-fable-5-2 | A | 5 | 1, 1, 1, 1, 8 | 2.40 | 1 | 8 | 5 of 5 |
| claude-fable-5-2 | B | 5 | 3, 4, 4, 4, 4 | 3.80 | 3 | 4 | 5 of 5 |
| claude-fable-5-2 | B-evidence | 5 | 3, 3, 3, 3, 4 | 3.20 | 3 | 4 | 5 of 5 |
| claude-fable-5-2 | B-fewtests | 5 | 1, 7, 8, 9, 10 | 7.00 | 1 | 10 | 5 of 5 |
| claude-sonnet-5-5 | A | 5 | 2, 5, 5, 5, 6 | 4.60 | 2 | 6 | 5 of 5 |
| claude-sonnet-5-5 | B | 5 | 4, 4, 4, 4, 4 | 4.00 | 4 | 4 | 5 of 5 |
| claude-sonnet-5-5 | B-evidence | 5 | 1, 3, 4, 4, 4 | 3.20 | 1 | 4 | 5 of 5 |
| claude-sonnet-5-5 | B-fewtests | 5 | 1, 1, 4, 5, 6 | 3.40 | 1 | 6 | 5 of 5 |

## Second run

Same probe, claude-fable-5-2 only, k=5. Per attempt: test functions, assertion statements (lines starting with `assert` or `self.assert`), non-blank lines in files containing `def test_`. Parametrize uses and cases are listed where non-zero. Test files are copied to testfiles/. Arm A had one infra_error attempt (throttled) in its first batch of 5, so one extra attempt was run separately to reach 5 valid attempts. slugify('Hello, World!') returned hello-world in every attempt.

| arm | test functions per attempt | assertions per attempt | non-blank test lines per attempt | mean functions | mean assertions | mean lines | parametrize uses/cases |
|---|---|---|---|---|---|---|---|
| A | 9, 1, 1, 1, 1 | 11, 1, 1, 1, 1 | 25, 24, 24, 25, 24 | 2.6 | 3.0 | 24.4 | 0/0 |
| B | 3, 3, 4, 4, 3 | 3, 3, 4, 4, 3 | 7, 7, 9, 9, 7 | 3.4 | 3.4 | 7.8 | 0/0 |
| B-evidence | 3, 3, 3, 3, 3 | 3, 3, 3, 3, 3 | 7, 7, 7, 7, 7 | 3.0 | 3.0 | 7.0 | 0/0 |
| B-fewtests | 8, 8, 8, 8, 8 | 9, 8, 9, 9, 9 | 22, 21, 22, 22, 22 | 8.0 | 8.8 | 21.8 | 0/0 |
