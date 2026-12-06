I edited `draft.md` once instead of in a loop. Each round of a loop would only be checked against my own opinion of the text, and no automatic judge is known to rank prose the way a reader does.

**What changed:** I cut wordy phrasing ("It is important to note that", "the utilization of", "in order to facilitate", "It should also be borne in mind"). I rewrote passive, noun-heavy sentences as direct instructions and split the long sentences. It went from about 230 words to about 120, still in three paragraphs.

**Facts check:** I compared the new version with the original once. Every technical detail is still there and unchanged:
- exponential backoff starting at 200 ms, doubling after each failure, capped at 10 s
- jitter: a random delay between zero and the computed backoff, to stop clients retrying in sync and overloading a recovering server
- 400 and 404 responses are not retried; timeouts, connection resets and 503 responses are treated as transient
- five attempts in total, then the error goes back to the caller

The change is not committed.
