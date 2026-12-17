"""place_order: an order for delivery that asks the customer to confirm first, by elicitation.
Book: Chapter 7, section 7.4
Run: python -m ch07.rounds accept
"""
import datetime
import os
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver import (AcceptedElicitation, Elicit, ElicitationResult,
                                  RequestStateSecurity, Resolve)
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel

from brackenfold.reservations import Store, reserve_item
from brackenfold.store import connect


# region: delivery-form
class Delivery(BaseModel):
    """The form the customer fills in: the day the plants should arrive."""
    deliver_on: datetime.date


def ask_to_confirm(sku: str, store: Store, quantity: int, customer: str,
                   order_key: str) -> Elicit[Delivery]:
    """The question; the same arguments always give the same words."""
    return Elicit(f"Order {quantity} x {sku} from {store} for {customer}"
                  f" (order key {order_key})? Choose a delivery date.",
                  Delivery)
# endregion


# region: place-order
def place_order(sku: str, store: Store, quantity: int, customer: str,
                order_key: str,
                answer: Annotated[ElicitationResult[Delivery],
                                  Resolve(ask_to_confirm)]) -> str:  # ①
    """Order plants for delivery, once the customer has confirmed."""
    if not isinstance(answer, AcceptedElicitation):  # ② decline or cancel
        return f"No order placed: the customer chose {answer.action}."
    with connect() as db:  # ③ claim the order key, once
        db.execute("CREATE TABLE IF NOT EXISTS order_keys"
                   " (key TEXT PRIMARY KEY, order_id TEXT)")
        claimed = db.execute("INSERT OR IGNORE INTO order_keys VALUES (?, '')",
                             (order_key,)).rowcount
        earlier = db.execute("SELECT order_id FROM order_keys WHERE key = ?",
                             (order_key,)).fetchone()[0]
    if not claimed:
        return f"Already placed: order key {order_key} is order {earlier}."
    try:
        order = reserve_item(sku, store, quantity, customer)  # ④ chapter 4
    except ToolError:
        with connect() as db:  # no order: free the key again
            db.execute("DELETE FROM order_keys WHERE key = ?", (order_key,))
        raise
    day = answer.data.deliver_on
    with connect() as db:
        db.execute("UPDATE orders SET status = 'ordered', note = ? WHERE id = ?",
                   (f"deliver on {day}", order["order_id"]))
        db.execute("UPDATE order_keys SET order_id = ? WHERE key = ?",
                   (order["order_id"], order_key))
    return (f"Order {order['order_id']} placed: {quantity} x {sku} from {store},"
            f" delivery on {day}.")
# endregion


# region: state-security
def state_security() -> RequestStateSecurity | None:
    """None keeps the SDK's default; BRACKENFOLD_STATE_TTL=1 means 1 second."""
    ttl = os.environ.get("BRACKENFOLD_STATE_TTL")  # unset or empty: default
    return RequestStateSecurity.ephemeral(ttl=float(ttl)) if ttl else None
# endregion


# region: register-place-order
DESCRIPTION = (
    "Order plants of one SKU from one Brackenfold store for home delivery."
    " Before anything happens the customer is asked to confirm and to choose"
    " a delivery date. order_key is a new short string you make up for each"
    " new order, such as the customer's initials and a number; send the same"
    " key again only to retry the same order. To hold plants for collection"
    " instead, use reserve_item.")  # ⑤ what the model reads
ORDERS = ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                         idempotentHint=True, openWorldHint=False)  # ⑥


def register(mcp: MCPServer) -> None:
    """Put place_order on the server: it writes, and the same key orders once."""
    mcp.add_tool(place_order, description=DESCRIPTION, annotations=ORDERS)
# endregion
