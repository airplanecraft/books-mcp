"""Exercise 2.4: the server of section 2.2 with a log line on standard error, where logs belong.
Book: Chapter 2, section 2.9
Run: python -m ch02.talk_raw envelope --server solutions.ch02_ex4
"""
import sys

from mcp.server import MCPServer

mcp = MCPServer("brackenfold")

PLANTS = ["Lavender 'Hidcote'", "Rosemary", "Lavender 'Munstead'",
          "Fern, hart's-tongue"]


@mcp.tool()
def search_plants(query: str) -> list[str]:
    """Find plants in the Brackenfold catalogue whose name contains the query."""
    print("searching", query, file=sys.stderr)  # stderr: never read as protocol
    return [plant for plant in PLANTS if query.lower() in plant.lower()]


if __name__ == "__main__":
    mcp.run()
