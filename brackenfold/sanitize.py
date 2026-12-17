"""Cleans text that outsiders wrote before the shop's server passes it on: get_order's customer note.
Book: Chapter 11, section 11.3
Run: python -m brackenfold.server
"""
import unicodedata

from mcp.server import MCPServer

from brackenfold import reservations
from brackenfold.reservations import WRITES, Order, reserve_item
from brackenfold.tools import READ_ONLY


# region: clean-text
HIDDEN = {"Cc", "Cf", "Co"}  # control, format (zero width, ...), private use


def clean(text: str, limit: int = 300) -> str:
    """Drop characters a person cannot see; cut very long text."""
    kept = "".join(char for char in text if char in "\n\t"
                   or unicodedata.category(char) not in HIDDEN)  # ①
    return kept if len(kept) <= limit else kept[:limit] + " [cut]"  # ②


def get_order(order_id: str) -> Order:
    """One existing order, by its number; the customer's note cleaned."""
    order = reservations.get_order(order_id)  # chapter 4's tool, unchanged
    order["note"] = clean(order["note"])
    return order
# endregion


def register(mcp: MCPServer, descriptions: dict[str, str]) -> None:
    """Chapter 4's two order tools, in the same order; get_order now cleans."""
    mcp.add_tool(reserve_item, description=descriptions["reserve_item"], annotations=WRITES)
    mcp.add_tool(get_order, description=descriptions["get_order"], annotations=READ_ONLY)
