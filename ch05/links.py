"""Calls search_plants, prints its blocks, and follows the links it returns.
Book: Chapter 5, section 5.4
Run: python -m ch05.links
"""
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable,
                               args=["-m", "brackenfold.server"])


# region: follow-links
async def main() -> None:
    async with Client(SERVER) as client:
        listed = await client.list_resources()
        in_list = {str(resource.uri) for resource in listed.resources}
        result = await client.call_tool("search_plants", {"query": "fern"})
        links = [block for block in result.content
                 if block.type == "resource_link"]
        kinds = [block.type for block in result.content]
        print(f"{len(kinds)} blocks:", ", ".join(kinds[:4]), "...")
        print(json.dumps(links[0].model_dump(by_alias=True,  # ① as sent
                                             exclude_none=True)))
        for link in links:
            read = await client.read_resource(str(link.uri))  # ② follow
            lines = read.contents[0].text.splitlines()
            listed_here = str(link.uri) in in_list  # ③
            print(f"{link.name}: listed {listed_here}; {lines[-1]}")


if __name__ == "__main__":
    asyncio.run(main())
# endregion
