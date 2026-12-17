"""Calls get_stock on the shop's server and on the naive one, and prints both kinds of result.
Book: Chapter 4, section 4.3
Run: python -m ch04.try_tools
"""
import asyncio
import json
import sys

from mcp import Client, StdioServerParameters

from common import REPO


# region: try-tools
async def show(server: str, sku: str) -> None:
    params = StdioServerParameters(command=sys.executable, cwd=REPO,
                                   args=["-m", server])
    async with Client(params) as client:
        result = await client.call_tool("get_stock", {"sku": sku})
    print(f"{server}: get_stock {sku}")
    print("  is error:", result.is_error)
    print("  structured:", result.structured_content)  # ① data, or None
    for block in result.content:
        print("  text:", json.dumps(block.text))  # ② \n shows the line breaks


async def main(servers: list[str]) -> None:
    for server in servers:
        await show(server, "LAV-HID")
# endregion


async def listing(server: str) -> None:
    """What tools/list says about each tool besides its name and description."""
    params = StdioServerParameters(command=sys.executable, cwd=REPO, args=["-m", server])
    async with Client(params) as client:
        listed = await client.list_tools()
    for tool in listed.tools:
        shape = tool.output_schema
        out = f"{shape['title']} {sorted(shape['properties'])}" if shape else None
        hints = tool.annotations.model_dump(by_alias=True, exclude_none=True) if tool.annotations else None
        print(f"{server}: {tool.name} | outputSchema: {out} | annotations: {hints}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--list"]:
        for name in ["brackenfold.server", "ch04.value_error"]:
            asyncio.run(listing(name))
        sys.exit()
    chosen = sys.argv[2:3] if sys.argv[1:2] == ["--server"] else []
    asyncio.run(main(chosen or ["brackenfold.server", "ch04.value_error"]))
