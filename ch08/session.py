"""Chapter 8 over stdio: basket handles, a lifespan, progress, cancelling and a closed pipe.
Book: Chapter 8, section 8.2
Run: python -m ch08.session basket
"""
import asyncio
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import anyio
from mcp import Client, StdioServerParameters
from mcp.client.stdio import get_default_environment

from brackenfold import seed, store

LOG = Path(".state/wire.log")  # chapter 3's tap writes the wire here
MODE, *FLAGS = sys.argv[1:] or ["basket"]  # a mode, then --wire, --server MODULE
MODULE = FLAGS[FLAGS.index("--server") + 1] if "--server" in FLAGS else "brackenfold.server"
ENV = {"BRACKENFOLD_HANDLE_SEED": "8",
       "BRACKENFOLD_LOG_LEVEL": "DEBUG" if MODE == "cancel" else "WARNING",
       "BRACKENFOLD_BASKET_TTL": "1" if MODE == "expired" else ""}


def server(tap: bool = True) -> StdioServerParameters:
    args = ["-m", "ch03.tap", MODULE] if tap else ["-m", MODULE]
    return StdioServerParameters(command=sys.executable, args=args,
                                 env={**get_default_environment(), **ENV})


# region: keep-handle
async def basket(client: Client) -> None:
    first = await client.call_tool("add_to_basket",
                                   {"sku": "LAV-HID", "quantity": 2})
    handle = first.structured_content["basket_id"]  # ① keep the handle
    print("handle:", handle)
    if MODE == "expired":
        await asyncio.sleep(1.5)  # longer than BRACKENFOLD_BASKET_TTL=1
    for name, args in [("add_to_basket", {"sku": "ROS-OFF", "quantity": 3}),
                       ("view_basket", {})]:
        done = await client.call_tool(name, {**args, "basket_id": handle})  # ②
        print(f"{name}:", f"isError {done.content[0].text}" if done.is_error
              else json.dumps(done.structured_content))
# endregion


# region: watch-progress
async def export(client: Client) -> None:
    start = time.monotonic()

    def clock() -> str:
        return f"{int(time.monotonic() - start)} s:"

    async def show(progress: float, total: float | None, message: str | None):
        print(clock(), f"{progress:g}/{total:g} {message}")  # ①

    with anyio.move_on_after(3.5 if MODE == "cancel" else 60) as scope:  # ②
        done = await client.call_tool(
            "export_orders", {},
            progress_callback=None if MODE == "notoken" else show)
        print(clock(), "result:", done.content[0].text)
    if scope.cancelled_caught:  # ③ we gave up; no reply is coming
        print(clock(), "cancelled by the caller")
        found = await client.call_tool("search_plants", {"query": "sage"})
        print("same connection:", found.structured_content["result"][0]["name"])
# endregion


def close_pipe() -> None:
    """A raw tools/call with a progress token; after two progress lines, close stdin."""
    meta = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
            "io.modelcontextprotocol/clientCapabilities": {}, "progressToken": "tok-1"}
    child = subprocess.Popen([sys.executable, "-m", "brackenfold.server"], text=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    call = {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {
        "name": "export_orders", "arguments": {}, "_meta": {"progressToken": "tok-1"}}}
    print(">>>", json.dumps(call, separators=(",", ":")))  # printed without the envelope
    call["params"]["_meta"] = meta
    child.stdin.write(json.dumps(call) + "\n")
    child.stdin.flush()
    print(f"<<< {child.stdout.readline().strip()}\n<<< {child.stdout.readline().strip()}")
    child.stdin.close()  # the host is gone
    print("\n".join("<<< " + line.strip() for line in child.stdout))
    print("server exit code:", child.wait(timeout=10))


async def main() -> None:
    seed.build(store.DB)
    LOG.parent.mkdir(exist_ok=True), LOG.write_text("")
    errors = (LOG.parent / "server.log").open("w+")
    os.dup2(errors.fileno(), 2)  # the server's stderr goes to a file
    if MODE == "close":
        close_pipe()
    else:
        async with Client(server()) as client:
            await (basket(client) if MODE in ("basket", "expired") else export(client))
    errors.seek(0)
    for line in errors.read().splitlines() if MODE != "expired" else []:  # ④
        if "lifespan" in line or "cancel" in line:  # only what this chapter is about
            print("server log:", line)
    skip = set()  # server/discover and tools/list: chapters 2, 3 and 7 showed them
    for line in LOG.read_text().splitlines() if "--wire" in FLAGS else []:
        arrow, data = line.split(" ", 1)
        data = json.loads(data)
        if data.get("method") in ("server/discover", "tools/list"):
            skip.add(data["id"])
        if data.get("id") in skip:
            continue
        params = data.get("params", {})
        token = params.pop("_meta", {}).get("progressToken")  # the envelope goes
        if token is not None:  # but the progress token stays
            params["_meta"] = {"progressToken": token}
        text = json.dumps(data, separators=(",", ":"))
        print(arrow, text if len(text) <= 150 else text[:150] + "...")  # long lines cut


if __name__ == "__main__":
    asyncio.run(main())
