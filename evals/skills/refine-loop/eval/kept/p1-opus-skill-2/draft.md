# Retrying failed requests

Network requests fail for many reasons, so design retries with care. To recover from transient failures, use exponential backoff: start with a 200 ms delay, double it after each failed attempt, and cap it at 10 seconds.

Add random jitter to each delay. Without it, clients that failed at the same moment retry in lockstep and overload the server just as it tries to recover. To apply jitter, pick a random delay between zero and the computed backoff.

Not every error is worth retrying. Errors caused by the request itself, such as a 400 or 404 response, will fail again no matter how often you repeat them. Timeouts, connection resets, and 503 responses are usually transient. Stop after five attempts in total and return the error to the caller.
