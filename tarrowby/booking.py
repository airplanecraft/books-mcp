"""Book one courier collection after the person confirms the date.
Book: Chapter 15, section 15.4
Run: python -m ch15.handoff
"""
import os
import sqlite3
from datetime import date
from pathlib import Path
from typing import Annotated

from mcp.server.mcpserver import AcceptedElicitation, Elicit, ElicitationResult, Resolve
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from tarrowby.tools import quote_delivery


class Collection(BaseModel):
    collect_on: date


# region: booking-form
def ask(shop_order: str, postcode: str, parcels: int) -> Elicit[Collection]:
    fee = quote_delivery(postcode, parcels)["fee"]
    return Elicit(f"Collect {parcels} parcel(s) for {shop_order} to {postcode}"
                  f" for GBP {fee:.2f}? Choose a collection date.", Collection)
# endregion


# region: save-booking
def save(shop_order: str, postcode: str, parcels: int, day: str) -> str:
    path = Path(os.environ.get("TARROWBY_DB", ".state/tarrowby.db"))
    path.parent.mkdir(parents=True, exist_ok=True)
    values = (shop_order, postcode.strip().upper(), parcels, day)
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS bookings "
                   "(shop_order TEXT PRIMARY KEY, zone TEXT, parcels INTEGER, day TEXT)")
        inserted = db.execute("INSERT OR IGNORE INTO bookings VALUES (?, ?, ?, ?)", values)
        row = db.execute("SELECT * FROM bookings WHERE shop_order=?", (shop_order,)).fetchone()
        if row != values:
            raise ToolError("This shop order already has a different collection.")
        status = "scheduled" if inserted.rowcount else "already scheduled"
    unit = "parcel" if parcels == 1 else "parcels"
    return f"{shop_order}: {status} for {day} ({values[1]}, {parcels} {unit})."
# endregion


# region: schedule
def schedule_delivery(shop_order: str, postcode: str, parcels: Annotated[int, Field(ge=1)],
                      answer: Annotated[ElicitationResult[Collection], Resolve(ask)]) -> str:
    """Schedule collection for one confirmed Brackenfold order."""
    if not isinstance(answer, AcceptedElicitation):
        return f"No collection booked: {answer.action}."
    return save(shop_order, postcode, parcels, answer.data.collect_on.isoformat())
# endregion


def register(mcp) -> None:
    mcp.add_tool(schedule_delivery, description=schedule_delivery.__doc__,
                 annotations=ToolAnnotations(readOnlyHint=False, idempotentHint=True))
