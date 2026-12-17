"""Chapter 7 offline: the host asks before writes, the form answers place_order, and a replay orders once.
Book: Chapter 7, section 7.7
Run: python -m pytest -q tests/test_ch07.py
"""
import asyncio
import datetime
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from mcp import Client
from mcp.server.mcpserver import AcceptedElicitation
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ElicitResult

from brackenfold import orders, server as shop, store
from host.confirm import AskFirst
from host.elicit_ui import terminal_form
from ch07.rounds import ARGS


async def session(said) -> list[str]:
    toolbox = AskFirst(lambda prompt: next(said), {"get_stock"})
    async with Client(shop.build(), elicitation_callback=terminal_form("shop", toolbox.ask)) as client:
        await toolbox.add("shop", client, prefix=False)
        assert list(toolbox.routes["place_order"][1].input_schema["properties"]) == list(ARGS)
        seen = [await toolbox.call("place_order", ARGS) for _ in range(2)]
        first = await client.session.call_tool("place_order", ARGS, allow_input_required=True)
        answers = {key: ElicitResult(action="accept", content={"deliver_on": "2026-12-22"})
                   for key in first.input_requests}
        for _ in range(2):  # the same state and answers, sent twice
            done = await client.session.call_tool("place_order", ARGS, input_responses=answers,
                                                  request_state=first.request_state)
        return seen + [done.content[0].text, await toolbox.call("get_stock", {"sku": "LAV-HID"})]


def test_ask_first_form_and_replay(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    no, yes, replayed, stock = asyncio.run(session(iter(["n", "y", "accept", "2026-12-22"])))
    assert no == "The person said no; the tool did not run."
    assert yes.startswith('{"result": "Order O-1009 placed: 3 x LAV-HID')
    assert replayed == "Already placed: order key AF-1 is order O-1009." and '"Harlow Road": 5' in stock


def checkout(day="2026-12-22", **changes):
    answer = AcceptedElicitation(data=orders.Delivery(deliver_on=datetime.date.fromisoformat(day)))
    return orders.place_order(**(ARGS | changes), answer=answer)


def counts():
    with store.connect() as db:
        units = db.execute("SELECT units FROM stock WHERE sku=? AND store=?",
                           (ARGS["sku"], ARGS["store"])).fetchone()[0]
        return units, db.execute("SELECT count(*) FROM orders").fetchone()[0]


@pytest.mark.parametrize("change", [{"quantity": 1}, {"sku": "ROS-OFF"}, {"customer": "Edie"},
                                    {"store": "Millbeck"}, {"day": "2026-12-23"}])
def test_changed_checkout_is_a_conflict(tmp_path, monkeypatch, change):
    monkeypatch.setattr(store, "DB", tmp_path / "shop.db")
    checkout()
    with pytest.raises(ToolError, match="Order key conflict"):
        checkout(**change)
    assert counts() == (5, 9)


def test_failed_checkout_can_be_retried(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "shop.db")
    with store.connect() as db:
        db.execute("""CREATE TRIGGER fail_delivery BEFORE UPDATE OF status ON orders
                      BEGIN SELECT RAISE(ABORT, 'cannot finish delivery'); END""")
    with pytest.raises(sqlite3.IntegrityError, match="cannot finish delivery"):
        checkout()
    assert counts() == (8, 8)
    with store.connect() as db:
        db.execute("DROP TRIGGER fail_delivery")
    assert checkout().startswith("Order O-1009 placed")
    assert counts() == (5, 9)


def test_two_simultaneous_retries_on_first_use(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "shop.db")
    both_ready = Barrier(2)

    def order():
        both_ready.wait(timeout=5)
        return checkout()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(order) for _ in range(2)]
        results = sorted(f.result() for f in futures)
    assert results[0] == "Already placed: order key AF-1 is order O-1009."
    assert results[1].startswith("Order O-1009 placed")
    assert counts() == (5, 9)


def test_upgrade_existing_keys_and_refuse_an_unfinished_receipt(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "shop.db")
    checkout()
    with store.connect() as db:
        db.execute("ALTER TABLE order_keys DROP COLUMN digest")
        db.execute("INSERT INTO order_keys VALUES ('unfinished', '')")
    with pytest.raises(ToolError, match="conflict"):
        checkout(quantity=1)
    assert checkout() == "Already placed: order key AF-1 is order O-1009."
    with pytest.raises(ToolError, match="Reconcile"):
        checkout(order_key="unfinished")
    assert counts() == (5, 9)


@pytest.mark.anyio
async def test_fresh_confirmations_for_one_key(shop_db):
    async def accept(context, params):
        return ElicitResult(action="accept", content={"deliver_on": "2026-12-22"})

    async with Client(shop.build(), elicitation_callback=accept) as client:
        first = await client.call_tool("place_order", ARGS)
        conflict = await client.call_tool("place_order", ARGS | {"quantity": 1})
        second = await client.call_tool("place_order", ARGS | {"order_key": "AF-2"})
    assert not first.is_error and "O-1009" in first.content[0].text
    assert conflict.is_error and "Order key conflict" in conflict.content[0].text
    assert not second.is_error and "O-1010" in second.content[0].text
    assert counts() == (2, 10)
