# Retrying failed requests

Network requests can fail for many reasons, so plan retries carefully. To recover from transient failures, the client should use exponential backoff: wait 200 milliseconds before the first retry, then double the delay after each failure, up to a maximum of 10 seconds.

Add random jitter to each delay. Without it, clients that failed at the same moment retry in lockstep and overload the server just as it is trying to recover. To add jitter, pick a random delay between zero and the computed backoff.

Not every error is worth retrying. A 400 or 404 response means the request itself is wrong, and repeating it won't help. Timeouts, connection resets, and 503 responses are usually transient. Allow five attempts in total by default, then report the error to the caller.
