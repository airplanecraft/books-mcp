"""The shop's data: one SQLite file in .state/, built from the seed tables the first time it is needed.
Book: Chapter 4, section 4.1
Run: python -m ch04.try_tools
"""
import os
import sqlite3
import sys
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass
from pathlib import Path

from mcp.server import MCPServer

from brackenfold import seed

DB = Path(os.environ.get("BRACKENFOLD_DB", Path(__file__).resolve().parent.parent / ".state" / "store.db"))


# region: connect
@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    """Open the database for one tool call; commit on success, always close."""
    if not DB.exists():
        seed.build(DB, seed=7)  # first run: make the fictional shop
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row  # a row reads like a dictionary
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()
# endregion


# region: lifespan
@dataclass
class Shop:
    """What the server holds for its whole life: one open database."""
    db: sqlite3.Connection


@asynccontextmanager
async def lifespan(server: MCPServer) -> AsyncIterator[Shop]:
    """Open the database when the server starts; close it when it stops."""
    if not DB.exists():
        seed.build(DB, seed=7)
    db = sqlite3.connect(DB, check_same_thread=False)  # ① shared by threads
    db.row_factory = sqlite3.Row
    print("lifespan: database opened", file=sys.stderr, flush=True)  # ②
    try:
        yield Shop(db)  # ③ every request in between gets this object
    finally:
        db.close()
        print("lifespan: database closed", file=sys.stderr, flush=True)
# endregion
