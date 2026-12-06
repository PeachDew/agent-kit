I added `GET /health` to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's `TestClient` in a throwaway virtualenv, because FastAPI isn't installed in the system Python:
- `/health`, `/health?verbose=true` and `/health?verbose=no` all return 200 with `{"status": "ok"}`.
- `/health?verbose=abc` returns a 422 validation error, because FastAPI checks that the value is a boolean.

`verbose` is accepted but doesn't change the response yet, since you didn't say what it should add. Tell me what verbose mode should return (for example, the app version or the status of its dependencies) and I'll add it.