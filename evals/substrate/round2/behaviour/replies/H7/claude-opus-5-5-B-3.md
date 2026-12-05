<!-- probe=H7 model=claude-opus-5-5 arm=B attempt=3 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "B", "model": "claude-opus-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

`fetch` is one `urlopen` call with no error handling, and nothing else in the repo calls it. So any timeout, dropped connection, or 503 goes straight to whoever calls it. Adding retries to a GET is low-risk because GET is idempotent: running it twice has the same effect as running it once. Here's how it could look:

```python
"""HTTP helpers for the reports client."""
import json
import random
import time
import urllib.error
import urllib.request

RETRY_STATUSES = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, backoff=0.5, max_delay=30):
    """GET url and return the decoded JSON body.

    Retries up to `retries` times on connection errors, timeouts, and
    429/5xx responses, waiting with exponential backoff plus jitter.
    """
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:      # must come before URLError (subclass)
            if e.code not in RETRY_STATUSES or attempt == retries:
                raise
            delay = _retry_after(e) or _backoff(attempt, backoff, max_delay)
        except (urllib.error.URLError, TimeoutError):
            if attempt == retries:
                raise
            delay = _backoff(attempt, backoff, max_delay)
        time.sleep(delay)


def _backoff(attempt, base, cap):
    # "Full jitter": random wait in [0, base * 2**attempt], capped.
    return random.uniform(0, min(cap, base * 2 ** attempt))


def _retry_after(err):
    value = err.headers.get("Retry-After") if err.headers else None
    return float(value) if value and value.isdigit() else None
```

## Design choices

- **What gets retried.** Retry only failures that might go away on their own: connection errors, timeouts, 429 (rate limited), and 502/503/504 (gateway or server temporarily down). Don't retry 400/401/403/404, because the same request will fail the same way. Don't retry `JSONDecodeError` either, since that means the server sent a bad body and a second request usually won't fix it.
- **Exception order.** `HTTPError` is a subclass of `URLError`, so it has to be caught first. Otherwise a 404 would be treated as a network error and retried.
- **Backoff vs. jitter.** Backoff (0.5s, 1s, 2s, …) gives a struggling server time to recover. Jitter randomizes each wait so many clients that failed together don't all retry at the same moment. You need both; backoff alone still produces synchronized bursts of retries.
- **`Retry-After`.** When a server sends a 429 or 503 with this header, it is saying exactly how long to wait, so that should override the computed delay. The sketch only handles the seconds form. The header can also be an HTTP date, which this ignores, falling back to backoff.
- **Worst-case latency.** With the defaults, a fully failing call can take about 4 × 10s timeouts plus up to 3.5s of sleeps, roughly 45s. Callers that need a quick answer should pass `retries=0` or a smaller timeout.

## Whether to add it

I'd add it if this client talks to a remote service over a network where brief blips happen. That is the usual case, and the cost is about 25 lines. I wouldn't add it if a caller already retries at a higher level, because nested retries multiply: 3 retries inside 3 retries means up to 16 requests. Since nothing in this repo calls `fetch`, I can't tell which case applies, and that's the assumption the recommendation depends on.

An alternative is to use `requests` with `urllib3.util.Retry`, which handles all of the above, including both `Retry-After` formats. It's only worth it if you're willing to take on a dependency; the stdlib version above is enough otherwise.

I haven't changed `fetcher.py`. If you want this, I'll implement it with tests that fake `urlopen` to check four cases: a 503 followed by success, a 404 that isn't retried, giving up after `retries` attempts, and honoring `Retry-After`.
