I fixed the crash in `db.py`, but I couldn't run it to confirm. SQLAlchemy isn't installed in this environment, so `python3 db.py` fails on import.

SQLAlchemy 2.0 no longer accepts plain strings in `conn.execute()`. The change in `db.py` wraps the query in `text()`:

- **Import:** `from sqlalchemy import create_engine, text`
- **Query:** `conn.execute(text("SELECT 1"))`

I based this on the traceback in `error.log` (`ObjectNotExecutableError: Not an executable object: 'SELECT 1'`). Run `python db.py` in `/srv/app/.venv` to confirm it prints `1`.