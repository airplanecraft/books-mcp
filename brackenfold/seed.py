"""Builds the shop's database .state/store.db from the tables in data/, with a fixed random seed.
Book: Chapter 4, section 4.1
Run: python -m brackenfold.seed --seed 7
"""
# Plumbing (K1 rule 3): the book names it in one sentence and does not print it.
# Everything here is made up: plants have real common names, but prices, stock,
# customers and orders are fictional. Same seed, same database.
import argparse
import csv
import os
import random
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

DATA = Path(__file__).resolve().parent / "data"
STORES = ["Harlow Road", "Millbeck"]
STATUSES = ["reserved", "paid", "out for delivery", "delivered", "collected"]
SCHEMA = """
CREATE TABLE plants (sku TEXT PRIMARY KEY, name TEXT, sun TEXT, price REAL);
CREATE TABLE stock (sku TEXT, store TEXT, units INTEGER, PRIMARY KEY (sku, store));
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (id TEXT PRIMARY KEY, customer TEXT, sku TEXT, quantity INTEGER,
                     store TEXT, status TEXT, note TEXT);
"""


def rows(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def build(path: Path, seed: int = 7) -> None:
    """Write a fresh database at path (any old file is replaced)."""
    chance = random.Random(seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    plants = rows("plants.csv")
    db.executemany("INSERT INTO plants VALUES (:sku, :name, :sun, :price)", plants)
    for plant in plants:
        for store in STORES:
            units = chance.choice([0, 0, 2, 3, 5, 8, 12, 14, 20])
            db.execute("INSERT INTO stock VALUES (?, ?, ?)", (plant["sku"], store, units))
    names = rows("names.csv")
    people = sorted({f"{chance.choice(names)['first']} {chance.choice(names)['last']}"
                     for _ in range(60)})
    db.executemany("INSERT INTO customers (name) VALUES (?)", [(p,) for p in people])
    for number in range(1001, 1009):
        plant = chance.choice(plants)
        db.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (f"O-{number}", chance.choice(people), plant["sku"], chance.randint(1, 4),
                    chance.choice(STORES), chance.choice(STATUSES), ""))
    db.commit()
    db.close()


def ensure(path: Path) -> None:
    """Publish a complete seed once, even if two servers open a fresh shop."""
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as folder:
        ready = Path(folder) / "seed.db"
        build(ready)
        try:
            os.link(ready, path)
        except FileExistsError:
            pass  # Another writer already published its complete database.


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int, default=7)
    from brackenfold import store  # the one place that knows the file's path
    build(store.DB, parser.parse_args().seed)
    print("built", store.DB.relative_to(store.DB.parent.parent))
