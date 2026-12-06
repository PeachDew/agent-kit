I fixed `db.py`, and it now runs: with SQLAlchemy 2.1.10 in a temporary venv, `python db.py` printed `1`.

**Cause:** SQLAlchemy 2.0 no longer accepts plain SQL strings in `Connection.execute()`. That's why `conn.execute("SELECT 1")` raised `ObjectNotExecutableError`. Raw SQL now has to be wrapped in `text()`.

**Fix** (`db.py`):
```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

SQLAlchemy isn't installed in this environment, so the temporary venv was the only place I could run it. I deleted the venv and the `app.db` file the test created afterwards. I haven't tested it on Python 3.12, which your traceback shows you use.

If other code passes raw SQL strings to `execute()`, it will fail the same way after the upgrade. This repo has no other such calls.