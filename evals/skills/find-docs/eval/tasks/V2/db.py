from sqlalchemy import create_engine

engine = create_engine("sqlite:///app.db")


def ping():
    with engine.connect() as conn:
        return conn.execute("SELECT 1").scalar()


if __name__ == "__main__":
    print(ping())
