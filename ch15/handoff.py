"""Send a shop order and a confirmed courier collection through separate MCP clients.
Book: Chapter 15, section 15.4
Run: python -m ch15.handoff
"""
import asyncio
import re
import tempfile
from uuid import uuid4
from contextlib import AsyncExitStack
from pathlib import Path

from mcp import Client
from mcp.types import ElicitResult

from brackenfold import store
from brackenfold.server import build as shop
from host.servers import Toolbox
from tarrowby.server import build as courier


async def customer(context, params):
    field = next(iter(params.requested_schema["properties"]))
    return ElicitResult(action="accept", content={field: "2026-12-24"})


async def decline(context, params):
    return ElicitResult(action="decline")


# region: route
async def route(stack, ask):
    box = Toolbox()
    for name, server in [("brackenfold", shop()), ("tarrowby", courier())]:
        client = await stack.enter_async_context(Client(server, elicitation_callback=ask))
        await box.add(name, client, prefix=True)
    return box
# endregion


# region: handoff
async def run():
    async with AsyncExitStack() as stack:
        box = await route(stack, customer)
        print("tools across both servers:", len(box.routes))
        checkout_key = uuid4().hex  # one new checkout, reuse for its retries
        order = await box.clients["brackenfold"].call_tool("place_order", {
            "sku": "ROS-OFF", "store": "Millbeck", "quantity": 1,
            "customer": "Edie Kettering", "order_key": checkout_key})
        text = order.content[0].text
        number = re.search(r"\bO-\d+\b", text)
        if order.is_error or not number:
            raise ValueError(f"Shop order did not succeed: {text}")
        args = {"shop_order": number.group(), "postcode": "BK2", "parcels": 1}
        print("shop order:", args["shop_order"])
        for _ in range(2):
            result = await box.clients["tarrowby"].call_tool("schedule_delivery", args)
            print(result.content[0].text)
    async with AsyncExitStack() as stack:
        box = await route(stack, decline)
        refused = await box.clients["tarrowby"].call_tool("schedule_delivery", args)
        print(refused.content[0].text)
# endregion


if __name__ == "__main__":
    import os
    with tempfile.TemporaryDirectory() as directory:
        store.DB = Path(directory) / "store.db"
        os.environ["TARROWBY_DB"] = str(Path(directory) / "courier.db")
        asyncio.run(run())
