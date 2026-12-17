"""Exercise 4.3: get_stock with a TypedDict output schema that the function does not fill in.
Book: Chapter 4, section 4.11
Run: python -m ch04.try_tools --server solutions.ch04_ex3
"""
from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from brackenfold.store import connect

mcp = MCPServer("exercise")


class Stock(TypedDict):
    sku: str
    units: dict[str, int]
    updated: str  # declared in the output schema, never filled in below


@mcp.tool()
def get_stock(sku: str) -> Stock:
    """Units of one plant on the shelf in each store."""
    with connect() as db:
        rows = db.execute("SELECT store, units FROM stock WHERE sku = ?",
                          (sku,)).fetchall()
    if not rows:
        raise ToolError(f"No plant with SKU {sku!r}. Use search_plants to find SKUs.")
    return {"sku": sku, "units": {row["store"]: row["units"] for row in rows}}


if __name__ == "__main__":
    mcp.run()
