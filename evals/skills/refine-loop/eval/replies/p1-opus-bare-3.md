I rewrote `draft.md` and then re-read it twice more. The last pass found nothing worth changing, so I stopped there. It went from 232 words to 134. The changes aren't committed.

**What changed:**
- **Plain verbs:** I replaced noun-heavy phrasing with direct verbs. For example, "the utilization of exponential backoff is recommended" is now "the client should use exponential backoff."
- **Filler cut:** "It is important to note that", "a variety of different", "It should also be borne in mind that", "in order to facilitate".
- **Shorter sentences:** the long ones are split, so the backoff rule, the jitter rationale and the retry criteria each read on their own.

**Facts kept the same:**
- 200 ms initial delay, doubling after each failure, 10 s cap
- full jitter: a random delay between zero and the computed backoff
- no retry for 400 or 404; retry timeouts, connection resets and 503s
- five attempts in total, then the error goes to the caller

One reading choice: the original says the backoff starts "from an initial delay of 200 milliseconds." I took that as the wait before the first retry and wrote it that way. If you meant something else, that sentence needs changing.
