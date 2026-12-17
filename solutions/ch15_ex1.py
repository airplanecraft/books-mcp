"""Check that two matching confirmations produce only one collection.
Book: Chapter 15, section 15.10
Run: python -m solutions.ch15_ex1
"""
import os
import sqlite3
import tempfile
from pathlib import Path

from tarrowby.booking import save


def check():
    first = save("O-2011", "BK2", 1, "2026-12-24")
    second = save("O-2011", "bk2", 1, "2026-12-24")
    with sqlite3.connect(os.environ["TARROWBY_DB"]) as db:
        count, = db.execute("SELECT count(*) FROM bookings").fetchone()
    return first, second, count


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        os.environ["TARROWBY_DB"] = str(Path(directory) / "courier.db")
        print(*check(), sep="\n")
