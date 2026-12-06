I implemented `parse_duration` in `durations.py`, and the tests pass (2 passed).

I also ran a script of my own against the TODO.md examples. Every valid example gave the expected value. Every invalid case raised `ValueError`, including `"1h 30"` and `"90 s"`.

I treated a space between a number and its unit, as in `"1 h"` or `"90 s"`, as invalid. TODO.md only allows spaces between parts, so I chose the stricter reading.

I didn't add tests. The existing test file only covers two cases, and I checked the rest with the script above.
