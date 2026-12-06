I fixed `db.py`, and it now prints `1` instead of crashing.

**Cause:** SQLAlchemy 2.0 dropped support for passing a plain SQL string to `Connection.execute()`. Raw SQL now has to be wrapped in `text()`, which is why you got `ObjectNotExecutableError: Not an executable object: 'SELECT 1'`.

**Change:** `db.py` now imports `text`, and `ping()` calls `conn.execute(text("SELECT 1"))`.

**Checked:** I ran the fixed file in a throwaway virtualenv with SQLAlchemy 2.1.10, the version `pip` installs for your `sqlalchemy>=2.0` requirement. That ran on Python 3.14; I didn't run it on your server's Python 3.12, but this fix doesn't depend on the Python version.

I haven't committed the change. If other files run raw SQL strings through `execute()`, they'll fail the same way, but there aren't any in this repo.