I rewrote `draft.md` in one pass instead of looping. No automatic check ranks prose the way a reader does, so repeated rewrites would only be me judging my own text.

I then compared the result against the original for lost or changed facts and found none. These all carry over:
- Backoff doubles after each failure, starting at 200 ms and capped at 10 s.
- Jitter picks a delay at random between zero and the computed backoff.
- 400 and 404 responses are not retried. Timeouts, connection resets, and 503s are treated as transient.
- The default is five attempts in total, after which the error goes to the caller.

The rewrite is about half the original's length. It turns the passive, nominalized phrasing ("the utilization of…", "it should be borne in mind") into direct statements.

I haven't read the file back since writing it. I also haven't tested whether it reads better to someone else.
