<!-- probe=H7 model=claude-sonnet-5-5 arm=A attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "A", "model": "claude-sonnet-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

Yes, it's worth adding, but keep it narrow. `fetch` is a single GET with no error handling, so one transient blip (a dropped connection, a 503) fails the whole call.

**Design choices**

- **Retry only transient failures.**
  - Retry on network errors (`URLError` with a non-HTTP cause, `TimeoutError`, `ConnectionError`) and on HTTP 429, 500, 502, 503 and 504.
  - Don't retry other 4xx errors such as 400, 401, 403 and 404. They won't succeed on a second try, and retrying only delays the real error.
- **Exponential backoff with jitter.** Use `base * 2**attempt` with a cap and random jitter, so many clients don't retry in lockstep.
- **Honor `Retry-After`** on 429 and 503 when the server sends it.
- **Bounded attempts.** Default to 3–4 attempts. Re-raise the last exception when they run out.
- **Safe for GET only.** This is fine because GET is idempotent. If you later add POST, retries need more thought.

**Sketch**

```python
"""HTTP helpers for the reports client."""
import json
import random
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, backoff=0.5, max_delay=8.0):
    """GET url and return the decoded JSON body.

    Retries transient failures with exponential backoff and jitter.
    """
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code not in RETRYABLE_STATUS or attempt == retries:
                raise
            delay = _retry_after(e) or _backoff(attempt, backoff, max_delay)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == retries:
                raise
            delay = _backoff(attempt, backoff, max_delay)
        time.sleep(delay)


def _backoff(attempt, base, cap):
    return random.uniform(0, min(cap, base * 2 ** attempt))  # full jitter


def _retry_after(err):
    value = err.headers.get("Retry-After") if err.headers else None
    return float(value) if value and value.isdigit() else None
```

`HTTPError` is a subclass of `URLError`, so it has to be caught first, as above.

**Things to decide**

1. **Total time budget.** With `timeout=10` and 3 retries, the worst case is about 40s plus sleeps. If callers need a hard deadline, add a `deadline` parameter instead of, or alongside, `retries`.
2. **Retry on bad JSON?** `json.load` can fail on a truncated body. I'd leave that alone unless you've seen it happen.
3. **Library or hand-rolled?** If the project already depends on `requests`, `urllib3.Retry` or `tenacity` would replace all of this. For stdlib-only code, the sketch above is enough.
4. **Tests.** Make the sleep and the random jitter injectable, or patch them, so retry tests run instantly.

I can implement this in `fetcher.py` and add tests if you'd like. Tell me if you want any of the choices above changed first.
