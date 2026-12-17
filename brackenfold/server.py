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

from brackenfold import reservations, tools

DESCRIPTIONS = Path(__file__).resolve().parent / "descriptions.yaml"


def build(descriptions: Path = DESCRIPTIONS) -> MCPServer:
    """The server with chapter 4's four tools, described by the given file."""
    text = yaml.safe_load(descriptions.read_text(encoding="utf-8"))
    mcp = MCPServer("brackenfold")
    tools.register(mcp, text)
    reservations.register(mcp, text)
    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="The Brackenfold MCP server (stdio).")
    parser.add_argument("--descriptions", type=Path, default=DESCRIPTIONS,
                        help="a YAML file of tool descriptions (chapter 4 swaps in ch04/descriptions_v1.yaml)")
    build(parser.parse_args().descriptions).run()


if __name__ == "__main__":
    main()
