"""Asks the shop's server for completions, as a host would while the user types.
Book: Chapter 5, section 5.6
Run: python -m ch05.complete
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.shared.exceptions import MCPError
from mcp.types import PromptReference, ResourceTemplateReference

SERVER = StdioServerParameters(command=sys.executable,
                               args=["-m", "brackenfold.server"])
PLAN = PromptReference(type="ref/prompt", name="seasonal_plan")
CARE = ResourceTemplateReference(type="ref/resource",
                                 uri="brackenfold://plants/{sku}/care")
OTHER = PromptReference(type="ref/prompt", name="no_such_prompt")


# region: complete
async def main() -> None:
    async with Client(SERVER) as client:
        found = client.server_capabilities.completions  # ①
        print("completions capability:", found is not None)
        asks = [(PLAN, "sun", "sha"), (PLAN, "soil", "c"),
                (PLAN, "season", ""), (CARE, "sku", "LAV"),
                (CARE, "sku", "HE"), (OTHER, "sun", "s")]
        for ref, name, typed in asks:
            where = getattr(ref, "name", None) or ref.uri
            try:
                answer = await client.complete(  # ② one per keystroke
                    ref, {"name": name, "value": typed})
            except MCPError as error:
                print(f"{where} -> error {error.error.code}")
                continue
            done = answer.completion
            print(f"{where} {name}={typed!r} -> {done.values}"
                  f" total={done.total} hasMore={done.has_more}")


if __name__ == "__main__":
    asyncio.run(main())
# endregion
