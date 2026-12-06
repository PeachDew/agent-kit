I added the endpoint to `app.py`, but I couldn't run it. `fastapi` isn't installed in this environment, so my test script failed on import.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

`verbose` is an optional boolean query parameter that defaults to `False`. FastAPI should reject values that aren't valid booleans with a 422. That comes from how FastAPI handles typed query parameters, not from anything I tested.

You didn't say what `verbose` should change, so it has no effect yet and the response is always `{"status": "ok"}`. If you tell me what extra detail verbose mode should return, I'll add it.