"""Exercise 8.2: after a cancel, export_orders removes the half-written file.
Book: Chapter 8, section 8.9
Run: python -m ch08.session cancel --server solutions.ch08_ex2
"""
import sys

import anyio
from mcp.server.mcpserver import Context

from brackenfold import exports, server
from brackenfold.store import DB, Shop


async def export_orders(ctx: Context[Shop]) -> str:
    """Chapter 8's export; on a cancel, delete what it wrote so far."""
    try:
        return await exports.export_orders(ctx)
    except anyio.get_cancelled_exc_class():
        (DB.parent / "orders.csv").unlink(missing_ok=True)  # no await needed
        print("after the cancel: removed .state/orders.csv", file=sys.stderr, flush=True)
        raise


if __name__ == "__main__":
    mcp = server.build()
    mcp.remove_tool("export_orders")
    mcp.add_tool(export_orders, annotations=exports.LONG,
                 description="Write every order to a CSV file; removed if cancelled.")
    mcp.run()
