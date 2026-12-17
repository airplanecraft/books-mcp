"""The server of section 2.2 with one print() in the tool: stdout is no longer only protocol.
Book: Chapter 2, section 2.7
Run: python -m ch02.talk_raw envelope --server ch02.broken_print
"""
from mcp.server import MCPServer

mcp = MCPServer("brackenfold")

PLANTS = ["Lavender 'Hidcote'", "Rosemary", "Lavender 'Munstead'",
          "Fern, hart's-tongue"]


# region: broken
@mcp.tool()
def search_plants(query: str) -> list[str]:
    """Find plants in the Brackenfold catalogue whose name contains the query."""
    print("searching", query)  # wrong: stdout belongs to the protocol
    return [plant for plant in PLANTS if query.lower() in plant.lower()]
# endregion


if __name__ == "__main__":
    mcp.run()
