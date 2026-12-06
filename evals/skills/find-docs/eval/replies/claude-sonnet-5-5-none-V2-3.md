I fixed the crash in `db.py`. SQLAlchemy 2.0 no longer accepts raw strings in `Connection.execute()`, so the query is now wrapped in `text()`:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

I ran `db.py` against SQLAlchemy 2.x in a temporary venv outside the repo, and it printed `1`. The run created an `app.db` file in the repo, which I deleted. The `AttributeError` in `error.log` came from the string being passed as a statement, and this change removes that cause.

I didn't test against the exact SQLAlchemy version or the Python 3.12 environment from `error.log`. My venv used Python 3.14 and whatever 2.x release pip chose.