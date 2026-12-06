I fixed `db.py`: the raw SQL string is now wrapped in `text()`.

```python
from sqlalchemy import create_engine, text
...
        return conn.execute(text("SELECT 1")).scalar()
```

**Cause:** SQLAlchemy 2.0 removed the ability to pass a plain SQL string to `Connection.execute()`. Raw SQL now has to be wrapped in `text()`. Passing a plain string raises `ObjectNotExecutableError`, which is the error in `error.log`.

**Verified:** SQLAlchemy isn't installed in this environment, so I installed it in a temporary venv outside the repo. That pulled in SQLAlchemy 2.1.10, the version `requirements.txt` (`>=2.0`) resolves to today. With it, `python db.py` printed `1`. The test run created an `app.db` file, which I deleted. I didn't test on your server's exact setup in `/srv/app/.venv`.