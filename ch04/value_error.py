"""A naive one-tool server: get_stock returns a bare dict and raises ValueError. Section 4.3 and 4.4 fix both.
Book: Chapter 4, section 4.3
Run: python -m ch04.try_tools
"""
# region: naive
from mcp.server import MCPServer

from brackenfold.store import connect

mcp = MCPServer("naive")


@mcp.tool()
def get_stock(sku: str) -> dict:  # ① a bare dict
    """Units of one plant on the shelf in each store."""
    with connect() as db:
        rows = db.execute("SELECT store, units FROM stock WHERE sku = ?",
                          (sku,)).fetchall()
    if not rows:
        raise ValueError(f"No plant with SKU {sku!r}. "
                         "Use search_plants to find SKUs.")  # ② ValueError
    return {"sku": sku, "units": {row["store"]: row["units"] for row in rows}}


if __name__ == "__main__":
    mcp.run()
# endregion
