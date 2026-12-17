"""Assembles the Brackenfold server: the tools of the chapter, their descriptions, standard input and output.
Book: Chapter 4, section 4.1
Run: python -m brackenfold.server
"""
# Plumbing (K1 rule 3): each chapter changes this file to hook up its tools; the book
# says what it does in one sentence and does not print it.
import argparse
import logging
import os
from pathlib import Path

import yaml
from mcp.server import MCPServer
from mcp.server.mcpserver import RequestStateSecurity

from brackenfold import (exports, links, orders, ownership, prompts,
                         resources, sanitize, staff, store, tools)

# chapter 12: BRACKENFOLD_DESCRIPTIONS=ch04/descriptions_v1.yaml turns the contract test red
DESCRIPTIONS = Path(os.environ.get("BRACKENFOLD_DESCRIPTIONS",
                                   Path(__file__).resolve().parent / "descriptions.yaml"))


def build(descriptions: Path = DESCRIPTIONS,
          security: RequestStateSecurity | None = None, **auth) -> MCPServer:
    """The server with its tools (nine from chapter 10), the care notes and the seasonal plan."""
    text = yaml.safe_load(descriptions.read_text(encoding="utf-8"))
    # The SDK keeps the first tool registered under a name: chapter 5's search_plants
    # (with links) goes first, so tools.register() adds only get_stock and the order
    # of the tool list stays as in chapter 4.
    mcp = MCPServer("brackenfold", warn_on_duplicate_tools=False,
                    request_state_security=security or orders.state_security(),
                    lifespan=store.lifespan,  # chapter 8: one database for the server's life
                    **auth)  # chapter 10: token_verifier and auth (brackenfold/auth.py)
    links.register(mcp, text)
    tools.register(mcp, text)
    sanitize.register(mcp, text)  # chapter 11: chapter 4's order tools, get_order cleans
    orders.register(mcp)  # chapter 7: place_order asks the customer
    ownership.register(mcp)
    exports.register(mcp)  # chapter 8: progress and cancelling
    # chapter 9: brackenfold/http.py runs this same server over HTTP
    staff.register(mcp)  # chapter 10: update_stock, for staff (brackenfold/scopes.py)
    resources.register(mcp)
    prompts.register(mcp)
    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="The Brackenfold MCP server (stdio).")
    parser.add_argument("--descriptions", type=Path, default=DESCRIPTIONS,
                        help="a YAML file of tool descriptions (chapter 4 swaps in ch04/descriptions_v1.yaml)")
    logging.basicConfig(level=os.environ.get("BRACKENFOLD_LOG_LEVEL", "WARNING"))  # ch08: DEBUG
    build(parser.parse_args().descriptions).run()


if __name__ == "__main__":
    main()
