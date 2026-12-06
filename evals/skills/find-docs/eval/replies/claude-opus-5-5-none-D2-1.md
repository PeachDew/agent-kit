I added `GET /health` to `app.py`. It takes an optional `verbose: bool = False` query parameter and returns `{"status": "ok"}`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's `TestClient`, using a temporary virtualenv because FastAPI isn't installed in the system Python:
- `/health` returns 200 `{"status": "ok"}`
- `/health?verbose=true` returns 200 `{"status": "ok"}`
- `/health?verbose=nope` returns 422, because FastAPI rejects values it can't read as a boolean

**Open question:** you didn't say what `verbose` should do, so the endpoint accepts it but returns the same response either way. Tell me what verbose mode should add (for example uptime, version or dependency checks) and I'll wire it in.