"""Connect a signed-in shop client and a courier subprocess to one host.
Book: Chapter 15, section 15.4
Run: python -m ch15.connected
"""
import asyncio
import os
import re
import sys
from contextlib import AsyncExitStack

import httpx2
from mcp import Client, StdioServerParameters
from mcp.client.stdio import get_default_environment
from mcp.client.streamable_http import streamable_http_client

from authserver.person import sign_in
from ch15.handoff import customer
from host.oauth import provider
from host.servers import Toolbox

URL = "http://127.0.0.1:8765/mcp"


# region: mixed
async def shop_client(stack, person):
    session = httpx2.AsyncClient(auth=provider(URL, lambda url: sign_in(url, person)))
    await stack.enter_async_context(session)
    client = Client(streamable_http_client(URL, http_client=session),
                    elicitation_callback=customer)
    return await stack.enter_async_context(client)


async def combined(stack):
    box = Toolbox()
    await box.add("brackenfold", await shop_client(stack, "alice"))
    env = get_default_environment()
    if path := os.environ.get("TARROWBY_DB"):
        env["TARROWBY_DB"] = path
    process = StdioServerParameters(command=sys.executable, args=["-m", "tarrowby.server"], env=env)
    courier = Client(process, elicitation_callback=customer)
    await box.add("tarrowby", await stack.enter_async_context(courier))
    return box
# endregion


async def main():
    async with AsyncExitStack() as stack:
        box = await combined(stack)
        print("connected routes:", len(box.routes))
        result = await box.call("brackenfold__place_order", {
            "sku": "ROS-OFF", "quantity": 1, "store": "Millbeck",
            "customer": "Edie Kettering", "order_key": "EK-CAPSTONE"})
        order = re.search(r"\bO-\d+\b", result)
        if not order:
            raise ValueError("Shop returned no order number")
        print("customer order:", order.group())
        print(await box.call("tarrowby__schedule_delivery", {
            "shop_order": order.group(), "parcels": 1, "postcode": "BK2"}))
        staff = await shop_client(stack, "sam")
        updated = await staff.call_tool("update_stock", {"sku": "ROS-OFF", "store": "Harlow Road", "units": 24})
        if updated.is_error:
            raise ValueError("Staff update failed")
        read = await staff.call_tool("get_stock", {"sku": "ROS-OFF"})
        print("staff read back:", read.structured_content["units"]["Harlow Road"])


if __name__ == "__main__":
    asyncio.run(main())
