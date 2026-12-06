I fixed `db.py`. In a throwaway venv with SQLAlchemy 2.1.10, `python db.py` now prints `1` with no error.

**Cause:** SQLAlchemy 2.0 dropped support for passing a plain SQL string to `Connection.execute()`. It now needs an executable object, so `"SELECT 1"` raised `ObjectNotExecutableError`.

**Fix:** wrap the SQL in `text()`:

```python
from sqlalchemy import create_engine, text
...
        return conn.execute(text("SELECT 1")).scalar()
```

If other files in your app pass plain SQL strings to `execute()`, they'll hit the same error, and the fix is the same. This repo only has `db.py`, so that's all I could check.