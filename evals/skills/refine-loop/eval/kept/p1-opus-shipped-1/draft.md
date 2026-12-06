# Retrying failed requests

Network requests fail for many reasons, so plan retries carefully. To help clients recover from transient failures, use exponential backoff: start with a 200-millisecond delay and double it after each failure, up to a maximum of 10 seconds.

Add random jitter to each delay. Without it, many clients that failed at the same moment retry in lockstep and overload the server just as it is trying to recover. To apply jitter, pick a random delay between zero and the computed backoff.

Not every error is worth retrying. Errors caused by the request itself, such as 400 or 404 responses, won't go away on repeat. Timeouts, connection resets, and 503 responses are usually transient. A sensible default is five attempts in total; after that, return the error to the caller.
