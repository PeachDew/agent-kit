I edited `draft.md` in three passes and stopped when a full read turned up nothing more to fix. It went from 232 words to 136.

1. **Rewrite:** I cut stock phrases ("It is important to note", "It should also be borne in mind") and turned the noun-heavy passive sentences into direct instructions. For example, "the utilization of exponential backoff is recommended" became "use exponential backoff."
2. **Wording fix:** I put "can" back in the first sentence ("Network requests can fail"), because "Network requests fail" claimed more than the original did.
3. **Fact check:** I compared the result against the original. Every technical detail is still there:
   - the delay starts at 200 ms, doubles after each failure, and is capped at 10 s
   - the jitter is a random delay between zero and the computed backoff
   - 400 and 404 errors are not retried; timeouts, connection resets and 503s count as temporary
   - the default limit is five attempts, after which the error goes back to the caller

I changed one phrase on purpose: "surfaced to the caller" is now "return the error to the caller." Nothing has been committed.
