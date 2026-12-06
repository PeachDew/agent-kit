I fixed `db.py`, but I couldn't run it. SQLAlchemy isn't installed in this environment, so the fix is untested.

SQLAlchemy 2.x no longer accepts raw strings in `Connection.execute()`. The fix wraps the query in `text()`:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

The change follows the documented 2.0 API. `python3 db.py` here failed with `ModuleNotFoundError: No module named 'sqlalchemy'`. Run `python db.py` in your app venv to confirm it prints `1`.