"""Exercise 3.3: pin mode to "2026-07-28", go through the tap, and see what the client skipped.
Book: Chapter 3, section 3.9
Run: python -m solutions.ch03_ex3
"""
import asyncio

from mcp import Client

from ch03.tap import LOG
from ch03.two_eras import TAPPED


async def main() -> None:
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text("")
    async with Client(TAPPED, mode="2026-07-28") as client:
        print("protocol version:", client.protocol_version)
        print("server info:", client.server_info)
        print("tools capability:", client.server_capabilities.tools)
        listed = await client.list_tools()
        print("tools:", [tool.name for tool in listed.tools])
    lines = LOG.read_text().splitlines()
    print("lines on the wire:", len(lines))
    for line in lines:
        print("  ", line[:60])


asyncio.run(main())
