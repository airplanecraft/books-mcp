"""Exercise 7.2: after a decline, place_order names other plants of the same kind.
Book: Chapter 7, section 7.10
Run: python -m ch07.rounds decline --server solutions.ch07_ex2
"""
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver import AcceptedElicitation, ElicitationResult, Resolve

from brackenfold import orders
from brackenfold.orders import Delivery, ask_to_confirm
from brackenfold.tools import get_stock, search_plants


def place_order(sku: str, store: str, quantity: int, customer: str, order_key: str,
                answer: Annotated[ElicitationResult[Delivery], Resolve(ask_to_confirm)]) -> str:
    """Chapter 7's place_order; a decline also gets two other choices."""
    text = orders.place_order(sku, store, quantity, customer, order_key, answer)
    if isinstance(answer, AcceptedElicitation):
        return text
    kind = get_stock(sku)["name"].split()[0]  # "Lavender 'Hidcote'" -> "Lavender"
    others = [p["name"] for p in search_plants(kind) if p["sku"] != sku][:2]
    return f"{text} Other choices: {', '.join(others) or 'none'}."


if __name__ == "__main__":
    mcp = MCPServer("brackenfold")
    mcp.add_tool(place_order)
    mcp.run()
