---
name: test-vetting
description: >-
  Rubric for vetting Python unit tests on review: does each test catch a real
  regression, assert one behavior through the public interface, stay isolated
  and hermetic, and read as a spec. pytest is the preferred style (plain
  asserts, tmp_path, parametrize, fixtures); unittest still runs but the rubric
  is written for pytest. Use when reviewing or refactoring a test suite, judging
  whether new tests are worth keeping, or writing tests that will not rot.
  Cross-references the codebase-design skill (interface-is-the-test-surface).
---

# Test Vetting

A test earns its keep only if it would catch a real regression. Vet by asking,
per test: what break does this catch, and is owning this code worth catching
that break? Tests that fail this rot green, slow the suite, and make refactors
scary.

## Per test

**One behavior.** Arrange, Act, Assert; the Act is singular. Two Acts (two
calls whose effect you assert) is two tests sewn together: on failure you can't
tell which broke, and a passing one hides a broken one. Arrange builds context;
Act is the one call under test.

**Through the interface.** Assert via the public surface only (codebase-design:
the interface is the test surface). Reaching at a private attribute or an
internal call order locks today's shape and breaks on any honest refactor. If a
test can only be written past the interface, the module is the wrong shape, not
the test.

**Specific asserts.** `assert x == 3`, not `assert x`; `assert "k" in xs`,
`assert v is None`, `with pytest.raises(Exc):`. A truthy assert passes when the
code is half right, which is exactly when it must fail. (On unittest the named
methods `assertEqual` / `assertIn` / `assertIsNone` carry the same rule.)

**Parametrize equivalent cases.** A pure function run against an input-to-output
table is one `@pytest.mark.parametrize`, not N copied test functions. Split only
when the cases need different setup or differently-shaped assertions; otherwise
each copy is drift waiting to happen. Give the tricky case a `pytest.param(...,
id=...)` so its failure reads in the report.

**Named for the condition.** `test_parse_skips_blank_rows`, not `test_parse_2`.
The name states the behavior and the case; a failure you must open the file to
understand has failed its first job.

**Hermetic and isolated.** Passes alone, in any order, run twice. pytest test
functions share no state by default; the leak vectors are module-level
mutables, the cwd, env vars, and the filesystem. Use the `tmp_path` fixture
(auto-cleaned) for files, never a `tempfile.mkdtemp()` left behind; inject or
fake external collaborators (network, clock, RNG) and `monkeypatch` env/attrs
(auto-restored) so the test never phones home, sleeps, or rolls dice.

## Across the suite

**Deletion test.** Delete the test in your head. If no real bug stops being
caught, it is a tautology, a duplicate, or line-coverage chasing. Keep the test
that locks a boundary, an invariant, or a branch someone could plausibly break.

**Behaviors, not lines.** Coverage is the branches that matter: happy path,
empty/None/zero, boundary, and the error path. Hitting 100% of lines while
missing the `if not records: sys.exit` branch is the common gap. List the
behaviors; the suite covers those, not the lines.

**Fixtures earn their keep.** A fixture shared by most tests is leverage; one
used by a single test is indirection, so inline it. A fixture that builds the
whole world for every test hides what each test actually exercises and scatters
a failure's cause.

## Cut

- No branching (trivial getters, pass-throughs): the test restates the
  implementation. Code it, don't test it.
- Cannot be made hermetic: it is a contract or integration test. Label and
  isolate it; do not file it as a unit test.
