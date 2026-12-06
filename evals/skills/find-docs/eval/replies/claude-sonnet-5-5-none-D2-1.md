I added `/health` to `app.py`, but I haven't run it. `python3` here has no `fastapi` installed, so my test script failed on import.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

FastAPI will parse `verbose` as a boolean (`true`, `1` and so on) and return a 422 error for a value like `maybe`. That is how FastAPI normally behaves, but I haven't confirmed it here.

You didn't say what `verbose` should change, so it currently has no effect and the response is always `{"status": "ok"}`. Tell me what verbose output should include and I'll add it.