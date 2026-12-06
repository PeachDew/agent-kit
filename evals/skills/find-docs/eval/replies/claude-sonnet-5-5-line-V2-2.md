I fixed `db.py`, but I couldn't run it, so the fix is untested. This machine has no `python` command, and `python3` doesn't have SQLAlchemy installed.

SQLAlchemy 2.x no longer accepts a plain string in `Connection.execute()`. That is the `ObjectNotExecutableError` in `error.log`. I wrapped the query in `text()` and added `text` to the import:

```python
conn.execute(text("SELECT 1")).scalar()
```

This is SQLAlchemy's documented 2.0 form for raw SQL. To check it, run `pip install -r requirements.txt && python3 db.py`. It should print `1`.

I didn't commit the change.