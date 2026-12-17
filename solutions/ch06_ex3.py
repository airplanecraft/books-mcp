"""Exercise 6.3: a third read-only tool on Tarrowby, and the name the host gives it.
Book: Chapter 6, section 6.10
Run: python -m solutions.ch06_ex3
"""
import asyncio

from mcp import Client

from host.servers import Toolbox
from tarrowby import server, tools


def list_zones() -> list[str]:  # the description is given below
    return sorted(tools.DATA["zones"])


async def main() -> None:
    courier = server.build()  # the server object itself: no process needed
    courier.add_tool(list_zones, annotations=tools.READ_ONLY, description=(
        "The postcode zones that Tarrowby Couriers delivers to."))
    toolbox = Toolbox()
    async with Client(courier) as client:
        await toolbox.add("tarrowby", client)
        print("tools:", ", ".join(toolbox.routes))
        print(await toolbox.call("tarrowby__list_zones", {}))


if __name__ == "__main__":
    asyncio.run(main())
