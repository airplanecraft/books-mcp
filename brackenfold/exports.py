"""export_orders: a long tool that reports progress and can be cancelled.
Book: Chapter 8, section 8.4
Run: python -m ch08.session progress
"""
import sys

import anyio
from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.types import ToolAnnotations

from brackenfold.store import DB, Shop

PAUSE = 1.0  # seconds per order: stands in for slow work (a choice of this book)


# region: export-orders
async def export_orders(ctx: Context[Shop]) -> str:
    """Write every order to .state/orders.csv, one line per order."""
    rows = ctx.request_context.lifespan_context.db.execute(
        "SELECT id, customer, sku, quantity, status FROM orders ORDER BY id"
    ).fetchall()
    written = 0
    try:
        with (DB.parent / "orders.csv").open("w", encoding="utf-8") as out:
            for row in rows:
                await anyio.sleep(PAUSE)  # ① a cancel lands at an await
                out.write(",".join(str(value) for value in row) + "\n")
                written += 1
                await ctx.report_progress(written, total=len(rows),
                                          message=f"wrote {row['id']}")  # ②
    except anyio.get_cancelled_exc_class():  # ③ say so, then stop
        print(f"export_orders: cancelled after {written} of {len(rows)}",
              file=sys.stderr, flush=True)
        raise
    return f"Exported {len(rows)} orders to .state/orders.csv."
# endregion


# region: register-export
LONG = ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                       idempotentHint=True, openWorldHint=False)


def register(mcp: MCPServer) -> None:
    mcp.add_tool(export_orders, annotations=LONG, description=(
        "Write every order of the shop to a CSV file on the server. Slow:"
        " about one second per order."))
# endregion
