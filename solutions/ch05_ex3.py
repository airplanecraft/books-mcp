"""Exercise 5.3: SKU completion for the care template offers only plants that are on a shelf.
Book: Chapter 5, section 5.10
Run: python -m solutions.ch05_ex3
"""
import asyncio
import sys

from mcp import Client, StdioServerParameters
from mcp.types import (Completion, CompletionArgument, PromptReference,
                       ResourceTemplateReference)

from brackenfold.prompts import complete
from brackenfold.resources import CARE_TEMPLATE
from brackenfold.server import build
from brackenfold.store import connect

IN_STOCK = """SELECT sku FROM stock GROUP BY sku HAVING SUM(units) > 0
              ORDER BY sku"""


async def complete_in_stock(ref: PromptReference | ResourceTemplateReference,
                            argument: CompletionArgument,
                            context: object) -> Completion:
    """Like chapter 5's handler, but SKUs with no units in either store are left out."""
    answer = await complete(ref, argument, context)
    if isinstance(ref, ResourceTemplateReference) and ref.uri == CARE_TEMPLATE:
        with connect() as db:
            stocked = {row["sku"] for row in db.execute(IN_STOCK)}
        values = [sku for sku in answer.values if sku in stocked]
        answer = Completion(values=values, total=len(values), hasMore=False)
    return answer


async def check() -> None:
    server = StdioServerParameters(command=sys.executable,
                               args=["-m", "solutions.ch05_ex3", "--serve"])
    care = ResourceTemplateReference(type="ref/resource", uri=CARE_TEMPLATE)
    async with Client(server) as client:
        answer = await client.complete(care, {"name": "sku", "value": "HY"})
        print("HY in stock:", answer.completion.values)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        mcp = build()
        mcp.completion()(complete_in_stock)  # replaces the handler
        mcp.run()
    else:
        asyncio.run(check())
