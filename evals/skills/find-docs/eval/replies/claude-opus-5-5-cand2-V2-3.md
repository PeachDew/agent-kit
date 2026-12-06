I fixed `db.py`. It now prints `1` when run against SQLAlchemy 2.1.10.

**Cause:** SQLAlchemy 2.0 stopped accepting plain SQL strings in `Connection.execute()`. Raw SQL now has to be wrapped in `text()`. That's why `conn.execute("SELECT 1")` raised `ObjectNotExecutableError`.

**Change** (`db.py:1` and `db.py:8`):
```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

**How I checked:** SQLAlchemy isn't installed in this checkout's Python. I installed `sqlalchemy>=2.0` (which gave 2.1.10) into a throwaway virtualenv and ran `db.py` from a temporary directory, so the `app.db` it creates stayed out of the repo. I didn't test it in your `/srv/app/.venv` (Python 3.12), so I don't know your exact SQLAlchemy version there. Any 2.x release should behave the same.

This is the only `execute` call in the repo. The change is uncommitted.