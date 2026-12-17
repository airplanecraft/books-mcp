"""update_stock, the tool for staff, and register() to put it on the server.
Book: Chapter 10, section 10.4
Run: python -m brackenfold.auth
"""
import sys

from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from brackenfold.store import connect


# region: update-stock
def update_stock(sku: str, store: str, units: int) -> str:
    """Set how many units of one plant are on the shelf in one store."""
    with connect() as db:
        changed = db.execute("UPDATE stock SET units = ? WHERE sku = ? AND store = ?",
                             (units, sku, store)).rowcount
    if not changed:
        raise ToolError(f"No stock of {sku!r} at {store!r}.")
    token = get_access_token()  # ① who called: None on stdio
    who = token.subject if token else "an unsigned caller"
    print(f"update_stock: {sku} at {store} set to {units} by {who}",
          file=sys.stderr, flush=True)
    return f"{sku} at {store}: {units} on the shelf."
# endregion


DESCRIPTION = ("Set how many units of one plant (by SKU) are on the shelf in one"
               " Brackenfold store, after a delivery or a count.")
STAFF = ToolAnnotations(readOnlyHint=False, destructiveHint=True,
                        idempotentHint=True, openWorldHint=False)


def register(mcp: MCPServer) -> None:
    """Put update_stock on the server; brackenfold/scopes.py keeps it for staff."""
    mcp.add_tool(update_stock, description=DESCRIPTION, annotations=STAFF)
