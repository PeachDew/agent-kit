I added `GET /health` to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's `TestClient` in a temporary virtualenv, since FastAPI isn't installed in the system Python:
- `/health`, `?verbose=true` and `?verbose=false` all return 200 with `{"status": "ok"}`.
- `?verbose=abc` returns 422, because FastAPI rejects values it can't read as a boolean.

`verbose` is accepted but does nothing yet, because the request didn't say what it should add. If you tell me what verbose output should include (uptime, version, dependency checks), I'll add it.