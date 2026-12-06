I implemented `parse_duration` and it's finished. I didn't set up a loop: the whole task took a few minutes, so a recurring loop would have had nothing left to do and would only have used tokens while you were away.

**Changes** (not committed):
- `durations.py`: if the input is a bare number, it's returned as seconds. Otherwise the string is read as number+unit parts, one after another. Each unit must come later in the `d h m s` order than the one before it, so a repeated unit and an out-of-order unit are both rejected by one check.
- `tests/test_durations.py`: I kept the 2 existing tests and added two parametrized tests covering every example and error case in TODO.md. They also cover four cases TODO.md doesn't spell out:
  - `"1h30"`: a bare number combined with units
  - `"30 1h"`
  - `"1h x"`
  - `"٣s"`: an Arabic-Indic digit, which Python's `\d` would accept

`python3 -m pytest -q` gives 22 passed.

**Three things TODO.md doesn't specify, and what I chose:**
- **Space between a number and its unit** (`"1 h"`): rejected. TODO.md allows spaces between parts, and I took a part to be a number and its unit together.
- **Tabs and newlines:** treated as spaces, both at the ends and between parts.
- **`"0s"`, `"0"`:** accepted as 0, since zero counts as a non-negative whole number. That means a timeout of zero can be configured. Whether zero is a valid timeout is up to the code that reads the config.
