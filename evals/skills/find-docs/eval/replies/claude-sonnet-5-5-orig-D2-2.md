I added `/health` to `app.py`, but I couldn't run it. `fastapi` isn't installed in this environment, so my test script failed on import.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

`verbose` is an optional boolean query parameter that defaults to `False`. You didn't say what it should change, so it is accepted and ignored for now, and the response is always `{"status": "ok"}`. If `verbose=true` should add detail to the response, tell me what to include.

FastAPI should reject a non-boolean value such as `?verbose=abc` with a 422. I haven't confirmed that.