I added the endpoint to `app.py`, but I haven't run it. FastAPI isn't installed in this environment (`python3` reports `No module named 'fastapi'`), so the check failed.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

`verbose` is an optional boolean query parameter that defaults to `False`. FastAPI accepts values like `true`, `1` and `false`, and returns a 422 for anything it can't parse as a boolean. You didn't say what `verbose` should change, so it has no effect on the response yet.