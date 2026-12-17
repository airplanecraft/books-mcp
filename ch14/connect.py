"""List the tools and read a stock count from an installed shop, outside its source tree.
Book: Chapter 14, section 14.2
Run: python -m ch14.connect /absolute/path/to/brackenfold-mcp
"""
import asyncio
import os
import sys
import tempfile
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import get_default_environment


# region: connect-installed
async def inspect(command: str) -> None:
    with tempfile.TemporaryDirectory() as work:
        env = {**get_default_environment(), "BRACKENFOLD_DB": str(Path(work) / "shop.db")}
        if target := os.environ.get("BRACKENFOLD_INSTALLED_LIB"):
            env["PYTHONPATH"] = target
        start = StdioServerParameters(command=command, args=[], cwd=work, env=env)
        async with Client(start) as client:
            tools = await client.list_tools()
            stock = await client.call_tool("get_stock", {"sku": "ROS-OFF"})
            print("installed shop tools:", len(tools.tools))
            print("read stock:", stock.structured_content["units"])
            print("shop database created:", (Path(work) / "shop.db").is_file())
# endregion


if __name__ == "__main__":
    asyncio.run(inspect(sys.argv[1]))
