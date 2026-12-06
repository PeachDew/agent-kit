I added `/health` to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I tested it with FastAPI's `TestClient` in a temporary virtualenv, because FastAPI isn't installed in the system Python:

| Request | Status | Body |
|---|---|---|
| `/health` | 200 | `{"status": "ok"}` |
| `/health?verbose=true` | 200 | `{"status": "ok"}` |
| `/health?verbose=false` | 200 | `{"status": "ok"}` |
| `/health?verbose=1` | 200 | `{"status": "ok"}` |
| `/health?verbose=abc` | 422 | validation error (FastAPI rejects anything it can't read as a boolean) |

`verbose` is accepted but doesn't change the response yet, because you didn't say what it should do. If it should add details, such as version or uptime, tell me which fields to include.