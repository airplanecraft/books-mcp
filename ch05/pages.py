"""Checks paged lists by running them: the shop's server, then a server that pages.
Book: Chapter 5, section 5.7
Run: python -m ch05.pages
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

SHOP = StdioServerParameters(command=sys.executable,
                             args=["-m", "brackenfold.server"])
PAGED = StdioServerParameters(command=sys.executable,
                              args=["-m", "ch05.paged_server"])


# region: pages
async def main() -> None:
    async with Client(SHOP) as client:
        for cursor in (None, "a-cursor-we-made-up"):  # ①
            listed = await client.list_resources(cursor=cursor)
            print(f"shop, cursor {cursor!r}: {len(listed.resources)}"
                  f" resources, next cursor {listed.next_cursor!r}")
    async with Client(PAGED) as client:
        listed = await client.list_resources()  # ② one call, one page
        first = [resource.name for resource in listed.resources]
        print("paged, one call:", first,
              "next cursor", repr(listed.next_cursor))
        names, cursor, calls = [], None, 0
        while True:  # ③ the loop is yours to write
            listed = await client.list_resources(cursor=cursor)
            calls += 1
            names += [resource.name for resource in listed.resources]
            cursor = listed.next_cursor
            if cursor is None:
                break
        print(f"paged, looped: {len(names)} resources in {calls} calls")


if __name__ == "__main__":
    asyncio.run(main())
# endregion
