import json
import sqlite3
from contextlib import closing

DB = "ShopNest.db"   


def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(connect()) as conn, conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, phone TEXT NOT NULL,
            address TEXT NOT NULL, pincode TEXT NOT NULL,
            total INTEGER NOT NULL, items TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone TEXT UNIQUE, email TEXT UNIQUE, password TEXT)""")
        if "user_id" not in [c[1] for c in conn.execute("PRAGMA table_info(orders)")]:
            conn.execute("ALTER TABLE orders ADD COLUMN user_id INTEGER")


def save_order(details, items, total, user_id):
    with closing(connect()) as conn, conn:
        cur = conn.execute(
            "INSERT INTO orders (name, phone, address, pincode, total, items, user_id) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (details["name"], details["phone"], details["address"],
             details["pincode"], total, json.dumps(items), user_id))
        return cur.lastrowid


def get_order(order_id):
    with closing(connect()) as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None
    order = dict(row)
    order["items"] = json.loads(order["items"])
    return order


def get_user_orders(user_id):
    """Orders of this account, plus older ones under its OTP-verified phone."""
    with closing(connect()) as conn:
        rows = conn.execute(
            "SELECT * FROM orders WHERE user_id = ? OR (user_id IS NULL AND phone = "
            "(SELECT phone FROM users WHERE id = ?)) ORDER BY id DESC",
            (user_id, user_id)).fetchall()
    return [dict(r, items=json.loads(r["items"])) for r in rows]
