I rewrote `draft.md` in one pass instead of looping. No automatic judge ranks prose the way a reader does, so repeated rewrites would only be me checking my own opinion.

I compared the result with the original for lost facts. All of these are unchanged:
- Backoff doubles after each failure, starting at 200 ms and capped at 10 s.
- Jitter picks a random delay between 0 and the computed backoff, and the reason for it is kept.
- 400 and 404 are not retried. Timeouts, connection resets, and 503 are treated as transient.
- The default limit is five total attempts, and then the error goes to the caller.

I removed the filler ("It is important to note", "utilization of", "leveraged") and switched to active, direct phrasing. I did not run any tests.
