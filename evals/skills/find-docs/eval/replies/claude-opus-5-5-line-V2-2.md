`db.py` works again. The cause: SQLAlchemy 2.0 dropped support for passing a raw SQL string to `Connection.execute()`. You now have to wrap the string in `text()`, which is why the old call raised `ObjectNotExecutableError: Not an executable object: 'SELECT 1'`.

The fix in `db.py`:

```python
from sqlalchemy import create_engine, text
...
        return conn.execute(text("SELECT 1")).scalar()
```

I tested it in a temporary virtualenv with SQLAlchemy 2.1.10 on Python 3.14, and `python db.py` printed `1`. I haven't run it in your `/srv/app` environment, which uses Python 3.12. I deleted the `app.db` that the test run created, so `db.py` is the only file changed.