"""The shop's data: one SQLite file in .state/, built from the seed tables the first time it is needed.
Book: Chapter 4, section 4.1
Run: python -m ch04.try_tools
"""
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from brackenfold import seed

DB = Path(__file__).resolve().parent.parent / ".state" / "store.db"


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
