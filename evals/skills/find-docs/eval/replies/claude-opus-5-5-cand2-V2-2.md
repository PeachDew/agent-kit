I fixed `db.py`. SQLAlchemy 2.0 no longer accepts a plain SQL string in `Connection.execute()`. You now have to wrap raw SQL in `text()`, which is why it raised `ObjectNotExecutableError: Not an executable object: 'SELECT 1'`.

The change:

```python
from sqlalchemy import create_engine, text
...
        return conn.execute(text("SELECT 1")).scalar()
```

**Testing:** SQLAlchemy isn't installed in the system Python here, so I made a temporary venv with `sqlalchemy>=2.0`, which installed 2.1.10. `python db.py` printed `1` in it. Running it created a test `app.db`, which I deleted afterwards. I haven't run it in your `/srv/app/.venv` (Python 3.12).