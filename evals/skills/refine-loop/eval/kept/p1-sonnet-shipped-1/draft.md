# Retrying failed requests

Network requests fail for many reasons, so a retry mechanism needs some thought. To recover from transient failures, use exponential backoff: double the wait after each failed attempt, starting at 200 milliseconds and capping at 10 seconds.

Add random jitter to each delay. Without it, many clients that failed at the same moment retry in lockstep and overload the server just as it tries to recover. To apply jitter, pick a delay at random between zero and the computed backoff value.

Not every error deserves a retry. Errors that point to a problem with the request itself, such as a 400 or 404 response, will not go away on repetition. Timeouts, connection resets, and 503 responses are generally transient. Five attempts in total is a sensible default, after which the error should be surfaced to the caller.
