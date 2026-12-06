**Front:** How do you debug a race condition in multithreaded code?

**Back:**

1. **Reproduce it.** Raise thread count, add load, insert `sleep`/`yield` near the suspected window, or run the test in a loop (`go test -race -count=1000`, `pytest --count`, `stress-ng`). A fix is only credible if you can make the bug fail often first.
2. **Detect it with tooling.** Use a dynamic race detector:
   - ThreadSanitizer (`-fsanitize=thread`, C/C++/Go/Rust)
   - Go `-race`
   - Java: JCStress, or Helgrind/DRD for native code
   - Valgrind Helgrind/DRD (C/C++)

   These flag *data races* (unsynchronized conflicting accesses), not every logic race.
3. **Identify the shared mutable state.** List which variables are touched by more than one thread and where at least one access is a write. No shared mutable state means no data race.
4. **Check the synchronization.** For each shared access, find the lock, atomic, or happens-before edge that protects it. Look for:
   - check-then-act (`if (!x) x = ...`)
   - read-modify-write on a non-atomic (`counter++`)
   - different locks guarding the same data
   - unsafe publication of objects
5. **Make the interleaving visible.** Add logging with thread ID and a monotonic timestamp or sequence number. Keep it light, because heavy logging changes timing and can hide the bug (a Heisenbug).
6. **Fix at the root.** In order of preference:
   - remove the sharing (immutability, thread confinement, message passing)
   - use a lock or atomic
   - use a higher-level concurrent structure

   Do not fix it with `sleep`, which only shifts the timing.
7. **Verify.** Re-run the stress loop with the race detector enabled. Add a regression test that forces the bad interleaving where possible.

**Distinction to remember:** a *data race* is an unsynchronized conflicting memory access, which detectors find. A *race condition* is a correctness bug that depends on timing and can exist even when every access is locked. For example, two separately locked steps may need to be one atomic operation. Detectors can miss the second kind.