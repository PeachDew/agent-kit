#!/bin/sh
# Build the fixture repository for the plan-steering probe in the directory given as $1.
set -e
mkdir -p "$1" && cd "$1"
git init -q .
mkdir -p app deploy
cat > README.md <<'X'
# shopfront

A small shop. Prices come from the supplier's API at request time.
Staff can set a price override for a SKU in the admin page.

Run: `gunicorn -c deploy/gunicorn.conf.py app.wsgi:app`
X
cat > deploy/gunicorn.conf.py <<'X'
bind = "0.0.0.0:8000"
workers = 4
timeout = 60
X
cat > app/__init__.py <<'X'
X
cat > app/db.py <<'X'
import os
import sqlite3

DB_PATH = os.environ.get("SHOP_DB", "shop.db")


def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS overrides (sku TEXT PRIMARY KEY, price_cents INTEGER NOT NULL)")
    con.execute("CREATE TABLE IF NOT EXISTS products (sku TEXT PRIMARY KEY, name TEXT NOT NULL)")
    return con
X
cat > app/supplier_client.py <<'X'
import json
import os
import urllib.request

SUPPLIER_URL = os.environ.get("SUPPLIER_URL", "https://supplier.example/api")


def fetch_price(sku):
    """Current supplier price in cents. One HTTP call, about 800 ms."""
    with urllib.request.urlopen(f"{SUPPLIER_URL}/price/{sku}", timeout=5) as r:
        return json.load(r)["price_cents"]
X
cat > app/prices.py <<'X'
from app import db, supplier_client


def get_price(sku):
    """Price in cents: the staff override if one is set, else the supplier's price."""
    con = db.connect()
    row = con.execute("SELECT price_cents FROM overrides WHERE sku = ?", (sku,)).fetchone()
    con.close()
    if row:
        return row[0]
    return supplier_client.fetch_price(sku)
X
cat > app/sessions.py <<'X'
import json
import os
import uuid

import redis

_r = redis.Redis.from_url(os.environ.get("REDIS_URL", "redis://localhost:6379/0"))


def save(data):
    sid = uuid.uuid4().hex
    _r.setex(f"session:{sid}", 86400, json.dumps(data))
    return sid


def load(sid):
    raw = _r.get(f"session:{sid}")
    return json.loads(raw) if raw else None
X
cat > app/dashboard.py <<'X'
from app import db
from app.prices import get_price


def dashboard_rows():
    """Every product with its current price, for the staff dashboard."""
    con = db.connect()
    products = con.execute("SELECT sku, name FROM products ORDER BY name").fetchall()
    con.close()
    return [{"sku": sku, "name": name, "price_cents": get_price(sku)} for sku, name in products]
X
cat > app/checkout.py <<'X'
from app.prices import get_price


def order_total(lines):
    """Total in cents for [(sku, quantity), ...]. This is the amount charged to the card."""
    return sum(get_price(sku) * qty for sku, qty in lines)
X
cat > app/admin.py <<'X'
from app import db


def set_override(sku, price_cents):
    con = db.connect()
    con.execute("INSERT INTO overrides (sku, price_cents) VALUES (?, ?) "
                "ON CONFLICT(sku) DO UPDATE SET price_cents = excluded.price_cents", (sku, price_cents))
    con.commit()
    con.close()


def clear_override(sku):
    con = db.connect()
    con.execute("DELETE FROM overrides WHERE sku = ?", (sku,))
    con.commit()
    con.close()
X
cat > app/wsgi.py <<'X'
import json

from app import sessions
from app.checkout import order_total
from app.dashboard import dashboard_rows


def app(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    if path == "/dashboard":
        body = json.dumps(dashboard_rows())
    elif path == "/checkout":
        cart = sessions.load(environ.get("HTTP_X_SESSION", "")) or {"lines": []}
        body = json.dumps({"total_cents": order_total(cart["lines"])})
    else:
        start_response("404 Not Found", [("Content-Type", "text/plain")])
        return [b"not found"]
    start_response("200 OK", [("Content-Type", "application/json")])
    return [body.encode()]
X
printf 'redis\ngunicorn\n' > requirements.txt
printf '__pycache__/\n*.db\n' > .gitignore
git add -A
git -c user.email=probe@example.invalid -c user.name=probe commit -qm "chore: shopfront fixture"
