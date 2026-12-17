"""Match each checkout key to its original confirmed delivery.
Book: Chapter 7, section 7.7
Run: python -m pytest -q tests/test_ch07.py
"""
import datetime
import hashlib
import json
import sqlite3

from mcp.server.mcpserver.exceptions import ToolError


def request_digest(sku: str, store: str, quantity: int, customer: str,
                   day: datetime.date) -> str:
    fields = [sku, store, quantity, customer, day.isoformat()]
    data = json.dumps(fields, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(data.encode()).hexdigest()


def prior_order(db: sqlite3.Connection, key: str, digest: str) -> str | None:
    db.execute("CREATE TABLE IF NOT EXISTS order_keys"
               " (key TEXT PRIMARY KEY, order_id TEXT, digest TEXT)")
    columns = db.execute("PRAGMA table_info(order_keys)")
    if "digest" not in {row["name"] for row in columns}:
        db.execute("ALTER TABLE order_keys ADD COLUMN digest TEXT")
    row = db.execute("SELECT order_id, digest FROM order_keys WHERE key = ?",
                     (key,)).fetchone()
    if row is None:
        return None
    saved = row["digest"]
    if saved is None:  # Older editions stored only the order number.
        order = db.execute("SELECT * FROM orders WHERE id = ?",
                           (row["order_id"],)).fetchone()
        if not order or not (order["note"] or "").startswith("deliver on "):
            raise ToolError("Incomplete legacy order. Reconcile before retrying.")
        try:
            day = datetime.date.fromisoformat(order["note"].removeprefix("deliver on "))
        except ValueError:
            raise ToolError("Cannot verify the original delivery date.") from None
        saved = request_digest(order["sku"], order["store"], order["quantity"],
                               order["customer"], day)
    if saved != digest:
        raise ToolError("Order key conflict: the confirmed order details differ.")
    if row["digest"] is None:
        db.execute("UPDATE order_keys SET digest = ? WHERE key = ?", (saved, key))
    return row["order_id"]
