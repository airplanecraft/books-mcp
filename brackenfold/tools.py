"""The shop's catalogue tools, search_plants and get_stock, and register() to put them on a server.
Book: Chapter 4, section 4.1
Run: python -m ch04.try_tools
"""
from typing import Literal, TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from brackenfold.store import connect

Sun = Literal["full sun", "partial shade", "full shade"]


# region: shapes
class Plant(TypedDict):
    sku: str
    name: str
    sun: str
    price: float


class Stock(TypedDict):
    sku: str
    name: str
    units: dict[str, int]  # store name -> plants on the shelf
# endregion


# region: search-plants
def search_plants(query: str = "", sun: Sun | None = None,
                  limit: int = 5) -> list[Plant]:
    """Plants whose name contains query, optionally with these sun needs."""
    with connect() as db:
        found = db.execute(
            "SELECT * FROM plants WHERE name LIKE ? AND sun LIKE ?"
            " ORDER BY name LIMIT ?", (f"%{query}%", sun or "%", limit))
        return [Plant(**row) for row in found]
# endregion


# region: get-stock
def get_stock(sku: str) -> Stock:
    """Units of one plant on the shelf in each store."""
    with connect() as db:
        plant = db.execute("SELECT name FROM plants WHERE sku = ?",
                           (sku,)).fetchone()
        if plant is None:  # ① a failure the caller can fix
            raise ToolError(f"No plant with SKU {sku!r}. "
                            "Use search_plants to find SKUs.")
        shelves = db.execute("SELECT store, units FROM stock WHERE sku = ?",
                             (sku,))
        units = {row["store"]: row["units"] for row in shelves}
    return Stock(sku=sku, name=plant["name"], units=units)  # ②
# endregion


# region: register-tools
READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)


def register(mcp: MCPServer, descriptions: dict[str, str]) -> None:
    """Put the two catalogue tools on the server."""
    for tool in (search_plants, get_stock):
        mcp.add_tool(tool, description=descriptions[tool.__name__],
                     annotations=READ_ONLY)  # ① hints for the host
# endregion
