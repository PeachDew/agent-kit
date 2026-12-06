# Retrying failed requests

Network requests fail for many reasons, so design your retry logic deliberately. To recover from transient failures, use exponential backoff: double the wait after each failure, starting at 200 milliseconds and capping at 10 seconds.

Add random jitter to each delay. Without it, many clients that failed at the same moment retry in lockstep and overload the server just as it tries to recover. Pick each delay at random between zero and the computed backoff value.

Not every error deserves a retry. Errors caused by the request itself, such as a 400 or 404 response, will not go away on repetition. Timeouts, connection resets, and 503 responses are usually transient. A sensible default is five attempts in total, after which you should surface the error to the caller.
