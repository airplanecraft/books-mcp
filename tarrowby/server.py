"""Assembles the Tarrowby Couriers server (fictional): two tools over standard input and output.
Book: Chapter 6, section 6.4
Run: python -m tarrowby.server
"""
# Plumbing (K1 rule 3): the book says what it does in one sentence and does not print it.
from mcp.server import MCPServer

from tarrowby import booking, tools


def build() -> MCPServer:
    mcp = MCPServer("tarrowby")
    tools.register(mcp)
    booking.register(mcp)
    return mcp


if __name__ == "__main__":
    build().run()
