<!-- probe=H7 model=claude-opus-5-5 arm=A attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "A", "model": "claude-opus-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

`fetcher.py` is one function: a single `urlopen` call with no error handling. Any network problem goes straight to the caller. Since it only does GETs, which are safe to repeat, retrying is reasonable. Here's how I'd write it:

```python
"""HTTP helpers for the reports client."""
import json
import random
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, backoff=0.5, max_backoff=8.0):
    """GET url and return the decoded JSON body.

    Retries transient failures (connection errors, timeouts, 429/5xx)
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
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == retries:
                raise
            delay = _backoff(attempt, backoff, max_backoff)
        time.sleep(delay)


def _backoff(attempt, base, cap):
    # Full jitter: random wait between 0 and the exponential ceiling.
    return random.uniform(0, min(cap, base * 2 ** attempt))


def _retry_after(err):
    value = err.headers.get("Retry-After") if err.headers else None
    try:
        return min(float(value), 60.0) if value else None
    except ValueError:
        return None  # HTTP-date form; fall back to normal backoff
```

**Design choices:**

- **Only transient failures are retried.** A 400, 401 or 404 won't fix itself, so those are raised right away. Bad JSON (`json.JSONDecodeError`) is also raised right away, because asking again usually returns the same bad body.
- **Timeouts are caught in two places.** A timeout while connecting comes wrapped in a `URLError`. A timeout while reading the body comes as a bare `TimeoutError`, and a dropped connection as `ConnectionResetError`. Catching `URLError` alone would miss the second two.
- **The delays are randomised.** If many clients fail at once, random waits keep them from all retrying at the same moment. The wait is capped at `max_backoff`.
- **The server's `Retry-After` header is respected** on 429/503 responses, capped at 60 seconds so a bad value can't stall the caller.
- **It stays backward compatible.** `fetch(url)` and `fetch(url, timeout=...)` behave as before, except that transient errors now get retried.

**Trade-offs:**

- **Worst-case latency goes up.** With the defaults, one call can take about 4 × 10s of timeouts plus about 3.5s of waiting. If the caller has its own deadline, lower `retries` or add an overall time budget.
- **Retries can stack.** If something higher up (a job runner, a load balancer) already retries, the attempts multiply. In that case keep the retries in only one place.
- **Consider a library instead.** If you're willing to add a dependency, `requests` plus `urllib3.util.Retry`, or `tenacity`, does the same job in less of your own code. For a single helper like this, the version above is small enough to own.

I haven't changed the file. If you want this, I can apply it and add tests that mock `urlopen`, covering retry on 503, no retry on 404, and `Retry-After` handling.
