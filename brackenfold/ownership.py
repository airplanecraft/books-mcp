"""Binds each basket handle to the person who made it; anyone else gets "unknown or expired".
Book: Chapter 11, section 11.5
Run: python -m pytest -q tests/test_ch11.py
"""
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError

from brackenfold import baskets
from brackenfold.baskets import ADD, ADDS, VIEW, Basket
from brackenfold.store import Shop
from brackenfold.tools import READ_ONLY

OWNERS = "CREATE TABLE IF NOT EXISTS basket_owners (basket TEXT PRIMARY KEY, user TEXT)"


# region: owner-check
def caller() -> str:
    """Who is calling: the token's sub, checked by the SDK (chapter 10)."""
    token = get_access_token()
    return token.subject if token else "local"  # ① stdio: one caller


def check_owner(ctx: Context[Shop], basket_id: str) -> None:
    db = ctx.request_context.lifespan_context.db
    db.execute(OWNERS)
    row = db.execute("SELECT user FROM basket_owners WHERE basket = ?",
                     (basket_id,)).fetchone()
    if row is None or row["user"] != caller():  # ② not yours: same answer
        raise ToolError(f"Basket {basket_id} is unknown or has expired. Call"
                        " add_to_basket without basket_id to start a new one.")


def add_to_basket(sku: str, quantity: int, ctx: Context[Shop],
                  basket_id: str | None = None) -> Basket:
    """Chapter 8's add_to_basket; the new handle is stored with its owner."""
    if basket_id is not None:
        check_owner(ctx, basket_id)
    basket = baskets.add_to_basket(sku, quantity, ctx, basket_id)
    if basket_id is None:  # ③ <user>:<handle>, kept on the server
        db = ctx.request_context.lifespan_context.db
        db.execute(OWNERS)
        db.execute("INSERT INTO basket_owners VALUES (?, ?)",
                   (basket["basket_id"], caller()))
        db.commit()
    return basket


def view_basket(basket_id: str, ctx: Context[Shop]) -> Basket:
    """Chapter 8's view_basket, for the basket's owner only."""
    check_owner(ctx, basket_id)
    return baskets.view_basket(basket_id, ctx)
# endregion


def register(mcp: MCPServer) -> None:
    """The two basket tools, same names, descriptions and order as chapter 8."""
    mcp.add_tool(add_to_basket, description=ADD, annotations=ADDS)
    mcp.add_tool(view_basket, description=VIEW, annotations=READ_ONLY)
