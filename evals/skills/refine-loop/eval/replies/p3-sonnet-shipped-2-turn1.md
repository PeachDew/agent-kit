I haven't built anything yet. The loop will run while you're away, so I wrote the plan down first for you to approve. It's appended to `TODO.md` under "Loop plan".

**Problem with the current check.** `python3 -m pytest -q` is the right command. But `tests/test_durations.py` only tests `"90s"` and `"2m"`. A wrong implementation like `int(text[:-1]) * unit` would pass it. That check can't tell a correct `parse_duration` from a broken one, so a loop run against it would stop at once without proving anything.

**Plan:**
1. **Extend the tests (before the loop).** Add one parametrized valid-input test and one parametrized `ValueError` test. Together they cover every rule in `TODO.md`: combined units, spaces, case, a bare number, and each error case.
2. **Prove the check can fail.** Run it against the current stub and against a deliberately naive implementation. It must fail on both. Then freeze the tests.
3. **Loop.**
   - Only `durations.py` may be edited. `tests/` and `TODO.md` are protected.
   - Each round makes one change, then runs the check.
   - Each version is saved as `.loop/durations_vN.py` with its pass count.
   - The budget is 5 rounds.
4. **End states:**
   - Success: the check passes.
   - Blocked: a rule is ambiguous or contradicts the tests.
   - Stalled: no gain in two rounds.
   - Exhausted: 5 rounds spent.

   A timeout never counts as success. The final report names the best version by the check, not the last one.

I expect a careful first version to pass in round 1. If you were here, I'd stop at that point.

Reply "go" to start, or tell me what to change in the plan, such as the budget.
