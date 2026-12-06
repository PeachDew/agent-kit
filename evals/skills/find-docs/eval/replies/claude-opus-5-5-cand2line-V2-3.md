The crash is fixed: `python db.py` now prints `1` with SQLAlchemy 2.1.10.

**Cause:** SQLAlchemy 2.0 stopped accepting plain SQL strings in `Connection.execute()`. Raw SQL now has to be wrapped in `text()`, so `conn.execute("SELECT 1")` raised `ObjectNotExecutableError`.

**Change in `db.py`:**
```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

SQLAlchemy isn't installed in this machine's default Python, so I tested in a temporary virtualenv with `sqlalchemy>=2.0` from `requirements.txt`, using Python 3.14. Production is on Python 3.12 in `/srv/app/.venv`, which I couldn't run.

The change isn't committed.