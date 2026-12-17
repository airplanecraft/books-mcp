"""Exercise 8.1: give up on export_orders with a timeout instead of a cancel scope.
Book: Chapter 8, section 8.9
Run: python -m solutions.ch08_ex1
"""
import asyncio

from mcp import Client
from mcp.shared.exceptions import MCPError

from brackenfold import seed, store
from ch08.session import server


async def main() -> None:
    seed.build(store.DB)
    async with Client(server(tap=False)) as client:
        try:
            await client.call_tool("export_orders", {}, read_timeout_seconds=2.5)
        except MCPError as error:  # the timeout ends the wait with an error
            print(f"MCPError {error.error.code} {error.error.message!r}")
        found = await client.call_tool("search_plants", {"query": "sage"})
        print("same connection:", found.structured_content["result"][0]["name"])


asyncio.run(main())
