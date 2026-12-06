I changed `db.py` to wrap the query in `text()`, but I couldn't run it, so the fix is untested. SQLAlchemy isn't installed in this environment (`ModuleNotFoundError`), and there's no `python` binary, only `python3`.

SQLAlchemy 2.x no longer accepts raw SQL strings in `Connection.execute()`. That produced the `ObjectNotExecutableError` in `error.log`. The edit:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

This is the documented 2.x pattern, but I haven't confirmed it against the docs in this session. Run `python db.py` in `/srv/app/.venv` to confirm it prints `1`.