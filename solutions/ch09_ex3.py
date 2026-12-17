"""Exercise 9.3: progress and a cancel over HTTP through the SDK's Client, not curl.
Book: Chapter 9, section 9.11
Run: python -m solutions.ch09_ex3
"""
# Start the server first, in another terminal: uv run python -m brackenfold.http
import anyio
from mcp import Client


async def show(progress: float, total: float | None, message: str | None) -> None:
    print(f"progress {progress:g}/{total:g} {message}")  # must be async: the SDK awaits it


async def main() -> None:
    async with Client("http://127.0.0.1:8765/mcp") as client:
        with anyio.move_on_after(2.5):  # gives up between the 2nd and 3rd order
            await client.call_tool("export_orders", {}, progress_callback=show)
        print("gave up; the server's log should say: cancelled after 2 of 8")


anyio.run(main)
