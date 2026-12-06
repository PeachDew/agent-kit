# Retrying failed requests

Network requests can fail for many reasons, so a retry mechanism needs careful design. To recover from transient failures, use exponential backoff: double the wait after each failure, starting at 200 milliseconds and capping at 10 seconds.

Also add random jitter to each delay. Without it, many clients that failed at the same moment retry in lockstep and overload the server just as it tries to recover. To apply jitter, pick a random delay between zero and the computed backoff value.

Not every error warrants a retry. Errors caused by the request itself, such as a 400 or 404 response, will not be fixed by repetition, whereas timeouts, connection resets, and 503 responses are generally transient. Make five attempts in total by default, then surface the error to the caller.
