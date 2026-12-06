I fixed `db.py`, and it now runs without the error: `python db.py` prints `1`.

**Cause:** SQLAlchemy 2.0 stopped accepting raw SQL strings in `Connection.execute()`. They have to be wrapped in `text()`. Your `requirements.txt` pins `sqlalchemy>=2.0`, so `conn.execute("SELECT 1")` now raises `ObjectNotExecutableError`.

**Fix** (`db.py:1` and `db.py:8`):
```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

SQLAlchemy isn't installed in the system Python here, so I tested in a throwaway venv with SQLAlchemy 2.1.10, the version `sqlalchemy>=2.0` installed today. I didn't test in your `/srv/app/.venv`, so I don't know which exact 2.x version you run. The test run created an `app.db` file, which I deleted afterwards.