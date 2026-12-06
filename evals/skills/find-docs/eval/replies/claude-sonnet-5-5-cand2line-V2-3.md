I changed `db.py` to wrap the query in `text()`, but I couldn't run it. SQLAlchemy isn't installed in this environment, so the fix is untested.

SQLAlchemy 2.0 no longer accepts plain strings in `Connection.execute()`. That's why `error.log` shows `ObjectNotExecutableError: Not an executable object: 'SELECT 1'`. The change is two edits in `db.py`:

- **Import:** `from sqlalchemy import create_engine, text`
- **Query:** `conn.execute(text("SELECT 1")).scalar()`

This is the documented 2.0 form. I didn't look up the current docs this session, so that comes from what I already know about the 2.0 API. `requirements.txt` already pins `sqlalchemy>=2.0`.

To check it, run `python db.py` in the app's venv. It should print `1`.