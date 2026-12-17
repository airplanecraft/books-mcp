"""Assembles the Brackenfold server: the tools of the chapter, their descriptions, standard input and output.
Book: Chapter 4, section 4.1
Run: python -m brackenfold.server
"""
# Plumbing (K1 rule 3): each chapter changes this file to hook up its tools; the book
# says what it does in one sentence and does not print it.
import argparse
from pathlib import Path

import yaml
from mcp.server import MCPServer

from brackenfold import links, orders, prompts, reservations, resources, tools

DESCRIPTIONS = Path(__file__).resolve().parent / "descriptions.yaml"


def build(descriptions: Path = DESCRIPTIONS) -> MCPServer:
    """The server with its tools (five from chapter 7), the care notes and the seasonal plan."""
    text = yaml.safe_load(descriptions.read_text(encoding="utf-8"))
    # The SDK keeps the first tool registered under a name: chapter 5's search_plants
    # (with links) goes first, so tools.register() adds only get_stock and the order
    # of the tool list stays as in chapter 4.
    mcp = MCPServer("brackenfold", warn_on_duplicate_tools=False,
                    request_state_security=orders.state_security())
    links.register(mcp, text)
    tools.register(mcp, text)
    reservations.register(mcp, text)
    orders.register(mcp)  # chapter 7: place_order asks the customer
    resources.register(mcp)
    prompts.register(mcp)
    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="The Brackenfold MCP server (stdio).")
    parser.add_argument("--descriptions", type=Path, default=DESCRIPTIONS,
                        help="a YAML file of tool descriptions (chapter 4 swaps in ch04/descriptions_v1.yaml)")
    build(parser.parse_args().descriptions).run()


if __name__ == "__main__":
    main()
