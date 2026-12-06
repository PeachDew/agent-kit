I fixed `db.py`, but I couldn't run it. SQLAlchemy isn't installed in this environment.

SQLAlchemy 2.x no longer accepts a plain string in `Connection.execute()`, which is the `ObjectNotExecutableError` in `error.log`. In `db.py`, I imported `text` and changed the call to `conn.execute(text("SELECT 1"))`. `requirements.txt` already pins `sqlalchemy>=2.0`, so I left it alone.

The change follows the SQLAlchemy 2.x API and the error message, but I haven't confirmed it by running `python db.py`. Install the requirements and run it to check.