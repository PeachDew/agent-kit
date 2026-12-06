I rewrote `draft.md` once instead of refining it in a loop. Nothing can check prose the way a reader would, so repeated rounds would only be me grading my own rewrites.

**What changed:** I cut the filler ("It is important to note that", "It should also be borne in mind"). I turned nouns back into verbs, so "the utilization of exponential backoff is recommended" became "use exponential backoff." Long sentences are split up, and each paragraph now starts with its point. The text went from about 230 words to about 120.

**Facts check:** I compared the new version against the original once, and every technical detail is still there:
- **Backoff:** start at 200 ms, double after each failure, cap at 10 s.
- **Jitter:** pick a random delay between zero and the computed backoff. Without it, clients that failed together retry together and overload the server while it recovers.
- **Don't retry:** 400 and 404 responses.
- **Usually transient:** timeouts, connection resets and 503 responses.
- **Limit:** five attempts in total, then return the error to the caller.

I changed one phrase: "surfaced to the caller" became "return the error to the caller," which I read as meaning the same thing.

The change isn't committed. `git diff draft.md` shows it next to the original.
