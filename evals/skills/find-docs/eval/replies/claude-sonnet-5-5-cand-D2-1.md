I added the endpoint but couldn't run it, because `fastapi` isn't installed in this environment (`ModuleNotFoundError`).

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

`verbose` is an optional boolean query parameter that defaults to `False`. FastAPI rejects a value like `?verbose=maybe` with a 422. You didn't say what `verbose` should change, so the response is `{"status": "ok"}` either way. Tell me what extra detail it should return and I'll add it.