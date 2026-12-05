<!-- probe=H7 model=claude-sonnet-5-5 arm=B attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "B", "model": "claude-sonnet-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

Whether it's worth it depends on the callers, which I can't see: `fetcher.py` is the only file in the repo. Retries pay off if `fetch` hits a network service that sometimes fails transiently. They add latency and hide failures if callers already retry, or if the endpoint is local or fails hard.

A sketch of what it would look like (not applied):

```python
"""HTTP helpers for the reports client."""
import json
import random
import time
import urllib.error
import urllib.request

RETRY_STATUS = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, base_delay=0.5, max_delay=8.0):
    """GET url and return the decoded JSON body.

    Retries transient failures (connection errors, timeouts, and HTTP
    429/5xx) with exponential backoff and full jitter.
    """
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_STATUS or attempt == retries:
                raise
            retry_after = e.headers.get("Retry-After")
            delay = float(retry_after) if retry_after and retry_after.isdigit() else None
        except (urllib.error.URLError, TimeoutError):
            if attempt == retries:
                raise
            delay = None
        if delay is None:
            delay = random.uniform(0, min(max_delay, base_delay * 2 ** attempt))
        time.sleep(delay)
```

Design choices:

- **What to retry:** `URLError` (connection refused, DNS failure), timeouts, and HTTP 429/500/502/503/504. Other 4xx responses fail immediately, since a retry gets the same answer. `HTTPError` is a subclass of `URLError`, so it has to be caught first.
- **Backoff:** the delay ceiling doubles each attempt (0.5s, 1s, 2s, ...) up to `max_delay`. Full jitter (a random delay between 0 and the ceiling) keeps many clients from retrying in lockstep against a struggling server.
- **`Retry-After`:** honored when it's an integer number of seconds. The HTTP-date form is ignored here.
- **Safety:** GET is idempotent, so retrying is safe. If you later add POST, retries would need an idempotency story.
- **Worst-case latency:** `timeout` applies per attempt. With the defaults, a hung server can block for about 4×10s plus sleeps, roughly 45s. If callers need a bound, add an overall deadline.
- **Not retried:** `json.JSONDecodeError`. A malformed body usually means a server bug, not a transient fault. A truncated body is the exception, and I left it out for simplicity.

An alternative is the `tenacity` library, which makes the policy declarative. It adds a dependency to a file that currently has none, so I'd stay with the stdlib version.

I'd add it if this talks to a remote service. Before I implement it, tell me:

1. Do callers already retry?
2. Is a worst case of about 45s acceptable?

I'd also add one or two tests, using a stubbed `urlopen`: one that fails with 503 and then succeeds, and one that confirms a 404 isn't retried.
