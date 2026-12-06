I added `/health` to `app.py`, but I couldn't run it. `fastapi` isn't installed in this environment, so my check failed with `ModuleNotFoundError`.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

- **Query parameter:** FastAPI parses `verbose` as a boolean that defaults to `False`. A value it can't parse, such as `?verbose=maybe`, should get a 422 response. I haven't confirmed that.
- **Unused parameter:** you didn't say what `verbose` should do, so it has no effect and the response is always `{"status": "ok"}`. Tell me what it should add and I'll implement it.