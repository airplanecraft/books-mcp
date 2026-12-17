"""Drives place_order round by round over stdio: accept, decline, cancel, tamper, swap, ttl, restart, replay.
Book: Chapter 7, section 7.3
Run: python -m ch07.rounds accept --wire
"""
import asyncio
import json
import os
import sqlite3
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import get_default_environment
from mcp.shared.exceptions import MCPError
from mcp.types import ElicitResult

from brackenfold import seed, store

ARGS = {"sku": "LAV-HID", "store": "Harlow Road", "quantity": 3,
        "customer": "Ada Fenwick", "order_key": "AF-1"}
ANSWER = {"deliver_on": "2026-12-22"}
LOG = Path(".state/wire.log")  # where chapter 3's tap writes the wire
MODE, *FLAGS = sys.argv[1:] or ["accept"]  # a mode, then --wire and --server MODULE if wanted
MODULE = FLAGS[FLAGS.index("--server") + 1] if "--server" in FLAGS else "brackenfold.server"


def shorten(line: str) -> str:
    """A wire line for print: no _meta envelope, the state cut, tools by name."""
    arrow, data = line.split(" ", 1)
    data = json.loads(data)
    for part in [p for p in (data.get("params"), data.get("result")) if isinstance(p, dict)]:
        part.pop("_meta", None)
        if "requestState" in part:
            part["requestState"] = part["requestState"][:2] + "..."
        if "tools" in part:
            part["tools"] = [tool["name"] for tool in part["tools"]]
    return f"{arrow} {json.dumps(data, separators=(',', ':'))}"


def orders() -> int:
    with sqlite3.connect(store.DB) as db:
        return db.execute("SELECT COUNT(*) FROM orders").fetchone()[0]


# region: by-hand
async def round_one(client: Client):
    first = await client.session.call_tool("place_order", ARGS,
                                           allow_input_required=True)  # ①
    print(f"round 1: {first.result_type}, keys {list(first.input_requests)},"
          f" requestState {first.request_state[:2]}... (sealed)")
    return first


async def round_two(client: Client, first, args=ARGS, state=None,
                    label="round 2"):
    answers = {key: ElicitResult(action="accept", content=ANSWER)
               for key in first.input_requests}  # ② same keys as the questions
    try:
        done = await client.session.call_tool(
            "place_order", args, input_responses=answers,
            request_state=state or first.request_state, allow_input_required=True)
        print(f"{label}: {done.content[0].text}")
    except MCPError as error:  # ③ what the client sees when the state is refused
        print(f"{label}: MCPError {error.error.code} {error.error.message!r}"
              f" data={error.error.data}")
# endregion


async def person(context, params) -> ElicitResult:  # answers as the mode says
    print(f"asked: {params.message}")
    return ElicitResult(action=MODE, content=ANSWER if MODE == "accept" else None)


async def main() -> None:
    seed.build(store.DB)
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text("")
    errors = (LOG.parent / "server.log").open("w+")
    os.dup2(errors.fileno(), 2)  # the server's own messages go to a file
    ttl = {"BRACKENFOLD_STATE_TTL": "1" if MODE == "ttl" else ""}  # 1 s, or the default
    server = StdioServerParameters(command=sys.executable, args=["-m", "ch03.tap", MODULE],
                                   env={**get_default_environment(), **ttl})
    print("orders before:", orders())
    async with Client(server, elicitation_callback=person) as client:
        if MODE in ("accept", "decline", "cancel"):  # the SDK drives the rounds
            print("result:", (await client.call_tool("place_order", ARGS)).content[0].text)
        else:
            first = await round_one(client)
            state = first.request_state
            if MODE == "tamper":  # change one character in the middle
                i = len(state) // 2
                state = state[:i] + ("A" if state[i] != "A" else "B") + state[i + 1:]
            if MODE == "ttl":
                await asyncio.sleep(1.5)
            if MODE != "restart":
                await round_two(client, first, state=state, args={
                    **ARGS, "quantity": 30} if MODE == "swap" else ARGS)
            if MODE == "replay":
                await round_two(client, first, label="round 2 again")
    if MODE == "restart":  # the old server process is gone; start a new one
        async with Client(server) as again:
            await round_two(again, first, label="round 2, new server process")
    print("orders after:", orders())
    errors.seek(0)
    for line in errors.read().splitlines():  # ④ the reasons, server side only
        print("server log:", line)
    for number, line in enumerate(LOG.read_text().splitlines() if "--wire" in FLAGS else []):
        print(line if number == 0 else shorten(line))  # the first line whole


if __name__ == "__main__":
    asyncio.run(main())
