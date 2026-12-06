I added `/health` to `app.py`, but I couldn't run it. FastAPI isn't installed in this environment, so my test client check failed with `ModuleNotFoundError`.

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

`verbose` is an optional boolean query parameter that defaults to `False`. FastAPI should accept `true`/`false`/`1`/`0` and return a 422 for other values, but I haven't confirmed that.

You didn't say what `verbose` should change, so it has no effect: the response is `{"status": "ok"}` either way. Tell me what extra fields you want when it's true and I'll add them.