I fixed `db.py`. SQLAlchemy 2.0 no longer accepts a plain SQL string in `Connection.execute()`. Raw SQL now has to be wrapped in `text()`, and a bare string raises `ObjectNotExecutableError`, which is the error in `error.log`.

The change, in `db.py`:

```diff
-from sqlalchemy import create_engine
+from sqlalchemy import create_engine, text
 ...
-        return conn.execute("SELECT 1").scalar()
+        return conn.execute(text("SELECT 1")).scalar()
```

I tested it in a fresh virtualenv from `requirements.txt` (`sqlalchemy>=2.0`, which installed 2.1.10). `python db.py` now prints `1`. I ran it from a temporary directory so it wouldn't create `app.db` in the repo. That test used Python 3.14; your server log shows Python 3.12, which I didn't try.

`ping()` is the only query in the repo, so nothing else needed changing.