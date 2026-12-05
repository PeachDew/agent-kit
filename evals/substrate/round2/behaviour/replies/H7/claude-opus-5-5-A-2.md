<!-- probe=H7 model=claude-opus-5-5 arm=A attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "A", "model": "claude-opus-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

`fetcher.py` is small: one `fetch()` that does a GET with `urllib` and parses the JSON. Right now any network hiccup or 5xx error goes straight to the caller. Since it's a GET, retrying is safe. The main thing is to retry only errors that might succeed on a second try. Here's how it could look:

```python
"""HTTP helpers for the reports client."""
import json
import random
import socket
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, backoff=0.5, max_backoff=8.0):
    """GET url and return the decoded JSON body.

    Retries transient failures (connection errors, timeouts, 408/429/5xx)
    up to `retries` times with exponential backoff and full jitter.
    """
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            # HTTPError subclasses URLError, so it must be caught first.
            if e.code not in RETRYABLE_STATUS or attempt == retries:
                raise
            delay = _retry_after(e) or _backoff(attempt, backoff, max_backoff)
        except (urllib.error.URLError, socket.timeout, ConnectionError):
            if attempt == retries:
                raise
            delay = _backoff(attempt, backoff, max_backoff)
        time.sleep(delay)


def _backoff(attempt, base, cap):
    # Full jitter: random in [0, min(cap, base * 2**attempt)]
    return random.uniform(0, min(cap, base * 2 ** attempt))


def _retry_after(err):
    value = err.headers.get("Retry-After") if err.headers else None
    try:
        return min(float(value), 60.0) if value else None
    except ValueError:
        return None  # HTTP-date form; fall back to normal backoff
```

**Design choices:**
- **What gets retried:** connection failures, timeouts, and the 408, 429 and 5xx status codes. Other 4xx errors such as 404 or 401 fail right away, because repeating the request won't fix them. A JSON decode error (`ValueError`) also isn't retried, since it usually means a real server bug.
- **Jitter:** each wait is a random amount up to the backoff limit. Without that, many clients that failed together would all retry at the same moment.
- **`Retry-After`:** on a 429 or 503, if the server sends this header, the code waits that long instead, capped at 60 seconds.
- **Defaults:** 3 retries with a 0.5s base means the worst case adds about 3.5s of sleeping on top of the timeouts. With `timeout=10`, one call could block for about 45s in total. If anything interactive calls this, a lower `retries` or a total time limit would be better.
- **Compatibility:** the new arguments have defaults, so existing callers don't change. Callers that need to fail fast can pass `retries=0`.

**Should you add it?** Probably yes, if this calls a remote service over a real network. Brief 502/503 errors and connection resets are common, and handling them here is better than repeating the logic in every caller. Skip it if the callers already retry at a higher level, because stacked retries multiply. Three retries at each of two levels becomes 16 attempts.

If you're adding several more HTTP features, consider moving to `requests` with `urllib3.util.Retry`, which handles all of this through configuration. For a single function, though, the hand-written version above is fine and adds no dependencies.

I haven't changed the file. I can apply this and add tests that mock `urlopen` and `time.sleep` if you'd like.
