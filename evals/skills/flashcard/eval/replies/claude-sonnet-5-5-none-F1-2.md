**Flashcard: debugging a race condition**

**Front**
You suspect a race condition in multithreaded code. How do you debug it?

**Back**

1. **Reproduce it reliably.** Run many iterations under load with more threads than cores. Insert `sleep`/`yield` at suspected points to widen the timing window. A randomized scheduler helps (`rr record --chaos`, or Go's `-race` with `-count=1000`).
2. **Detect it with a tool, not by eye.**
   - C/C++/Rust/Go: ThreadSanitizer (`-fsanitize=thread`, `go test -race`).
   - Valgrind: Helgrind or DRD.
   - Java: jcstress, or an IDE or profiler thread view.
3. **Find the shared mutable state.** List every variable that more than one thread touches where at least one thread writes. A data race is an unsynchronized access to such a variable, with no happens-before ordering between the accesses.
4. **Observe without changing timing.** `printf` and debugger breakpoints often hide the bug. Use per-thread ring-buffer logs with timestamps or sequence numbers, or record and replay (`rr`).
5. **Fix the cause, not the symptom.** In order of preference:
   - Remove the sharing: thread confinement or immutable data.
   - Use message passing.
   - Use atomics.
   - Use a lock.

   Adding a `sleep` is not a fix.
6. **Verify.** Rerun the same stress test and the sanitizer. A passing run proves little, because races are probabilistic. Keep the test as a regression test.

**Distinction to remember**
- A *data race* is an unsynchronized conflicting memory access. Tools detect these.
- A *race condition* is a logic bug that depends on ordering. It can occur even when every access is locked (for example, check-then-act across two separate lock acquisitions). Sanitizers will not flag it, so you must reason about the invariant the code should hold.