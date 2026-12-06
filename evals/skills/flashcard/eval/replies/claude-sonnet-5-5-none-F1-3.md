**Front**

How do you debug a race condition in multithreaded code?

**Back**

1. **Reproduce it.** Raise the odds of a bad interleaving: run in a loop (thousands of iterations), add more threads than cores, put `sleep`/`yield` at suspected points, run under CPU load, or use a stress tool (`stress-ng`, `rr --chaos`).
2. **Run a dynamic race detector.** ThreadSanitizer (`-fsanitize=thread` for C/C++/Go/Rust, `go test -race`), Helgrind/DRD (Valgrind), or Java's jcstress. These flag unsynchronized accesses to the same memory, even on runs where the bug doesn't show.
3. **Find the shared mutable state.** Ask of each variable: who reads it, who writes it, and what orders those accesses (lock, atomic, or happens-before edge)? A race needs at least one write, two threads, and no ordering between them.
4. **Shrink the window.** Reduce to a minimal test with 2 threads. Log with timestamps and thread IDs into a lock-free or per-thread buffer, because heavy `printf` adds locking and can hide the bug (a "heisenbug").
5. **Fix by removing the sharing, not by timing.** In order of preference: avoid sharing (immutability, thread confinement, message passing), then use a lock held across the whole check-then-act, then atomics. Never fix it with `sleep`.
6. **Prove the fix.** Re-run the stress loop and the race detector. Add the stress test as a regression test.

**Common patterns to check:** check-then-act (`if (!x) x = ...`), read-modify-write (`counter++`), lazy init, unsafe publication, and inconsistent locking (some paths lock, some don't).

**Confusable terms:** a *data race* is unordered conflicting memory access (detectable by tools). A *race condition* is any outcome that depends on timing, and can occur even with no data race, for example two properly locked operations that should have been one atomic unit. TSan won't catch the latter.