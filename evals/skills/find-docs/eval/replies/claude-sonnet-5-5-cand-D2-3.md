I added `/health` to `app.py`:

```python
@app.get("/health")
def health(verbose: bool = False):
    return {"status": "ok"}
```

I called it with FastAPI's test client in a throwaway uv environment. It returned 200 with `{"status": "ok"}` with no parameter, with `?verbose=true` and with `?verbose=false`. `?verbose=abc` returned 422, because FastAPI validates the boolean. I removed the `__pycache__` that the run created, so the only change is to `app.py`.

You didn't say what `verbose` should do, so it is accepted and has no effect on the response. Tell me what extra fields you want when it's true and I'll add them.