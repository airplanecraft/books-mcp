"""Tarrowby's two tools, quote_delivery and get_order, and register() to put them on a server.
Book: Chapter 6, section 6.4
Run: python -m ch06.ask --two
"""
from pathlib import Path
from typing import TypedDict

import yaml
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

DATA = yaml.safe_load((Path(__file__).resolve().parent / "data.yaml")
                      .read_text(encoding="utf-8"))


# region: tarrowby-tools
class Quote(TypedDict):
    zone: str
    fee: float  # pounds, fictional
    days: int


class Consignment(TypedDict):
    order_id: str
    status: str
    zone: str
    parcels: int


def quote_delivery(postcode: str, parcels: int = 1) -> Quote:
    """Price and days for parcels to one postcode."""
    zone = postcode.strip().upper().split(" ")[0]
    if zone not in DATA["zones"]:
        raise ToolError(f"Tarrowby does not deliver to {zone!r}. "
                        "Zones are BK1 to BK9.")
    rate = DATA["zones"][zone]
    fee = rate["fee"] + DATA["extra_parcel"] * (parcels - 1)
    return Quote(zone=zone, fee=fee, days=rate["days"])


def get_order(order_id: str) -> Consignment:
    """One consignment, by its number."""
    found = DATA["consignments"].get(order_id.strip().upper())
    if found is None:
        raise ToolError(f"No consignment {order_id!r}. "
                        "Tarrowby numbers look like TC-5501.")
    return Consignment(order_id=order_id.strip().upper(), **found)
# endregion


# region: register-tarrowby
DESCRIPTIONS = {
    "quote_delivery": "Price and delivery time for sending parcels with "
    "Tarrowby Couriers to a postcode (zones BK1 to BK9).",
    "get_order": "Look up one Tarrowby Couriers consignment by its number "
    "(like TC-5501): where the parcels are now.",
}


READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)


def register(mcp: MCPServer) -> None:
    """Put both tools on the server, read only."""
    for tool in (quote_delivery, get_order):
        mcp.add_tool(tool, description=DESCRIPTIONS[tool.__name__],
                     annotations=READ_ONLY)
# endregion
