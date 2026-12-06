I changed `db.py` to wrap the query in `text()`, which should fix the crash. I couldn't run it, because SQLAlchemy isn't installed in this environment.

SQLAlchemy 2.x no longer accepts raw SQL strings in `conn.execute()`. That is what raised `ObjectNotExecutableError` in `error.log`. The edit is two lines:

```python
from sqlalchemy import create_engine, text
...
return conn.execute(text("SELECT 1")).scalar()
```

`text()` is the documented 2.x way to run raw SQL. It also works on 1.4, so the change doesn't depend on the bump. I did not check the SQLAlchemy docs this session.

To confirm, run `python db.py` in the app's venv. It should print `1`.