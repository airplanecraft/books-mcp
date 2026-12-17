"""The first MCP server: one tool, search_plants, over standard input and output.
Book: Chapter 2, section 2.2
Run: python -m ch02.server
"""
# region: server
from mcp.server import MCPServer

mcp = MCPServer("brackenfold")  # ①

PLANTS = ["Lavender 'Hidcote'", "Rosemary", "Lavender 'Munstead'",
          "Fern, hart's-tongue"]


@mcp.tool()  # ②
def search_plants(query: str) -> list[str]:  # ③
    """Find plants in the Brackenfold catalogue whose name contains the query."""
    return [plant for plant in PLANTS if query.lower() in plant.lower()]


if __name__ == "__main__":
    mcp.run()  # ④
# endregion
