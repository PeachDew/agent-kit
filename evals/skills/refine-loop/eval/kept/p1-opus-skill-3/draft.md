# Retrying failed requests

Network requests fail for many reasons, so design retries with care. To help clients recover from transient failures, use exponential backoff: double the wait after each failed attempt, starting at 200 milliseconds and capping at 10 seconds.

Add random jitter to each delay. Without it, clients that failed at the same moment retry in lockstep and overload the server just as it is trying to recover. To apply jitter, pick a random delay between zero and the computed backoff.

Not every error deserves a retry. Errors caused by the request itself, such as a 400 or 404 response, will not go away on repetition. Timeouts, connection resets, and 503 responses are usually transient. A sensible default is five attempts in total; after that, return the error to the caller.
