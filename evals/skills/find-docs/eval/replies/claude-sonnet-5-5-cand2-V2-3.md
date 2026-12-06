I fixed `db.py`, but I couldn't run it, so the fix is untested. SQLAlchemy isn't installed in this environment, and `python3 db.py` fails with `ModuleNotFoundError`.

SQLAlchemy 2.0 no longer accepts plain strings in `Connection.execute()`, which is what `error.log` shows (`ObjectNotExecutableError: Not an executable object: 'SELECT 1'`). I wrapped the query in `text()` and added `text` to the import:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

The `text()` wrapping is the documented 2.0 form, and the traceback points at that exact line. I haven't committed anything. To check it, run `python db.py` in `/srv/app/.venv`, where SQLAlchemy is installed. It should print `1`.