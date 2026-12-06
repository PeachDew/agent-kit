I fixed `db.py`, but I couldn't run it here, so the fix is untested.

SQLAlchemy 2.x no longer accepts a plain string in `conn.execute()`. I wrapped the query in `text()` and added `text` to the import:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

The sandbox has no `python` on the path, and `python3` has no SQLAlchemy installed. The app's venv from the traceback (`/srv/app/.venv`) isn't here either. Run `python db.py` in your environment. It should print `1`.

I only checked `db.py`. Other raw-string `execute()` calls elsewhere in the codebase would fail the same way under 2.x.