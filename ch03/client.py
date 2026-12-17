"""A client of our own: starts the chapter 2 server, lists its tools and calls one.
Book: Chapter 3, section 3.3
Run: python -m ch03.client
"""
# region: client
import asyncio
import sys

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,  # ①
                               args=["-m", "ch02.server"])


async def main() -> None:
    async with Client(SERVER) as client:  # ②
        print("protocol version:", client.protocol_version)
        listed = await client.list_tools()  # ③
        for tool in listed.tools:
            print("tool:", tool.name, "|", tool.description)
        result = await client.call_tool("search_plants", {"query": "lav"})  # ④
        print("is error:", result.is_error)
        print("structured:", result.structured_content)
        for block in result.content:
            print("text:", block.text)


if __name__ == "__main__":
    asyncio.run(main())
# endregion
