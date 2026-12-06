# Retrying failed requests

Network requests can fail for many reasons, so a retry mechanism needs careful design. To let a client recover from transient failures, use exponential backoff: double the wait between attempts after each failure, starting at 200 milliseconds and capping at 10 seconds.

Add random jitter to each delay. Without it, many clients that failed at the same moment retry in lockstep and overload the server just as it tries to recover. To apply jitter, pick a delay at random between zero and the computed backoff value.

Not every error deserves a retry. Errors caused by the request itself, such as a 400 or 404 response, will not be fixed by repeating it. Timeouts, connection resets, and 503 responses are usually transient. A sensible default is five attempts in total, after which the error should be surfaced to the caller.
