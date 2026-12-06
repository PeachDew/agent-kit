I added `/health` to `app.py`, but I haven't run it. `fastapi` isn't installed in this environment, so my test client check failed on import.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

FastAPI should parse `verbose` as a boolean and return a 422 for values like `?verbose=x`. That comes from FastAPI's documented behavior, not from anything I checked here.

You didn't say what `verbose` should change, so it's accepted but the response is always `{"status": "ok"}`. If you want extra fields when it's true, tell me which ones.