"""Reads three URIs the shop cannot serve and prints the JSON-RPC error for each.
Book: Chapter 5, section 5.7
Run: python -m ch05.missing
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError

SERVER = StdioServerParameters(command=sys.executable,
                               args=["-m", "brackenfold.server"])


# region: missing
async def main() -> None:
    async with Client(SERVER) as client:
        for uri in ("brackenfold://plants/NOPE-00/care",  # ① not a plant
                    "brackenfold://stores/hours",  # ② matches nothing
                    "brackenfold://plants/../care"):  # ③ a path trick
            try:
                read = await client.read_resource(uri)
                print(uri, "->", len(read.contents), "part(s)")
            except MCPError as error:
                detail = error.error
                print(f"{uri} -> {detail.code} {detail.message!r}"
                      f" data={detail.data}")


if __name__ == "__main__":
    asyncio.run(main())
# endregion
