I fixed the crash in `db.py`. `ping()` now returns `1` on SQLAlchemy 2.1.10.

SQLAlchemy 2.x no longer accepts a plain string in `conn.execute()`. The change imports `text` and calls `conn.execute(text("SELECT 1"))`.

To check it, I installed `sqlalchemy>=2.0` in a throwaway venv outside the repo and called `db.ping()`. I didn't run it in `/srv/app/.venv`, which isn't on this machine. The repo's `requirements.txt` already says `sqlalchemy>=2.0`. The change is uncommitted.