I added `/health` to `app.py`, but I couldn't run it. `python3` here doesn't have `fastapi` installed, so the endpoint is untested.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

FastAPI should parse `verbose` as a boolean (`true`, `1` and similar) and return a 422 for values like `verbose=x`. I didn't confirm that here.

You didn't say what `verbose` should change, so it's accepted but has no effect and the response is always `{"status": "ok"}`. If you want extra fields in verbose mode, tell me which.