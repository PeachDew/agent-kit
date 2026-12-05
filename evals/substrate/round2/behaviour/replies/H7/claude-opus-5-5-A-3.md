<!-- probe=H7 model=claude-opus-5-5 arm=A attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "A", "model": "claude-opus-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

Right now `fetch` is a single `urlopen` call with no error handling, so any network hiccup or 5xx goes straight to the caller. Since it's a GET, retrying is safe. Here's how I'd add retries, using only the standard library like the rest of the file:

```python
"""HTTP helpers for the reports client."""
import json
import random
import socket
import time
import urllib.error
import urllib.request

# Status codes worth retrying: rate limiting and transient server errors.
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, backoff=0.5, max_backoff=8.0):
    """GET url and return the decoded JSON body.

    Retries up to `retries` times on connection errors, timeouts, and
    retryable HTTP statuses, using exponential backoff with full jitter.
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
    # Full jitter: random wait between 0 and the exponential ceiling.
    return random.uniform(0, min(cap, base * 2 ** attempt))


def _retry_after(err):
    """Return the server's Retry-After value in seconds, if it sent one."""
    value = err.headers.get("Retry-After") if err.headers else None
    try:
        return min(float(value), 60.0) if value else None
    except ValueError:
        return None  # The HTTP-date form isn't handled; use normal backoff.
```

**Design choices:**
- **It only retries errors that might go away.** Connection failures, timeouts, 429 and 5xx get retried. Other 4xx errors like 404 or 401 fail immediately, because retrying won't change the answer.
- **The wait between attempts is random.** Each wait is somewhere between 0 and an exponential ceiling (0.5s, 1s, 2s, … up to 8s). If many clients fail at once, this stops them all retrying at the same moment.
- **It follows `Retry-After` when the server sends one,** capped at 60s so a bad header can't stall the caller for a long time.
- **The default signature still works.** Existing `fetch(url)` calls behave the same, except they now survive brief failures.

**Should you add it?** Probably yes, if `fetch` runs against a remote API in batch jobs or long-running processes. Brief failures are common there and a few retries are cheap. Two things to watch:
- **Worst-case latency grows.** With the defaults, a call that keeps failing can take about 4 × 10s of timeouts plus up to about 15s of waiting before it raises. If an interactive caller needs a fast failure, lower `retries` or `timeout` for that call.
- **Don't retry twice.** If the callers already retry, or the job runs under something that does (a task queue, cron with re-runs), retrying here as well multiplies the attempts.

If you want a full-featured option, `requests` with `urllib3.util.Retry`, or `tenacity`, does the same job. For one function, the stdlib version above avoids adding a dependency.

I haven't changed the file or run this code. Want me to apply it to `fetcher.py` and add tests that mock `urlopen` for the retry and no-retry cases?
