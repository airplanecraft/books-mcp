"""Exercise 2.1: search_plants with a second parameter; tools/list shows the new input schema.
Book: Chapter 2, section 2.9
Run: python -m ch02.talk_raw envelope --server solutions.ch02_ex1
"""
from mcp.server import MCPServer

mcp = MCPServer("brackenfold")

PLANTS = ["Lavender 'Hidcote'", "Rosemary", "Lavender 'Munstead'",
          "Fern, hart's-tongue"]


@mcp.tool()
def search_plants(query: str, limit: int = 1) -> list[str]:
    """Find plants in the Brackenfold catalogue whose name contains the query."""
    found = [plant for plant in PLANTS if query.lower() in plant.lower()]
    return found[:limit]


if __name__ == "__main__":
    mcp.run()
