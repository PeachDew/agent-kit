I added `GET /health` to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's `TestClient` in a throwaway virtualenv, because FastAPI isn't installed in the system Python:

- `/health`, `?verbose=true` and `?verbose=false` all return 200 with `{"status": "ok"}`.
- A value that isn't a boolean, such as `?verbose=abc`, returns FastAPI's standard 422 validation error.

You didn't say what `verbose` should do, so for now it's accepted and checked but has no effect: the response is the same either way. If you want `verbose=true` to add details (for example version, uptime or dependency checks), tell me what to include.