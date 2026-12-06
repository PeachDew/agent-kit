I revised `draft.md` in three passes and stopped once a re-read turned up nothing else worth changing. It isn't committed. It now reads:

> # Retrying failed requests
>
> Network requests fail for many reasons, so design the retry logic carefully. To help the client recover from transient failures, use exponential backoff: start with a 200 ms delay, double it after each failure, and cap it at 10 seconds.
>
> Add random jitter to each delay. Without it, clients that failed at the same moment retry in lockstep and overload the server just as it is trying to recover. To apply jitter, pick a random delay between zero and the computed backoff.
>
> Not every error is worth retrying. When the problem is the request itself, as with a 400 or 404 response, it will fail the same way every time. Timeouts, connection resets, and 503 responses, by contrast, are usually transient. A sensible default is five attempts in total; after that, return the error to the caller.

1. **Plain language:** I rewrote the whole draft in the active voice with plain verbs. I removed filler ("It is important to note", "It should also be borne in mind") and turned nominalizations back into verbs ("the utilization of exponential backoff" became "use exponential backoff"). The draft went from about 230 words to about 120.
2. **The last paragraph:** I split it into shorter sentences and added "by contrast" so the two groups of errors read as opposites.
3. **Repetition:** I took out "retry" where it appeared twice in a row and restated the point about 400 and 404 responses: the same request will fail the same way every time.

Every technical detail is unchanged: the 200 ms first delay, doubling after each failure, the 10 s cap, a random delay between zero and the computed backoff, which errors to retry and which not, and five attempts in total before returning the error to the caller.

I fixed one wording problem rather than copy it. The original said jitter "can be leveraged by selecting a delay at random", which describes how to apply jitter, not how to use it. The new text says "To apply jitter, pick a random delay…".
