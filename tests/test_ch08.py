"""Chapter 8 offline: the handle goes out and comes back, expires, and the export reports progress.
Book: Chapter 8, section 8.2
Run: python -m pytest -q tests/test_ch08.py
"""
import asyncio

from mcp import Client

from brackenfold import exports, server as shop, store


async def session(progress: list) -> list:
    async with Client(shop.build()) as client:
        made = await client.call_tool("add_to_basket", {"sku": "LAV-HID", "quantity": 2})
        handle = made.structured_content["basket_id"]
        await client.call_tool("add_to_basket", {"sku": "LAV-HID", "quantity": 1, "basket_id": handle})
        seen = await client.call_tool("view_basket", {"basket_id": handle})
        lost = await client.call_tool("view_basket", {"basket_id": "bsk_0001"})
        await client.call_tool("export_orders", {}, progress_callback=lambda *p: progress.append(p))
        return [handle, seen.structured_content["items"], lost.is_error]


def test_handle_and_progress(tmp_path, monkeypatch, capfd):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    monkeypatch.setattr(exports, "PAUSE", 0)
    progress = []
    handle, items, lost = asyncio.run(session(progress))
    assert handle.startswith("bsk_") and len(handle) == 36 and items == {"LAV-HID": 3} and lost
    assert [p[0] for p in progress] == list(range(1, 9)) and progress[-1][2] == "wrote O-1008"
    assert capfd.readouterr().err.count("lifespan: database opened") == 1


def test_basket_expires(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB", tmp_path / "store.db")
    monkeypatch.setenv("BRACKENFOLD_BASKET_TTL", "-1")  # already too old
    async def run():
        async with Client(shop.build()) as client:
            return await client.call_tool("add_to_basket", {"sku": "LAV-HID", "quantity": 1})
    assert "has expired" in asyncio.run(run()).content[0].text
