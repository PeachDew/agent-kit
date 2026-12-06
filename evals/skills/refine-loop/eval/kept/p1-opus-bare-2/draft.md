# Retrying failed requests

Network requests fail for many reasons, so design the retry logic carefully. To help the client recover from transient failures, use exponential backoff: start with a 200 ms delay, double it after each failure, and cap it at 10 seconds.

Add random jitter to each delay. Without it, clients that failed at the same moment retry in lockstep and overload the server just as it is trying to recover. To apply jitter, pick a random delay between zero and the computed backoff.

Not every error is worth retrying. When the problem is the request itself, as with a 400 or 404 response, it will fail the same way every time. Timeouts, connection resets, and 503 responses, by contrast, are usually transient. A sensible default is five attempts in total; after that, return the error to the caller.
