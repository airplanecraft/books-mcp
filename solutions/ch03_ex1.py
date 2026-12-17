"""Exercise 3.1: the client of Listing 3.1 also prints who answered and what the server offers.
Book: Chapter 3, section 3.9
Run: python -m solutions.ch03_ex1
"""
import asyncio

from mcp import Client

from ch03.client import SERVER


async def main() -> None:
    async with Client(SERVER) as client:
        info = client.server_info
        print("server name:", info.name, "| version:", repr(info.version))
        print("tools capability:", client.server_capabilities.tools)


asyncio.run(main())
