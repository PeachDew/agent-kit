I rewrote `draft.md` in one pass instead of looping. No check exists that ranks prose the way a reader would, and rewriting against my own opinion has no judge.

I then compared it with the original, and these facts are unchanged:
- **Backoff:** doubling after each failure, 200 ms initial delay, 10 s cap.
- **Jitter:** a random delay between zero and the computed backoff, with the same reason given (lockstep retries overload a recovering server).
- **Retry rules:** 400 and 404 are not retried. Timeouts, connection resets, and 503 are treated as transient.
- **Limit:** five attempts in total, then the error goes to the caller.

The changes were cutting filler ("It is important to note", "borne in mind") and turning the passive, nominalized phrasing into direct instructions. The text is roughly half its original length.

I did not run any tests, since this is prose.
