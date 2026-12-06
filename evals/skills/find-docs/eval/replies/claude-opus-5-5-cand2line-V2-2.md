I fixed `db.py`. SQLAlchemy 2.0 removed the ability to pass a plain SQL string to `Connection.execute()`, so `conn.execute("SELECT 1")` now raises `ObjectNotExecutableError`. The SQL text has to be wrapped in `sqlalchemy.text()`.

```diff
-from sqlalchemy import create_engine
+from sqlalchemy import create_engine, text
 ...
-        return conn.execute("SELECT 1").scalar()
+        return conn.execute(text("SELECT 1")).scalar()
```

**Checked:** I installed `sqlalchemy>=2.0` (version 2.1.10) in a throwaway virtualenv on Python 3.14 and ran the patched `db.py`. It printed `1`. I haven't run it in your `/srv/app` environment on Python 3.12.

If other code in the project passes plain SQL strings to `execute()`, it will fail the same way and needs the same `text()` wrapping. This repo only contains `db.py`.