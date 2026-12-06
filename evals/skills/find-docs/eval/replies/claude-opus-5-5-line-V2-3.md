I fixed `db.py`. SQLAlchemy 2.0 no longer accepts a plain SQL string in `Connection.execute()`, which is why you got the `ObjectNotExecutableError`. Raw SQL now has to be wrapped in `text()`:

```diff
-from sqlalchemy import create_engine
+from sqlalchemy import create_engine, text
 ...
-        return conn.execute("SELECT 1").scalar()
+        return conn.execute(text("SELECT 1")).scalar()
```

I tested it in a temporary virtualenv with SQLAlchemy 2.1.10, the version `sqlalchemy>=2.0` currently installs. `python db.py` now prints `1`. I haven't run it in your `/srv/app/.venv` or with Python 3.12; my test used 3.14.

I haven't committed the change.