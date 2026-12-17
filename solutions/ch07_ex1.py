"""Exercise 7.1: the confirmation names the total price; the same arguments still give the same words.
Book: Chapter 7, section 7.10
Run: python -m ch07.rounds accept --server solutions.ch07_ex1
"""
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver import Elicit, ElicitationResult, Resolve

from brackenfold import orders
from brackenfold.orders import Delivery
from brackenfold.store import connect


def ask_with_price(sku: str, store: str, quantity: int, customer: str,
                   order_key: str) -> Elicit[Delivery]:
    with connect() as db:  # the price from the shop's table: no clock, no live feed
        price = db.execute("SELECT price FROM plants WHERE sku = ?", (sku,)).fetchone()[0]
    return Elicit(f"Order {quantity} x {sku} from {store} for {customer} (order key"
                  f" {order_key}), {quantity * price:.2f} in total? Choose a delivery date.",
                  Delivery)


def place_order(sku: str, store: str, quantity: int, customer: str, order_key: str,
                answer: Annotated[ElicitationResult[Delivery], Resolve(ask_with_price)]) -> str:
    """Chapter 7's place_order, asked with the total price."""
    return orders.place_order(sku, store, quantity, customer, order_key, answer)


if __name__ == "__main__":
    mcp = MCPServer("brackenfold")
    mcp.add_tool(place_order)
    mcp.run()
