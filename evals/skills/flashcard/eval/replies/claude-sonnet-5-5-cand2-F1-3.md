I won't make this one a card. Debugging a race condition is a skill, and it fails the first gate: no fixed answer is recalled. You reason from the symptoms, and the steps (reproduce, narrow, instrument, fix) only make sense in the context of a particular bug.

Practice builds this better than review:
- Write a small program with a known data race, such as two threads incrementing a shared counter.
- Run it under ThreadSanitizer (`-fsanitize=thread` in clang or gcc, `go test -race` in Go, or Java's `jcstress`).
- Read the report, fix the race, and confirm the tool reports nothing.
- Repeat with a harder case, like a check-then-act or lock-ordering bug.

One related idea does qualify as a card, because the two terms get conflated and the mix-up causes real errors. Here is a proposal:

```text
FRONT: What is the difference between a data race and a race condition?
BACK:  A data race is unsynchronized concurrent access to the same memory, where at least one access is a write. A race condition is a correctness bug that depends on timing or ordering. Neither implies the other: a program can have a race condition with no data race (for example, check-then-act under separate locks), and a data race that happens to be harmless.
```

Should I save it to a deck? If so, tell me the deck name and I'll adjust the wording first if you want.