"""The shop's order tools, reserve_item and get_order, and register() to put them on a server.
Book: Chapter 4, section 4.1
Run: python -m ch04.try_tools
"""
import sqlite3
from typing import Literal, TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from brackenfold.store import connect
from brackenfold.tools import READ_ONLY

Store = Literal["Harlow Road", "Millbeck"]


# region: reserve-item
class Order(TypedDict):
    order_id: str
    customer: str
    sku: str
    quantity: int
    store: str
    status: str  # reserved, paid, out for delivery, delivered, collected
    note: str


def reserve_item(sku: str, store: Store, quantity: int,
                 customer: str) -> Order:
    """Hold plants on one store's shelf for a customer; a new order."""
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        return reserve_in(db, sku, store, quantity, customer)


def reserve_in(db: sqlite3.Connection, sku: str, store: Store,
               quantity: int, customer: str) -> Order:
    """Reserve stock inside the caller's write transaction."""
    shelf = db.execute("SELECT units FROM stock WHERE sku = ? AND store = ?",
                       (sku, store)).fetchone()
    if shelf is None:
        raise ToolError(f"No plant with SKU {sku!r}. "
                        "Use search_plants to find SKUs.")
    if not 1 <= quantity <= shelf["units"]:
        raise ToolError(f"Only {shelf['units']} of {sku} at {store}; "
                        f"cannot reserve {quantity}.")
    last = db.execute("SELECT MAX(CAST(SUBSTR(id, 3) AS INTEGER))"
                      " FROM orders").fetchone()[0]  # O-1008 -> 1008
    order = Order(order_id=f"O-{last + 1}", customer=customer,
                  sku=sku, quantity=quantity, store=store,
                  status="reserved", note="")
    db.execute("INSERT INTO orders VALUES (:order_id, :customer, :sku,"
               " :quantity, :store, :status, :note)", order)
    db.execute("UPDATE stock SET units = units - ? WHERE sku = ?"
               " AND store = ?", (quantity, sku, store))
    return order
# endregion


# region: get-order
def get_order(order_id: str) -> Order:
    """One existing order, by its number."""
    with connect() as db:
        row = db.execute("SELECT * FROM orders WHERE id = ?",
                         (order_id,)).fetchone()
    if row is None:
        raise ToolError(f"No order {order_id!r}. "
                        "Order numbers look like O-1001.")
    return Order(order_id=row["id"], customer=row["customer"], sku=row["sku"],
                 quantity=row["quantity"], store=row["store"],
                 status=row["status"], note=row["note"])
# endregion


# region: register-orders
WRITES = ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                         idempotentHint=False, openWorldHint=False)


def register(mcp: MCPServer, descriptions: dict[str, str]) -> None:
    """Put the two order tools on the server."""
    mcp.add_tool(reserve_item, description=descriptions["reserve_item"],
                 annotations=WRITES)  # ② the one tool that changes data
    mcp.add_tool(get_order, description=descriptions["get_order"],
                 annotations=READ_ONLY)
# endregion
