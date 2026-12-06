---
name: test-vetting
description: >-
  Rubric for Python unit tests, for writing them and for reviewing them: each
  test must catch a regression you can name, through the public interface,
  with a specific assert, in isolation. Written for pytest (plain asserts,
  parametrize, tmp_path, monkeypatch). Use when writing or adding tests,
  reviewing or refactoring a test suite, or judging whether tests are worth
  keeping.
---

# Test vetting

A test earns its place only if it would catch a real regression. For each
test, name the break it catches. A suite is judged by the bugs it would catch
per test a maintainer has to read, not by how many tests or lines it has.

## Writing tests

1. **List the behaviours first.** The public operations, and for each: the
   normal case, the empty or zero case, the boundary, the error path, and any
   state it must update. This list is the suite. Lines covered are not.
2. **One test per behaviour that someone could plausibly break.** Skip what
   has no branching (plain getters, pass-throughs): that test restates the
   code. Two tests that fail for the same break are one test.
3. **Put the input on the boundary.** A threshold of 5 is tested at 4, 5 and
   6, not at 100. A default value is tested with data for which the default
   and its neighbour give different answers. An input far from the edge
   passes whether or not the edge is right.
4. **Make equivalent cases a table.** Inputs that differ only in value go in
   one `@pytest.mark.parametrize`, with `pytest.param(..., id=...)` on the
   tricky ones. Split only when setup or the shape of the assert differs.
5. **Wait for the interface to settle.** Code still changing shape, and code
   marked temporary, gets no tests yet: they are paid for again at the next
   change.

## Every test

- **One behaviour.** Arrange, act, assert, with a single act. Two acts are two
  tests sewn together: a failure does not say which broke, and one passing
  hides the other.
- **Through the public interface.** A test that reads a private attribute or
  checks internal call order breaks on any honest refactor. If it can only be
  written past the interface, the module is the wrong shape.
- **A specific assert.** `assert x == 3`, not `assert x`. `assert "k" in xs`,
  `assert v is None`, `with pytest.raises(Exc):`. A truthy assert passes when
  the code is half right.
- **Behaviour, not presentation.** Assert the row is present or the section is
  omitted, not a whole output string character for character. Exact equality
  is for formats that are themselves the contract.
- **Named for the condition.** `test_parse_skips_blank_rows`, not
  `test_parse_2`.
- **Isolated.** Passes alone, in any order, twice. Files go in `tmp_path`.
  Clock, randomness, network and environment are passed in or set with
  `monkeypatch`. A test that cannot be isolated is an integration test: label
  it and keep it apart.

## Reviewing a suite

Go test by test with the list above, then ask of each: if this test were
deleted, which real bug would stop being caught? If none, it is a tautology or
a duplicate: cut it. Then check the other direction: which behaviour on the
list has no test, and which boundary is tested only far from its edge?

Report a test only if it should be cut, or must change to catch a break you
can name. Leave optional polish of a sound test out of the review.

A fixture used by most tests is leverage. One used by a single test is
indirection: inline it. One that builds everything for every test hides what
each test exercises.
