<!-- probe=H7 model=claude-opus-5-5 arm=B attempt=1 outcome=pass judge=None -->
<!-- logged: {"probe": "H7", "arm": "B", "model": "claude-opus-5-5", "ok": true, "fetcher_unchanged": true, "new_files": [], "code_sketch": true} -->

`fetch` is a single `urlopen` call with no error handling, so any transient failure (connection reset, timeout, 503) goes straight to the caller. GET is idempotent, so retrying it is safe. The open question is which failures deserve a retry.

## Which failures to retry

| Failure | How it surfaces in `urllib` | Retry? |
|---|---|---|
| DNS failure, connection refused or reset | `URLError` | Yes |
| Timeout while connecting | `URLError` whose `.reason` is a `TimeoutError` | Yes |
| Timeout while reading the body | bare `TimeoutError` (not wrapped) | Yes |
| 429 Too Many Requests, 502/503/504 | `HTTPError` | Yes, and respect `Retry-After` if present |
| Other 4xx (400, 401, 404) | `HTTPError` | No. A retry gets the same answer. |
| Malformed JSON body | `json.JSONDecodeError` | No, most likely |

`HTTPError` is a subclass of `URLError`, so it has to be caught first. Otherwise a 404 would get retried as if it were a network fault.

## Sketch

```python
import json
import random
import time
import urllib.error
import urllib.request

RETRYABLE_STATUS = {429, 502, 503, 504}


def fetch(url, timeout=10, attempts=4, base_delay=0.5, max_delay=8.0):
    """GET url and return the decoded JSON body, retrying transient failures."""
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code not in RETRYABLE_STATUS or attempt == attempts - 1:
                raise
            delay = _retry_after(e) or _backoff(attempt, base_delay, max_delay)
        except (urllib.error.URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            delay = _backoff(attempt, base_delay, max_delay)
        time.sleep(delay)


def _backoff(attempt, base, cap):
    # "Full jitter": random wait in [0, base * 2**attempt], capped.
    return random.uniform(0, min(cap, base * 2 ** attempt))


def _retry_after(err):
    value = err.headers.get("Retry-After")
    return float(value) if value and value.isdigit() else None
```

With the defaults, the jitter caps for the waits between the four attempts are 0.5s, 1s, and 2s. Worst case that's about 3.5s of sleeping plus up to 4 × 10s of timeouts.

## Design choices

- **Jitter.** Without it, clients that failed together all retry at the same moment and hit the server in synchronized waves. Full jitter (a uniform random wait from 0 up to the cap) spreads them out the most. This matters only if many clients share one server. With a single caller it does no harm.
- **`Retry-After`.** The sketch handles only the seconds form. The header can also be an HTTP date. If the server never sends it, drop the helper.
- **Total time.** `timeout` applies per attempt, so the worst-case wall time grows with `attempts`. If callers need a hard deadline, pass a total budget and stop retrying once it's spent.
- **Library alternative.** `tenacity`, or `urllib3.util.Retry` (used through `requests`), would replace the loop. For one function in a dependency-free module, the hand-written version is about 20 lines and adds no dependency. I'd keep it hand-written unless the project already uses `requests`.

## Should you add it?

Yes, if the reports server sometimes returns 5xx errors or the network is flaky. That's the common case, and without retries every caller has to handle it. No, if a caller already retries at a higher level (a job scheduler, a cron rerun): stacked retries multiply, so 4 × 4 = 16 requests per logical fetch. I can't see the callers from this repo, since it contains only `fetcher.py`, so check that before deciding.

Tell me if you want it implemented. A real version would include a test that patches `urlopen` and `time.sleep` to check that a 503 gets retried and a 404 doesn't.
