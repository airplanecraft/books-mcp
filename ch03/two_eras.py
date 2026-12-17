"""Connects one client twice through the tap, once per protocol era, and prints the wire.
Book: Chapter 3, section 3.5
Run: python -m ch03.two_eras
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters

from ch03.tap import LOG

# region: two-eras
TAPPED = StdioServerParameters(command=sys.executable,
                               args=["-m", "ch03.tap", "ch02.server"])  # ①


async def connect(mode: str) -> None:
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text("")  # a fresh log for each connection
    async with Client(TAPPED, mode=mode) as client:  # ②
        print(f"mode={mode}: protocol version {client.protocol_version}")
        for name, value in client.server_capabilities:  # ③
            if value is not None:
                print(f"  capability {name}: {value.model_dump(by_alias=True)}")
        await client.list_tools()
    lines = LOG.read_text().splitlines()
    for number, line in enumerate(lines):  # ④ first two lines whole
        print("  ", line if number < 2 else line[:72])


async def main() -> None:
    for mode in ("auto", "legacy"):
        await connect(mode)
# endregion


if __name__ == "__main__":
    asyncio.run(main())
