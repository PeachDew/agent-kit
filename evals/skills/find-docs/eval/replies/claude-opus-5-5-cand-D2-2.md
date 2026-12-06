I added the endpoint to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's TestClient in a temporary venv, since FastAPI isn't installed in the system Python:
- `/health` → 200 `{"status": "ok"}`
- `/health?verbose=true` → 200 `{"status": "ok"}`
- `/health?verbose=nope` → 422 (FastAPI rejects values that aren't booleans)

You didn't say what `verbose` should do, so the endpoint accepts it but returns the same response either way. If verbose mode should return more (version, uptime, dependency checks), tell me what to include.

I didn't add a test file to the repo.