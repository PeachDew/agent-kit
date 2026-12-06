# Retrying failed requests

Network requests can fail for many reasons, so design retries with care. To help the client recover from transient failures, use exponential backoff: start with a 200-millisecond delay, double it after each failed attempt, and cap it at 10 seconds.

Add random jitter to each delay. Without it, clients that fail at the same moment retry in lockstep and overload the server just as it tries to recover. To add jitter, pick a random delay between zero and the computed backoff.

Not every error deserves a retry. Repeating a request won't fix a problem with the request itself, such as a 400 or 404 response. Timeouts, connection resets, and 503 responses, by contrast, are usually transient. A sensible default is five attempts in total; after that, return the error to the caller.
