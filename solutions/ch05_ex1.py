"""Exercise 5.1: the shop's server plus a fixed resource with the stores' opening hours.
Book: Chapter 5, section 5.10
Run: python -m solutions.ch05_ex1
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

from brackenfold.server import build

HOURS = """# Opening hours (fictional)

- Harlow Road: Monday to Saturday, 9:00 to 17:30.
- Millbeck: Tuesday to Sunday, 10:00 to 16:00.
"""


def opening_hours() -> str:
    """When the two stores are open."""
    return HOURS


async def check() -> None:
    server = StdioServerParameters(command=sys.executable,
                               args=["-m", "solutions.ch05_ex1", "--serve"])
    async with Client(server) as client:
        listed = await client.list_resources()
        print("resources:", len(listed.resources))
        read = await client.read_resource("brackenfold://stores/hours")
        print(read.contents[0].text.strip())


if __name__ == "__main__":
    if "--serve" in sys.argv:
        mcp = build()
        mcp.resource("brackenfold://stores/hours", name="hours",
                     title="Opening hours", mime_type="text/markdown")(opening_hours)
        mcp.run()
    else:
        asyncio.run(check())
