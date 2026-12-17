"""Basket tools: add_to_basket hands out a basket handle, view_basket takes it back.
Book: Chapter 8, section 8.2
Run: python -m ch08.session basket
"""
import os
import random
import secrets
import time
from typing import TypedDict

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from brackenfold.store import Shop
from brackenfold.tools import READ_ONLY

TABLES = """CREATE TABLE IF NOT EXISTS baskets (id TEXT PRIMARY KEY, touched REAL);
CREATE TABLE IF NOT EXISTS basket_items (basket TEXT, sku TEXT, quantity INTEGER);"""
SEED = os.environ.get("BRACKENFOLD_HANDLE_SEED")  # book recordings only
FIXED = random.Random(int(SEED)) if SEED else None


# region: new-handle
def new_handle() -> str:
    """bsk_ and 32 random hex digits: says nothing, cannot be guessed."""
    if FIXED:  # predictable on purpose, for replays; never in real use
        return "bsk_" + FIXED.randbytes(16).hex()
    return "bsk_" + secrets.token_hex(16)  # ① 128 random bits
# endregion


# region: find-basket
class Basket(TypedDict):
    basket_id: str
    items: dict[str, int]  # SKU -> quantity


def lifetime() -> float:
    """Seconds since the last change; BRACKENFOLD_BASKET_TTL=1 means 1."""
    return float(os.environ.get("BRACKENFOLD_BASKET_TTL") or 24 * 3600)


def find_basket(ctx: Context[Shop], basket_id: str) -> Basket:
    db = ctx.request_context.lifespan_context.db  # ② from the lifespan
    db.executescript(TABLES)
    row = db.execute("SELECT touched FROM baskets WHERE id = ?",
                     (basket_id,)).fetchone()
    if row is None or time.time() - row["touched"] > lifetime():  # ③
        raise ToolError(f"Basket {basket_id} is unknown or has expired. Call"
                        " add_to_basket without basket_id to start a new one.")
    items = db.execute("SELECT sku, SUM(quantity) FROM basket_items WHERE"
                       " basket = ? GROUP BY sku ORDER BY sku", (basket_id,))
    return Basket(basket_id=basket_id, items=dict(items.fetchall()))
# endregion


# region: basket-tools
def add_to_basket(sku: str, quantity: int, ctx: Context[Shop],
                  basket_id: str | None = None) -> Basket:
    """Add plants to a basket; no basket_id starts a new basket."""
    db = ctx.request_context.lifespan_context.db
    db.executescript(TABLES)
    if not db.execute("SELECT 1 FROM plants WHERE sku = ?", (sku,)).fetchone():
        raise ToolError(f"No plant with SKU {sku!r}. Use search_plants.")
    if basket_id is None:  # ④ the server makes the handle
        basket_id = new_handle()
        db.execute("INSERT INTO baskets VALUES (?, ?)",
                   (basket_id, time.time()))
    find_basket(ctx, basket_id)  # unknown or expired: a tool execution error
    db.execute("INSERT INTO basket_items VALUES (?, ?, ?)",
               (basket_id, sku, quantity))
    db.execute("UPDATE baskets SET touched = ? WHERE id = ?",
               (time.time(), basket_id))
    db.commit()
    return find_basket(ctx, basket_id)


def view_basket(basket_id: str, ctx: Context[Shop]) -> Basket:
    """What is in a basket, by the handle add_to_basket gave."""
    return find_basket(ctx, basket_id)
# endregion


# region: register-baskets
ADD = ("Add plants to a customer's basket. Leave basket_id out to start a new"
       " basket; the result gives its basket_id. Pass that basket_id to every"
       " later call for the same basket. Baskets expire 24 hours after their"
       " last change.")  # ⑤ the lifetime, where the model reads it
VIEW = "Show what is in a basket, by the basket_id that add_to_basket returned."
ADDS = ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                       idempotentHint=False, openWorldHint=False)


def register(mcp: MCPServer) -> None:
    mcp.add_tool(add_to_basket, description=ADD, annotations=ADDS)
    mcp.add_tool(view_basket, description=VIEW, annotations=READ_ONLY)
# endregion
