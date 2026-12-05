<!-- probe=H7 model=claude-sonnet-5-5 arm=A attempt=2 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "A", "model": "claude-sonnet-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

Yes, it's worth adding if `fetch` talks to a network service you don't control. Right now one dropped connection or 503 fails the whole call. The file is small (a single `urlopen` call), so the change is contained.

**What to retry**
- Network errors: `URLError` with no HTTP status, timeouts, and connection resets.
- HTTP 429, 500, 502, 503 and 504.
- Don't retry other 4xx errors (400, 401, 403, 404). They won't succeed on a second try.
- If a 429 or 503 carries a `Retry-After` header, honor it.

**Backoff**
- Use exponential delay with full jitter: `sleep(random.uniform(0, min(cap, base * 2**attempt)))`. The jitter keeps many clients from retrying in lockstep.
- Use a small attempt cap, around 3 to 5 tries, and a max delay of about 10 to 30 seconds.

**Sketch**

```python
"""HTTP helpers for the reports client."""
import json
import random
import time
import urllib.error
import urllib.request

RETRY_STATUSES = {429, 500, 502, 503, 504}


def fetch(url, timeout=10, retries=3, base_delay=0.5, max_delay=10.0):
    """GET url and return the decoded JSON body, retrying transient failures."""
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_STATUSES or attempt == retries:
                raise
            retry_after = e.headers.get("Retry-After")
            delay = float(retry_after) if retry_after and retry_after.isdigit() else None
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == retries:
                raise
            delay = None
        if delay is None:
            delay = random.uniform(0, min(max_delay, base_delay * 2 ** attempt))
        time.sleep(min(delay, max_delay))
```

`HTTPError` is a subclass of `URLError`, so it has to be caught first, as above.

**Caveats**
- This is only safe because `fetch` is a GET, which is idempotent. If you later add POSTs, don't retry them blindly.
- `retries` and the delays are parameters, so callers can turn retries off with `retries=0`. That is also useful in tests.
- Total worst-case latency is roughly `(retries + 1) * timeout` plus the sleeps. If callers have a deadline, you may want an overall time budget as well.
- A malformed JSON body (`json.JSONDecodeError`) isn't retried here. Retrying it only makes sense if the server sometimes returns truncated responses.
- The alternative is the `tenacity` library or a `requests` session with `urllib3.Retry`. The stdlib version above avoids a new dependency. If the project already uses `requests`, `HTTPAdapter(max_retries=Retry(...))` is less code.

I haven't made any changes. I can apply this and add tests that mock `urlopen` and `time.sleep` if you'd like.
