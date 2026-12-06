I made one careful editing pass on `draft.md` instead of a loop. A loop needs something other than my own opinion to judge each round, and no automatic judge is known to rank prose the way a reader would. Repeated rewrites would just drift.

The draft went from 232 words to 134. I cut the filler ("It is important to note", "In order to facilitate", "It should also be borne in mind"). I turned the passive, noun-heavy phrasing into direct instructions ("use exponential backoff", "add random jitter"). I also fixed "Jitter can be leveraged by selecting", which really described how to add jitter.

I compared the result with the original once, and every fact is still there unchanged:
- **Backoff:** starts at 200 ms, doubles after each failure, and is capped at 10 seconds.
- **Jitter:** a random delay between zero and the computed backoff. It's needed because otherwise clients that failed together retry in lockstep and overload the server while it recovers.
- **Don't retry:** 400 and 404 responses.
- **Usually transient:** timeouts, connection resets and 503 responses.
- **Limit:** five attempts in total, then return the error to the caller.

The one wording change worth checking is "surfaced to the caller", which I changed to "return the error to the caller". The edit isn't committed.
