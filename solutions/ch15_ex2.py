"""Try a new date on a booked order and read back the original date.
Book: Chapter 15, section 15.10
Run: python -m solutions.ch15_ex2
"""
import os
import sqlite3
import tempfile
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError

from tarrowby.booking import save


def check():
    save("O-2022", "BK2", 1, "2026-12-24")
    try:
        save("O-2022", "BK2", 1, "2026-12-25")
    except ToolError as exc:
        print(str(exc))
    with sqlite3.connect(os.environ["TARROWBY_DB"]) as db:
        return db.execute("SELECT day FROM bookings WHERE shop_order=?", ("O-2022",)).fetchone()[0]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        os.environ["TARROWBY_DB"] = str(Path(directory) / "courier.db")
        print(check())
