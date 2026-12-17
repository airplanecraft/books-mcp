"""Chapter 6's host and model on the shop's server over Streamable HTTP: a URL instead of a command.
Book: Chapter 9, section 9.2
Run: python -m ch09.ask
"""
# Start the server first, in another terminal: uv run python -m brackenfold.http
# (sh ch09/probe.sh ask does both and prints the server's log).
import asyncio
import sys
from contextlib import AsyncExitStack

from host.context import first_messages
from host.loop import print_step, run_loop
from host.servers import open_toolbox

SYSTEM = ("You help the customers of Brackenfold Garden Supply, a garden shop"
          " with two stores, Harlow Road and Millbeck. Use the tools; do not"
          " guess. Keep answers short.")  # chapter 6's system message


# region: ask-url
async def ask(question: str) -> None:
    servers = {"brackenfold": "http://127.0.0.1:8765/mcp"}  # ① a URL
    async with AsyncExitStack() as stack:
        toolbox = await open_toolbox(stack, servers)  # ② chapter 6's
        messages = await first_messages(toolbox.clients["brackenfold"],
                                        SYSTEM, question)
        done = await run_loop(messages, toolbox, feature="ch09-ask",
                              show=print_step)
        print(f"model calls: {done['steps']}, tool calls:", len(done["calls"]))
        print("answer:", done["answer"])
# endregion


if __name__ == "__main__":
    asyncio.run(ask(" ".join(sys.argv[1:])
                    or "Is rosemary or catmint in stock at Millbeck?"))
